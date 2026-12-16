"""Report figures and tables for the juice classifier: shape features and SNV, side by side.

Reads data/concentration-series/juice-analysis-set-20261212.csv and writes
(paths relative to ST1-Principles-of-Sensing-Report/):
  figures/final/fig-4-7-confusion-matrices-snv.pdf, fig-4-7-confusion-matrices-shape.pdf
      decision tree, leave one run out: (a) five juices, (b) three colour classes
  figures/final/fig-4-8-snv-spectra.pdf
      SNV spectra of every sample, one panel per colour class, partner juices overlaid
  figures/final/fig-4-8-shape-feature-distributions.pdf
      the five shape features of every spectrum, by juice
  figures/final/fig-4-9-misclassified-spectra-snv.pdf
      every run with spectra the SNV decision tree misclassifies, against the medians of the
      true class (other runs) and of the class it was given
  figures/reference/confusion-matrices-all-models-snv.pdf, -shape.pdf
      leave-one-run-out confusion matrices for every model and both tasks (for reference)
  sections/classifier-results-table.tex   LaTeX table: decision tree, random forest and the uniform random
      baseline, both feature sets, leave one run out; mean balanced accuracy over seeds 0 to 9 and 42,
      with the range over those seeds
  tables/classifier-balanced-accuracy.csv the per-seed balanced accuracies behind the table, with n tested

Changed 16 December 2026 (Owen): the table drops the linear SVM and reports the mean and range over 11
seeds instead of seed 42 alone (the figures still use seed 42). Later the same day Owen tried removing batch 0 with a depth-4 tree, then went back (16 December,
09:27): batch 0 is included, leave one run out uses all 19 runs, the tree is depth 3 again, and the table
has one day-transfer column, train on 9 December (batches 1 to 3), test on 4 to 8 December (batch 0, no
cranberry). The 4 to 8 -> 9 December direction is not reported.

Same data, features, models (logistic regression removed, 15 December) and evaluations as software/juice_pipeline_grouped_evaluation.ipynb
(12 December 2026): the 121 spectra with in_reduced_set True, 10 bands (F1_405 and F2_425 dropped),
19 runs, seed 42. Shape: centroid, width, slope, area and spectral entropy of the min-max
normalised spectrum. SNV: each spectrum minus its own mean, divided by its own standard deviation.
Checked on 15 December 2026 with scikit-learn 1.7.2: every balanced accuracy matches the notebook.
Refuses to overwrite existing outputs unless run with --overwrite; --outdir writes everything to
one other folder (for testing). Needs numpy, pandas, scipy, scikit-learn, matplotlib, SciencePlots and LaTeX (see report_style.py).
"""
import argparse
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from report_style import bold, heatmap_ticks, italic, use_report_style  # noqa: F401
import numpy as np
import pandas as pd
from scipy.integrate import trapezoid
from scipy.stats import entropy, linregress
from sklearn.base import clone
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import balanced_accuracy_score, confusion_matrix
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "concentration-series" / "juice-analysis-set-20261212.csv"
REPORT = ROOT / "ST1-Principles-of-Sensing-Report"
FINAL, REFERENCE = REPORT / "figures" / "final", REPORT / "figures" / "reference"
OUTPUTS = {
    "cm_snv": FINAL / "fig-4-7-confusion-matrices-snv.pdf",
    "cm_shape": FINAL / "fig-4-7-confusion-matrices-shape.pdf",
    "snv_spectra": FINAL / "fig-4-8-snv-spectra.pdf",
    "shape_features": FINAL / "fig-4-8-shape-feature-distributions.pdf",
    "misclassified": FINAL / "fig-4-9-misclassified-spectra-snv.pdf",
    "ref_snv": REFERENCE / "confusion-matrices-all-models-snv.pdf",
    "ref_shape": REFERENCE / "confusion-matrices-all-models-shape.pdf",
    "tex": REPORT / "sections" / "classifier-results-table.tex",
    "csv": REPORT / "tables" / "classifier-balanced-accuracy.csv",
}
SEED = 42
JUICES = ["apple", "orange", "pineapple", "blackcurrant", "cranberry"]
COLOURS = ["pale", "yellow-orange", "red-purple"]
DROP_BANDS = ["F1_405", "F2_425"]
FEATURE_SETS = ["shape", "snv"]
FS_LABEL = {"shape": "Shape features", "snv": "SNV"}
SHAPE_LABELS = ["Centroid (nm)", "Width (nm)", "Slope (per 100 nm)", "Area", "Entropy (bits)"]
CLASS_PANELS = [("Pale", ["apple"]), ("Yellow-orange", ["orange", "pineapple"]),
                ("Red-purple", ["blackcurrant", "cranberry"])]
