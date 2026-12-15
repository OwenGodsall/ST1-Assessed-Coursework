"""Export the SNV decision tree (five juices) to the device: firmware/juice_device_logging/tree_params.h.

    python export_device_tree.py [--overwrite]

The model is the one reported as best in the grouped evaluation: SNV on the 10 bands (F1_405 and
F2_425 dropped), StandardScaler, DecisionTreeClassifier(max_depth=3, random_state=42), five juices.
Data, features and model settings are imported from make_report_figures_classification.py (its
load(), snv(), feature_steps() and MODELS), so the device tree is the report's tree. It is fitted
on all 121 spectra of the analysis set.

Checks before writing (the script stops if any fails):
  1. leave one run out reproduces the reported balanced accuracy (0.902 at seed 42);
  2. a re-implementation of the device code (float32: absorbance, SNV, scaling, walk the node
     table) gives the same prediction as scikit-learn for every one of the 121 spectra.

Writes, refusing to overwrite unless --overwrite:
  ../firmware/juice_device_logging/tree_params.h   node table, scaler, band map, runner-up per leaf
  device_model/tree_test_vectors.csv               per spectrum: absorbance, SNV, prediction, runner-up

Runner-up (shown on the device after the prediction): the juice of the leaf on the other side of
the last split. If that side is not a single leaf, there is none (with the current tree this is the
case for apple). The sketch also never shows a runner-up after apple (Owen, 15 December 2026).

Needs the packages of make_report_figures_classification.py (scikit-learn 1.7.2 was used, SciencePlots
for its import); run from software/.
"""
import argparse
import csv
import sys
from pathlib import Path

import numpy as np
from sklearn.base import clone
from sklearn.metrics import balanced_accuracy_score
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.pipeline import make_pipeline

import make_report_figures_classification as rep

HERE = Path(__file__).resolve().parent
HEADER = HERE.parent / "firmware" / "juice_device_logging" / "tree_params.h"
VECTORS = HERE / "device_model" / "tree_test_vectors.csv"
MODEL_NAME = "Decision tree"
REPORTED_BA = 0.9023809523809524   # tables/classifier-balanced-accuracy.csv: snv, juice, leave one run out
SENSOR_ORDER = ["F1_405", "F2_425", "F3_475", "F4_515", "F5_550", "F6_640", "F7_690", "F8_745",
                "FZ_450", "FY_555", "FXL_600", "NIR_855"]   # channel order of the sketch
NONE = 255


def band_names(wl):
    by_nm = {int(b.split("_")[1]): b for b in SENSOR_ORDER}
    return [by_nm[int(w)] for w in wl]


def runner_up_per_leaf(tree):
    t = tree.tree_
    parent = {}
    for n in range(t.node_count):
        for child in (t.children_left[n], t.children_right[n]):
            if child != -1:
                parent[child] = n
    out = {}
    for n in range(t.node_count):
        if t.children_left[n] != -1:
            continue
        p = parent.get(n)
        if p is None:
            out[n] = NONE
            continue
        sib = t.children_right[p] if t.children_left[p] == n else t.children_left[p]
        out[n] = int(np.argmax(t.value[sib][0])) if t.children_left[sib] == -1 else NONE
    return out


def device_predict(a, scaler, tree, runner):
    """The sketch's calculation in float32: SNV (population sd), scale, walk the nodes."""
    t = tree.tree_
    a = a.astype(np.float32)
    mean = np.float32(a.mean(dtype=np.float32))
    sd = np.float32(np.sqrt(np.mean((a - mean) ** 2, dtype=np.float32)))
    s = (a - mean) / sd
    z = (s - scaler.mean_.astype(np.float32)) / scaler.scale_.astype(np.float32)
    n, margin = 0, np.inf
    while t.children_left[n] != -1:
        f, thr = t.feature[n], np.float32(t.threshold[n])
        margin = min(margin, abs(float(z[f] - thr)))
        n = t.children_left[n] if z[f] <= thr else t.children_right[n]
    return int(np.argmax(t.value[n][0])), runner[n], n, s, margin


