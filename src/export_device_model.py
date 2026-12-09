"""Export the linear SVM for juice classification to an Arduino header.

Reproduces the model used in section 10 of juice_pipeline_evaluation.ipynb: the
feature set with F1_405 and F2_425 removed, fitted on all complete spectra. The
model is a StandardScaler followed by SVC(kernel="linear", C=1.0), with the
peak feature excluded.

Writes:
  sketches/juice_classifier/model_params.h   scaler and SVM parameters, plus band map
  src/device_model/test_vectors.csv          training spectra with the features and labels
                                             that the board code must reproduce

The one-vs-one voting rule used on the board is checked against scikit-learn
before anything is written.

    python export_device_model.py
"""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.integrate import trapezoid
from scipy.stats import entropy, linregress
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

HERE = Path(__file__).resolve().parent
DATA_DIR = HERE / "spectrometer-data" / "concentration-series"
HEADER_PATH = HERE.parent / "sketches" / "juice_classifier" / "model_params.h"
TEST_PATH = HERE / "device_model" / "test_vectors.csv"

CSV_PATHS = {
    "apple": DATA_DIR / "concentration-results-20261204-164119.csv",
    "orange": DATA_DIR / "concentration-results-20261204-190106.csv",
    "pineapple": DATA_DIR / "concentration-results-20261208-pineapple-combined.csv",
    "blackcurrant": DATA_DIR / "concentration-results-20261208-164524.csv",
}

# Bands removed before the features are computed (the "without F1_405 and F2_425" set).
DROP_BANDS = ["F1_405", "F2_425"]

# Feature order used by the classifier (peak_nm is excluded).
CLF_FEATURES = ["centroid_nm", "width_nm", "slope_per_100nm", "area", "spectral_entropy"]

# Sensor channel index of each band, in the order the board reads them (see manual_read.ino).
SENSOR_ORDER = ["F1_405", "F2_425", "F3_475", "F4_515", "F5_550", "F6_640",
                "F7_690", "F8_745", "FZ_450", "FY_555", "FXL_600", "NIR_855"]


def spectrum_features(wl: np.ndarray, a: np.ndarray) -> dict:
    """Same calculation as spectrum_features in the notebook (section 6). wl and a are sorted by wavelength."""
    a_norm = (a - a.min()) / (a.max() - a.min())
    centroid = np.average(wl, weights=a_norm)
    width = np.sqrt(np.average((wl - centroid) ** 2, weights=a_norm))
    slope = linregress(wl, a_norm).slope * 100
    area = trapezoid(a_norm, wl) / (wl[-1] - wl[0])
    spectral_entropy = entropy(a_norm / a_norm.sum(), base=2)
    return {
        "centroid_nm": centroid,
        "width_nm": width,
        "slope_per_100nm": slope,
        "area": area,
        "spectral_entropy": spectral_entropy,
    }


def load_spectra():
    """Complete, non-flat spectra on the kept bands, following the notebook's completeness rule."""
    frames = []
    for juice, path in CSV_PATHS.items():
        d = pd.read_csv(path)
        if "juice" not in d.columns:
            d["juice"] = juice
        frames.append(d)
    df = pd.concat(frames, ignore_index=True)

    kept = df[~df["band"].isin(DROP_BANDS)]
    n_kept = kept["band"].nunique()
    rows = []
    for (juice, conc), s in kept.groupby(["juice", "concentration"]):
        if len(s) != n_kept or s["absorbance"].isna().any():
            continue
        if s["absorbance"].max() == s["absorbance"].min():
            continue
        s = s.sort_values("wavelength_nm")
        rows.append({
            "juice": str(juice),
            "concentration": float(conc),
            "bands": list(s["band"]),
            "wavelength_nm": s["wavelength_nm"].to_numpy(float),
            "absorbance": s["absorbance"].to_numpy(float),
        })
    return rows