JUICE_COLOURS = {"apple": "#6B7F2A", "orange": "#D55E00", "pineapple": "#B8860B",
                 "blackcurrant": "#5B2A86", "cranberry": "#C2185B"}
CLASS_COLOURS = {"pale": "#6B7F2A", "yellow-orange": "#D55E00", "red-purple": "#5B2A86"}
MODELS = {
    "Uniform random (baseline)": DummyClassifier(strategy="uniform", random_state=SEED),
    "Linear SVM": SVC(kernel="linear", C=1.0, random_state=SEED),
    "Decision tree": DecisionTreeClassifier(max_depth=3, random_state=SEED),
    "Random forest": RandomForestClassifier(n_estimators=200, random_state=SEED, n_jobs=-1),
}
REAL_MODELS = [m for m in MODELS if not m.startswith("Uniform")]
CM_MODEL = "Decision tree"
SCHEMES = ["leave one run out", "train 9 Dec, test 4-8 Dec"]  # 16 December 2026 (Owen): one transfer direction only
TABLE_MODELS = ["Decision tree", "Random forest"]  # linear SVM removed from the table 16 December 2026 (Owen)
BASELINE = "Uniform random (baseline)"
SEEDS = list(range(10)) + [42]  # the table reports the mean and range over these
TASKS = {"juice": JUICES, "colour": COLOURS}
WIDTH_IN = 6.0  # report text width is about 6.05 in


# ---------------------------------------------------------------- data and features
def shape_features(wl, a):
    a_norm = (a - a.min()) / (a.max() - a.min())
    centroid = np.average(wl, weights=a_norm)
    return [centroid,
            np.sqrt(np.average((wl - centroid) ** 2, weights=a_norm)),
            linregress(wl, a_norm).slope * 100,
            trapezoid(a_norm, wl) / (wl[-1] - wl[0]),
            entropy(a_norm / a_norm.sum(), base=2)]


def snv(X):
    X = np.asarray(X, float)
    return (X - X.mean(axis=1, keepdims=True)) / X.std(axis=1, keepdims=True)


def load():
    d = pd.read_csv(DATA)
    d = d[d["in_reduced_set"] & ~d["band"].isin(DROP_BANDS)]
    bands = d.drop_duplicates("band").sort_values("wavelength_nm")
    order, wl = bands["band"].tolist(), bands["wavelength_nm"].to_numpy(float)
    X, A, meta = [], [], []
    for (batch, juice, conc), s in d.groupby(["batch", "juice", "concentration"]):
        a = s.set_index("band").reindex(order)["absorbance"].to_numpy(float)
        A.append(a)
        X.append(shape_features(wl, a))
        meta.append({"juice": juice, "colour": s["colour_class"].iloc[0], "run": s["run"].iloc[0],
                     "batch": batch, "concentration": conc, "period": s["period"].iloc[0]})
    return {"shape": np.array(X), "snv": np.array(A)}, wl, pd.DataFrame(meta)


def feature_steps(fs):
    return [FunctionTransformer(snv), StandardScaler()] if fs == "snv" else [StandardScaler()]


# ---------------------------------------------------------------- evaluation
def make_splits(meta, y, scheme):
    """Leave one run out over all 19 runs, or train on 9 December and test on 4 to 8 December
    (classes seen in training only)."""
    if scheme == SCHEMES[0]:
        return list(LeaveOneGroupOut().split(y, y, meta["run"]))
    tr = np.where(meta["period"] == "9 Dec")[0]
    te = np.where(meta["period"] == "4-8 Dec")[0]
    return [(tr, te[np.isin(y[te], y[tr])])]