def c_floats(v):
    return ", ".join(f"{x:.9e}f" for x in v)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--overwrite", action="store_true")
    args = ap.parse_args()
    for p in (HEADER, VECTORS):
        if p.exists() and not args.overwrite:
            sys.exit(f"{p} exists; not overwriting (use --overwrite).")

    data, wl, meta = rep.load()
    X, y = data["snv"], meta["juice"].to_numpy()

    # Check 1: reproduce the reported leave-one-run-out balanced accuracy.
    pred = np.empty(len(y), dtype=object)
    for tr, te in LeaveOneGroupOut().split(X, y, meta["run"]):
        pred[te] = make_pipeline(*rep.feature_steps("snv"), clone(rep.MODELS[MODEL_NAME])).fit(X[tr], y[tr]).predict(X[te])
    ba = balanced_accuracy_score(y, pred.astype(str))
    print(f"Leave one run out, balanced accuracy {ba:.4f} (reported {REPORTED_BA:.4f})")
    if abs(ba - REPORTED_BA) > 1e-9:
        sys.exit("Does not reproduce the reported result; nothing written.")

    pipe = make_pipeline(*rep.feature_steps("snv"), clone(rep.MODELS[MODEL_NAME])).fit(X, y)
    scaler, tree = pipe[-2], pipe[-1]
    classes = list(tree.classes_)
    runner = runner_up_per_leaf(tree)
    t = tree.tree_

    # Check 2: device calculation against scikit-learn on every spectrum.
    sk = pipe.predict(X)
    rows, margins = [], []
    names = band_names(wl)
    for i, a in enumerate(X):
        c, r, leaf, s, margin = device_predict(a, scaler, tree, runner)
        if classes[c] != sk[i]:
            sys.exit(f"Device calculation differs from scikit-learn for spectrum {i}; nothing written.")
        margins.append(margin)
        rows.append([meta["run"][i], meta["juice"][i], meta["concentration"][i], *a, *s,
                     classes[c], classes[r] if r != NONE else "none", leaf])
    print(f"Device calculation matches scikit-learn on all {len(X)} spectra; "
          f"smallest distance from a threshold {min(margins):.4f} (scaled units).")
    print(f"Training accuracy {np.mean(sk == y):.4f} (fitted on all {len(X)} spectra).")

    feat = [int(f) if t.children_left[n] != -1 else -1 for n, f in enumerate(t.feature)]
    thr = [float(t.threshold[n]) if t.children_left[n] != -1 else 0.0 for n in range(t.node_count)]
    left = [int(v) if v != -1 else 0 for v in t.children_left]
    right = [int(v) if v != -1 else 0 for v in t.children_right]
    leaf_class = [int(np.argmax(t.value[n][0])) if t.children_left[n] == -1 else NONE for n in range(t.node_count)]
    leaf_runner = [runner.get(n, NONE) for n in range(t.node_count)]
    sensor_idx = [SENSOR_ORDER.index(b) for b in names]

    lines = [
        "// Generated by software/export_device_tree.py. Do not edit by hand.",
        f"// SNV decision tree, five juices: StandardScaler + DecisionTreeClassifier(max_depth={tree.max_depth}, "
        f"random_state={tree.random_state}), fitted on {len(X)} spectra",
        "// (juice-analysis-set-20261212.csv, in_reduced_set) with the report's load() and snv().",
        f"// Leave one run out, balanced accuracy {ba:.3f} at this seed (0.79 to 0.92 over seeds 0 to 9 and 42).",
        "#pragma once",
        "",
        f"#define N_BANDS {len(names)}",
        f"#define N_CLASSES {len(classes)}",
        f"#define N_NODES {t.node_count}",
        f"#define NO_CLASS {NONE}",
        "",
        "// Bands in increasing wavelength, and their index in the 12-channel sensor read.",
        "const char* BAND_NAMES[N_BANDS] = {" + ", ".join(f'"{b}"' for b in names) + "};",
        "const float BAND_WAVELENGTH_NM[N_BANDS] = {" + ", ".join(f"{w:.1f}f" for w in wl) + "};",
        "const uint8_t BAND_SENSOR_INDEX[N_BANDS] = {" + ", ".join(map(str, sensor_idx)) + "};",
        "",
        "const char* CLASS_NAMES[N_CLASSES] = {" + ", ".join(f'"{c}"' for c in classes) + "};",
        "",
        "// StandardScaler applied to the SNV spectrum: z = (snv - mean) / scale, per band.",
        "const float SCALER_MEAN[N_BANDS] = {" + c_floats(scaler.mean_) + "};",
        "const float SCALER_SCALE[N_BANDS] = {" + c_floats(scaler.scale_) + "};",
        "",
        "// Node table. Internal node: go left if z[NODE_FEATURE] <= NODE_THRESHOLD, else right.",
        "// Leaf: NODE_FEATURE = -1; NODE_CLASS is the prediction, NODE_RUNNER_UP the juice of the leaf",
        "// on the other side of the last split (NO_CLASS if that side is not a single leaf).",
        "const int8_t NODE_FEATURE[N_NODES] = {" + ", ".join(map(str, feat)) + "};",
        "const float NODE_THRESHOLD[N_NODES] = {" + c_floats(thr) + "};",
        "const uint8_t NODE_LEFT[N_NODES] = {" + ", ".join(map(str, left)) + "};",
        "const uint8_t NODE_RIGHT[N_NODES] = {" + ", ".join(map(str, right)) + "};",
        "const uint8_t NODE_CLASS[N_NODES] = {" + ", ".join(map(str, leaf_class)) + "};",
        "const uint8_t NODE_RUNNER_UP[N_NODES] = {" + ", ".join(map(str, leaf_runner)) + "};",
        "",
    ]
    HEADER.parent.mkdir(parents=True, exist_ok=True)
    with open(HEADER, "w" if args.overwrite else "x", newline="\n") as f:
        f.write("\n".join(lines))
    VECTORS.parent.mkdir(parents=True, exist_ok=True)
    with open(VECTORS, "w" if args.overwrite else "x", newline="") as f:
        w = csv.writer(f)
        w.writerow(["run", "juice", "concentration", *[f"A_{b}" for b in names],
                    *[f"snv_{b}" for b in names], "predicted", "runner_up", "leaf_node"])
        w.writerows(rows)
    print(f"Wrote {HEADER}\nWrote {VECTORS}")
    for n in range(t.node_count):
        if t.children_left[n] == -1:
            counts = ", ".join(f"{classes[k]} {int(v)}" for k, v in enumerate(t.value[n][0] * t.n_node_samples[n]) if v > 0)
            ru = classes[leaf_runner[n]] if leaf_runner[n] != NONE else "none"
            print(f"  leaf {n}: {classes[leaf_class[n]]:<12} runner-up {ru:<12} training spectra: {counts}")


if __name__ == "__main__":
    main()