def ovo_predict(coef, intercept, scaled, classes):
    """One-vs-one voting as in libsvm: pair (i, j), i < j, votes for i when the decision value is positive."""
    n = len(classes)
    votes = np.zeros(n, dtype=int)
    k = 0
    for i in range(n):
        for j in range(i + 1, n):
            d = coef[k] @ scaled + intercept[k]
            votes[i if d > 0 else j] += 1
            k += 1
    return classes[int(np.argmax(votes))]  # ties go to the lower index, checked below


def ovo_class_scores(coef, intercept, scaled, n_classes):
    """Per-class soft vote: each pair gives sigmoid(decision value) to the class it favours and the rest to the other.

    Hard votes are always 3 for the winner, so they carry no confidence. The sigmoid of the decision value
    (scale 1, in standardised feature units) keeps the spread. Its top class matched the hard vote winner on
    all 38 training spectra in the check below."""
    s = np.zeros(n_classes)
    k = 0
    for i in range(n_classes):
        for j in range(i + 1, n_classes):
            d = coef[k] @ scaled + intercept[k]
            p = 1.0 / (1.0 + np.exp(-d))
            s[i] += p
            s[j] += 1.0 - p
            k += 1
    return s


def fit_temperature(scores, y_idx, grid=np.linspace(0.05, 5.0, 496)):
    """Temperature T that minimises the negative log likelihood of softmax(scores / T) on out-of-fold scores."""
    best_t, best_nll = None, np.inf
    for t in grid:
        z = scores / t
        z = z - z.max(axis=1, keepdims=True)
        logp = z - np.log(np.exp(z).sum(axis=1, keepdims=True))
        nll = -logp[np.arange(len(y_idx)), y_idx].mean()
        if nll < best_nll:
            best_t, best_nll = t, nll
    return float(best_t), float(best_nll)


def out_of_fold_scores(X, y, classes):
    """Scores for every spectrum from the model that did not see it (5-fold, seed 0), for fitting the temperature."""
    from sklearn.model_selection import StratifiedKFold
    from sklearn.base import clone
    base = make_pipeline(StandardScaler(), SVC(kernel="linear", C=1.0))
    out = np.zeros((len(y), len(classes)))
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)
    for tr, te in skf.split(X, y):
        m = clone(base).fit(X[tr], y[tr])
        sc, svc = m[0], m[1]
        for idx in te:
            out[idx] = ovo_class_scores(svc.coef_, svc.intercept_, sc.transform(X[idx:idx + 1])[0], len(classes))
    return out


def c_float_list(values):
    return ", ".join(f"{float(v):.9e}f" for v in values)