def evaluate(data, meta):
    rows, preds = [], {}
    for fs in FEATURE_SETS:
        X = data[fs]
        for task in TASKS:
            y = meta[task].to_numpy()
            for scheme in SCHEMES:
                splits = make_splits(meta, y, scheme)
                for name, model in MODELS.items():
                    pred = np.full(len(y), None, dtype=object)
                    for tr, te in splits:
                        pred[te] = make_pipeline(*feature_steps(fs), clone(model)).fit(X[tr], y[tr]).predict(X[te])
                    mask = pred != None  # noqa: E711
                    with warnings.catch_warnings():
                        warnings.simplefilter("ignore")  # a model may predict a class absent from a day's test set
                        ba = balanced_accuracy_score(y[mask], pred[mask].astype(str))
                    rows.append({"features": fs, "task": task, "scheme": scheme, "model": name,
                                 "n_tested": int(mask.sum()), "balanced_accuracy": ba})
                    preds[(fs, task, scheme, name)] = pred
    return pd.DataFrame(rows), preds


def seed_spread(data, meta):
    """Leave-one-run-out balanced accuracy for each table model, feature set, task and seed in SEEDS."""
    rows = []
    for fs in FEATURE_SETS:
        X = data[fs]
        for task in TASKS:
            y = meta[task].to_numpy()
            for scheme in SCHEMES:
                splits = make_splits(meta, y, scheme)
                for name in TABLE_MODELS + [BASELINE]:
                    for seed in SEEDS:
                        model = clone(MODELS[name]).set_params(random_state=seed)
                        pred = np.full(len(y), None, dtype=object)
                        for tr, te in splits:
                            pred[te] = make_pipeline(*feature_steps(fs), clone(model)).fit(X[tr], y[tr]).predict(X[te])
                        mask = pred != None  # noqa: E711
                        with warnings.catch_warnings():
                            warnings.simplefilter("ignore")  # a model may predict cranberry, absent from batch 0
                            ba = balanced_accuracy_score(y[mask], pred[mask].astype(str))
                        rows.append({"features": fs, "task": task, "scheme": scheme, "model": name, "seed": seed,
                                     "n_tested": int(mask.sum()), "balanced_accuracy": ba})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- figures
def style():
    use_report_style({'font.size': 9, 'axes.labelsize': 9, 'axes.titlesize': 9, 'axes.titleweight': 'normal', 'axes.titlelocation': 'left', 'xtick.labelsize': 7, 'ytick.labelsize': 7, 'legend.fontsize': 8, 'savefig.dpi': 400})


def cms_for(meta, preds, fs, model):
    out = {}
    for task, labels in TASKS.items():
        y = meta[task].to_numpy()
        out[task] = confusion_matrix(y, preds[(fs, task, SCHEMES[0], model)].astype(str), labels=labels)
    return out


def draw_cm(ax, cm, labels, title, fontsize=9, ticklabels=True):
    share = cm / cm.sum(axis=1, keepdims=True)
    im = ax.imshow(share, cmap="Blues", vmin=0, vmax=1)
    for i in range(cm.shape[0]):
        for k in range(cm.shape[1]):
            ax.text(k, i, str(cm[i, k]), ha="center", va="center", fontsize=fontsize,
                    color="white" if share[i, k] > 0.55 else "black")
    ax.set_xticks(range(len(labels)), labels if ticklabels else [], rotation=35, ha="right", rotation_mode="anchor")
    ax.set_yticks(range(len(labels)), labels if ticklabels else [])
    ax.set_title(title, loc="left")
    for side in ax.spines.values():
        side.set_visible(True)
    ax.minorticks_off()
    ax.tick_params(which="both", length=0, top=False, right=False)  # no tick marks on the matrix; labels kept
    return im


def figure_cm(cms, path):
    c = cms["juice"]
    errors = int(c.sum() - np.trace(c))
    within = int(c[1, 2] + c[2, 1] + c[3, 4] + c[4, 3])
    fig = plt.figure(figsize=(WIDTH_IN, 2.9))
    a1 = fig.add_axes([0.17, 0.25, 0.40, 0.58])
    a2 = fig.add_axes([0.70, 0.48, 0.24, 0.35])
    draw_cm(a1, c, JUICES, f"Five juices: {within} of {errors} errors\nwithin a colour pair")
    a1.set_xlabel("Predicted")
    a1.set_ylabel("True")
    im = draw_cm(a2, cms["colour"], COLOURS,
                 f"Colour classes:\n{np.trace(cms['colour'])} of {cms['colour'].sum()} correct")
    a2.set_xlabel("Predicted")
    fig.canvas.draw()
    p1 = a1.get_position()
    cell = p1.height / 5  # equal cell size in both panels
    a2.set_position([0.70, p1.y1 - 3 * cell, p1.width * 3 / 5, 3 * cell])
    p2 = a2.get_position()
    cax = fig.add_axes([p2.x1 + 0.025, p2.y0, 0.015, p2.height])
    cb = fig.colorbar(im, cax=cax)
    cb.set_label("Share of true class")
    cb.outline.set_visible(False)
    for ax, letter in [(a1, "a"), (a2, "b")]:
        bb = ax.get_position()
        fig.text(bb.x0 - 0.13, bb.y1 + 0.13, bold(letter), fontsize=10, va="bottom")
    fig.savefig(path)
    plt.close(fig)


def figure_cm_reference(meta, preds, res, fs, path):
    """Every model, both tasks, leave one run out. For reference, not sized for the report."""
    fig, axs = plt.subplots(2, 4, figsize=(10, 5.6), gridspec_kw={"height_ratios": [5, 3], "hspace": 0.55, "wspace": 0.45})
    for col, model in enumerate(REAL_MODELS):
        cms = cms_for(meta, preds, fs, model)
        for row, (task, labels) in enumerate(TASKS.items()):
            ba = res.query("features == @fs and task == @task and scheme == @SCHEMES[0] and model == @model")["balanced_accuracy"].iloc[0]
            draw_cm(axs[row, col], cms[task], labels, f"{model}\n{'five juices' if task == 'juice' else 'colour classes'}, BA {ba:.2f}",
                    fontsize=8, ticklabels=True)
    fig.suptitle(f"{FS_LABEL[fs]}: leave-one-run-out confusion matrices (rows true, columns predicted; counts are spectra)",
                 x=0.06, ha="left", fontsize=10)
    fig.savefig(path)
    plt.close(fig)


def figure_snv(A, wl, meta, path):
    S = snv(A)
    juices = meta["juice"].to_numpy()
    fig, axs = plt.subplots(1, 3, figsize=(WIDTH_IN, 2.4), sharey=True, gridspec_kw={"wspace": 0.08})
    for ax, (title, members) in zip(axs, CLASS_PANELS):
        for k, juice in enumerate(members):
            ls = "-" if k == 0 else "--"
            for r in S[juices == juice]:
                ax.plot(wl, r, color=JUICE_COLOURS[juice], lw=0.4, alpha=0.35, ls=ls)
            ax.plot(wl, np.median(S[juices == juice], axis=0), color=JUICE_COLOURS[juice], lw=1.8, ls=ls,
                    marker="o", ms=2.5, label=f"{juice} (n = {(juices == juice).sum()})")
        ax.set_title(title, loc="left")
        ax.set_xlabel("Band centre (nm)")
        ax.legend(loc="upper right", frameon=False, fontsize=7, handlelength=2.2)
        ax.margins(x=0.03)
    axs[0].set_ylabel("SNV absorbance")
    for ax in axs[1:]:
        ax.tick_params(axis="y", length=0)
    fig.savefig(path)
    plt.close(fig)