def main():
    spectra = load_spectra()
    bands = spectra[0]["bands"]
    wl = spectra[0]["wavelength_nm"]
    assert all(s["bands"] == bands for s in spectra), "band order differs between spectra"

    X = np.array([[spectrum_features(s["wavelength_nm"], s["absorbance"])[f] for f in CLF_FEATURES]
                  for s in spectra])
    y = np.array([s["juice"] for s in spectra])

    pipe = make_pipeline(StandardScaler(), SVC(kernel="linear", C=1.0))
    pipe.fit(X, y)
    scaler, svc = pipe[0], pipe[1]
    classes = svc.classes_
    assert list(classes) == sorted(classes), "classes must be in sorted order"

    # Check the board's voting rule against scikit-learn on every training spectrum.
    Xs = scaler.transform(X)
    sk_pred = pipe.predict(X)
    my_pred = np.array([ovo_predict(svc.coef_, svc.intercept_, Xs[i], classes) for i in range(len(X))])
    agree = int((sk_pred == my_pred).sum())
    print(f"Voting rule agrees with scikit-learn on {agree} of {len(X)} spectra")
    if agree != len(X):
        raise SystemExit("Voting rule does not match scikit-learn; header not written.")

    # Confidence: softmax over per-class soft votes with a temperature, fitted on out-of-fold scores.
    y_idx = np.array([list(classes).index(c) for c in y])
    oof = out_of_fold_scores(X, y, classes)
    fitted_t, fitted_nll = fit_temperature(oof, y_idx)
    # The fitted value (about 0.12) makes the confidence near-certain on small errors, so a fixed value of 1.0 is
    # used. The label is unchanged by the temperature.
    temperature = 1.0
    oof_nll = -np.mean(np.log(np.exp(oof / temperature) / np.exp(oof / temperature).sum(axis=1, keepdims=True))[np.arange(len(y_idx)), y_idx])
    print(f"Fitted temperature {fitted_t:.3f} (out-of-fold NLL {fitted_nll:.3f}); using {temperature:.1f} (out-of-fold NLL {oof_nll:.3f})")
    soft_top = np.array([classes[int(np.argmax(ovo_class_scores(svc.coef_, svc.intercept_, Xs[i], len(classes))))]
                         for i in range(len(X))])
    if not (soft_top == sk_pred).all():
        raise SystemExit("Top soft-vote class differs from the voted label; confidence not written.")

    # Band map: sorted-by-wavelength position -> sensor channel index.
    sensor_index = [SENSOR_ORDER.index(b) for b in bands]

    HEADER_PATH.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "// Generated by src/export_device_model.py. Do not edit by hand.",
        "// Linear SVM (one-vs-one) on shape features of the 10 bands left after removing F1_405 and F2_425.",
        "#pragma once",
        "",
        f"#define N_BANDS {len(bands)}",
        f"#define N_FEATURES {len(CLF_FEATURES)}",
        f"#define N_CLASSES {len(classes)}",
        f"#define N_PAIRS {svc.coef_.shape[0]}",
        "",
        "// Bands in increasing wavelength, and their index in the 12-channel sensor read.",
        "const char* BAND_NAMES[N_BANDS] = {" + ", ".join(f'"{b}"' for b in bands) + "};",
        "const float BAND_WAVELENGTH_NM[N_BANDS] = {" + ", ".join(f"{v:.1f}f" for v in wl) + "};",
        "const uint8_t BAND_SENSOR_INDEX[N_BANDS] = {" + ", ".join(str(i) for i in sensor_index) + "};",
        "",
        "// Classes in the order used by the SVM.",
        "const char* CLASS_NAMES[N_CLASSES] = {" + ", ".join(f'"{c}"' for c in classes) + "};",
        "",
        "// Feature order: " + ", ".join(CLF_FEATURES),
        f"const float SCALER_MEAN[N_FEATURES] = {{{c_float_list(scaler.mean_)}}};",
        f"const float SCALER_SCALE[N_FEATURES] = {{{c_float_list(scaler.scale_)}}};",
        "",
        "// Pair order (i, j), i < j: " + ", ".join(
            f"({i},{j})" for i in range(len(classes)) for j in range(i + 1, len(classes))),
    ]
    coef_rows = ",\n  ".join("{" + c_float_list(row) + "}" for row in svc.coef_)
    lines += [
        "const float SVM_COEF[N_PAIRS][N_FEATURES] = {\n  " + coef_rows + "\n};",
        f"const float SVM_INTERCEPT[N_PAIRS] = {{{c_float_list(svc.intercept_)}}};",
        "",
        "// Confidence: softmax(soft vote / TEMPERATURE) over the classes, soft vote = sum of sigmoid(pair decision value).",
        f"const float TEMPERATURE = {temperature:.4f}f;",
        "",
    ]
    HEADER_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {HEADER_PATH}")

    # Test vectors: absorbance in band order, with the features and label the board should give.
    rows = []
    for s, feats, xs, label in zip(spectra, X, Xs, sk_pred):
        row = {"juice": s["juice"], "concentration": s["concentration"]}
        for b, a in zip(bands, s["absorbance"]):
            row[f"A_{b}"] = a
        for f, v in zip(CLF_FEATURES, feats):
            row[f] = v
        row["predicted"] = label
        sc = ovo_class_scores(svc.coef_, svc.intercept_, xs, len(classes))
        z = np.exp((sc - sc.max()) / temperature)
        for c, v in zip(classes, z / z.sum()):
            row[f"conf_{c}"] = v
        rows.append(row)
    TEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(TEST_PATH, index=False)
    print(f"Wrote {TEST_PATH} ({len(rows)} spectra)")
    print("Training accuracy of the exported model:", round(float((sk_pred == y).mean()), 3))


if __name__ == "__main__":
    main()