def figure_shape(X, meta, path):
    order = JUICES[::-1]
    rng = np.random.default_rng(SEED)
    fig, axs = plt.subplots(1, 5, figsize=(WIDTH_IN, 2.3), sharey=True, gridspec_kw={"wspace": 0.15})
    for f, ax in enumerate(axs):
        for yi, juice in enumerate(order):
            v = X[meta["juice"].to_numpy() == juice, f]
            ax.scatter(v, yi + rng.uniform(-0.15, 0.15, len(v)), s=6, color=JUICE_COLOURS[juice], alpha=0.75, lw=0)
            ax.plot([np.median(v)] * 2, [yi - 0.3, yi + 0.3], color="black", lw=1.4)
        ax.set_xlabel(SHAPE_LABELS[f])
        ax.margins(x=0.08, y=0.06)
        ax.locator_params(axis="x", nbins=3)
    axs[0].set_yticks(range(len(order)), order)
    for ax in axs:
        ax.tick_params(axis="y", which="minor", left=False, right=False)  # juices are categories
    for ax in axs[1:]:
        ax.tick_params(axis="y", length=0)
    fig.savefig(path)
    plt.close(fig)


def figure_misclassified(A, wl, meta, preds, path):
    """One panel per (task, run) with SNV decision-tree errors, five-juice task first."""
    S = snv(A)
    panels = []
    for task in TASKS:
        y = meta[task].to_numpy()
        p = preds[("snv", task, SCHEMES[0], CM_MODEL)].astype(str)
        wrong = meta[p != y].assign(given=p[p != y])
        for (run, given), w in wrong.groupby(["run", "given"], sort=False):
            panels.append((task, run, w.index.to_numpy(), given))
    if not panels:
        print("misclassified figure: the SNV decision tree makes no errors; figure not written")
        return
    fig, axs = plt.subplots(1, len(panels), figsize=(WIDTH_IN, 2.6), sharey=True, gridspec_kw={"wspace": 0.1})
    axs = np.atleast_1d(axs)
    for ax, (task, run, idx, given) in zip(axs, panels):
        col = meta[task].to_numpy()
        true = col[idx[0]]
        r = meta.loc[idx[0]]
        n_run = int((meta["run"] == run).sum())
        concs = ", ".join(f"{c:g}" for c in sorted(meta.loc[idx, "concentration"]))
        true_med = np.median(S[(col == true) & (meta["run"] != run).to_numpy()], axis=0)
        given_med = np.median(S[col == given], axis=0)
        given_colour = (JUICE_COLOURS if task == "juice" else CLASS_COLOURS)[given]
        for i in idx:
            ax.plot(wl, S[i], color=JUICE_COLOURS[r["juice"]], lw=0.8, alpha=0.6)
        ax.plot(wl, true_med, color="black", lw=1.6, label=f"{true}, other runs")
        ax.plot(wl, given_med, color=given_colour, lw=1.6, ls="--", label=f"{given} (given)")
        ax.plot([], [], color=JUICE_COLOURS[r["juice"]], lw=0.8, label="misclassified")
        ax.set_title(f"{r['batch'].capitalize()} {r['juice']} → {given}\n"
                     f"({'five juices' if task == 'juice' else 'colour classes'}; {len(idx)} of {n_run} spectra)",
                     loc="left", fontsize=8)
        print(f"misclassified panel: {r['batch']} {r['juice']} -> {given} ({task}): {concs} %")
        ax.legend(loc="upper right", frameon=False, fontsize=7, handlelength=1.8)
        ax.set_xlabel("Band centre (nm)")
    axs[0].set_ylim(-1.6, 3.6)
    axs[0].set_yticks([-1, 0, 1, 2])
    axs[0].set_ylabel("SNV absorbance")
    for ax in axs[1:]:
        ax.tick_params(axis="y", length=0)
    fig.savefig(path)
    plt.close(fig)


# ---------------------------------------------------------------- table
STACK = "\\begin{{tabular}}[b]{{@{{}}c@{{}}}}{}\\\\{}\\end{{tabular}}"  # two-line header cell


def latex_table(seeds):
    """Mean (min--max) balanced accuracy over SEEDS, for both schemes."""
    g = seeds.groupby(["features", "model", "task", "scheme"])["balanced_accuracy"]
    stats = pd.DataFrame({"mean": g.mean(), "min": g.min(), "max": g.max()})

    def cell(fs, model, task, scheme):
        r = stats.loc[(fs, model, task, scheme)]
        return f"{r['mean']:.2f} ({r['min']:.2f}--{r['max']:.2f})"

    def row(label, fs, model):
        return f"    {label} & " + " & ".join(cell(fs, model, t, sc) for t in TASKS for sc in SCHEMES) + " \\\\"

    head = [STACK.format("Leave", "run out"), STACK.format("9 Dec", "$\\rightarrow$ 4--8 Dec")]
    lines = [
        "% Generated by software/make_report_figures_classification.py from juice-analysis-set-20261212.csv. Do not edit by hand.",
        "% Needs booktabs (loaded in the preamble). Mean balanced accuracy over seeds "
        + ", ".join(str(s) for s in SEEDS) + "; range over those seeds in brackets.",
        "% Leave run out: all 19 runs (121 spectra). 9 Dec -> 4--8 Dec: trained on batches 1 to 3, tested on batch 0 (no cranberry).",
        "\\begin{table}[htbp]",
        "  \\centering",
        "  \\small",
        "  \\caption[Classifier balanced accuracy]{}",  # long caption left for Owen to write; short entry for the list of tables
        "  \\label{tab:classifier}",
        "  \\begin{tabular}{@{}lcccc@{}}",
        "    \\toprule",
        "    & \\multicolumn{2}{c}{Five juices} & \\multicolumn{2}{c}{Three colour classes} \\\\",
        "    \\cmidrule(lr){2-3} \\cmidrule(l){4-5}",
        "    Model & " + " & ".join(2 * head) + " \\\\",
        "    \\midrule",
        row("Random baseline", "shape", BASELINE),
    ]
    for fs in FEATURE_SETS:
        lines += ["    \\addlinespace", f"    \\multicolumn{{5}}{{@{{}}l}}{{\\emph{{{FS_LABEL[fs]}}}}} \\\\"]
        for model in TABLE_MODELS:
            lines.append(row(f"\\quad {model}", fs, model))
    lines += ["    \\bottomrule", "  \\end{tabular}", "\\end{table}", ""]
    return "\n".join(lines)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--outdir", type=Path, help="write all outputs to this folder instead")
    args = ap.parse_args()
    outs = {k: (args.outdir / p.name if args.outdir else p) for k, p in OUTPUTS.items()}
    if not args.overwrite and any(p.exists() for p in outs.values()):
        raise SystemExit("Output exists; rerun with --overwrite: " + ", ".join(str(p) for p in outs.values() if p.exists()))
    for p in outs.values():
        p.parent.mkdir(parents=True, exist_ok=True)
    data, wl, meta = load()
    print(f"{len(meta)} spectra from {meta['run'].nunique()} runs")
    res, preds = evaluate(data, meta)
    style()
    for fs in FEATURE_SETS:
        figure_cm(cms_for(meta, preds, fs, CM_MODEL), outs[f"cm_{fs}"])
        figure_cm_reference(meta, preds, res, fs, outs[f"ref_{fs}"])
    figure_snv(data["snv"], wl, meta, outs["snv_spectra"])
    figure_shape(data["shape"], meta, outs["shape_features"])
    figure_misclassified(data["snv"], wl, meta, preds, outs["misclassified"])
    seeds = seed_spread(data, meta)
    s42 = seeds[seeds["seed"] == SEED].set_index(["features", "task", "scheme", "model"])["balanced_accuracy"]
    r42 = res.set_index(["features", "task", "scheme", "model"])["balanced_accuracy"].reindex(s42.index)
    assert np.allclose(s42, r42), "seed 42 in the seed loop does not match the main evaluation"
    seeds.to_csv(outs["csv"], index=False)
    outs["tex"].write_text(latex_table(seeds), encoding="utf-8")
    print(seeds.groupby(["task", "scheme", "features", "model"])["balanced_accuracy"].agg(["mean", "min", "max"]).round(2).to_string())
    for p in outs.values():
        print("wrote", p)


if __name__ == "__main__":
    main()
