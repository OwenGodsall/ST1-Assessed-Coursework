"""Shared matplotlib style for the report figures: SciencePlots 'science', text set by LaTeX in Times.

Every report-figure script calls use_report_style() before drawing. The 'science' style
(https://github.com/garrettj403/SciencePlots) sets boxed axes, inward major and minor ticks,
thin lines, frameless legends and text.usetex = True. On top of it this module sets Times (the
report class is loaded with the `times` option), ticks on the left and bottom axes only, left-aligned titles, 400 dpi raster output, and
LaTeX definitions for the Unicode symbols used in labels (arrows, minus, times, plus-minus).

Because all text goes through LaTeX:
  - write a literal per cent sign as \\% (an unescaped % starts a LaTeX comment and silently cuts the label);
  - write underscores, & and # escaped, or inside $...$;
  - fontweight="bold" and style="italic" are ignored: use bold() and italic() below.

Needs the SciencePlots package (pip install SciencePlots) and a LaTeX installation with the
type1ec (cm-super), mathptmx, amsmath and amssymb packages on the PATH (TeX Live or MiKTeX).
"""
import matplotlib.pyplot as plt
import scienceplots  # noqa: F401  (registers the 'science' styles)

UNICODE_PREAMBLE = "".join([
    r"\DeclareUnicodeCharacter{2192}{\ensuremath{\rightarrow}}",
    r"\DeclareUnicodeCharacter{2190}{\ensuremath{\leftarrow}}",
    r"\DeclareUnicodeCharacter{2191}{\ensuremath{\uparrow}}",
    r"\DeclareUnicodeCharacter{2193}{\ensuremath{\downarrow}}",
    r"\DeclareUnicodeCharacter{2212}{\ensuremath{-}}",
    r"\DeclareUnicodeCharacter{00D7}{\ensuremath{\times}}",
    r"\DeclareUnicodeCharacter{00B1}{\ensuremath{\pm}}",
    r"\DeclareUnicodeCharacter{2248}{\ensuremath{\approx}}",
    r"\DeclareUnicodeCharacter{2264}{\ensuremath{\leq}}",
    r"\DeclareUnicodeCharacter{2265}{\ensuremath{\geq}}",
    r"\DeclareUnicodeCharacter{22EE}{\ensuremath{\vdots}}",
])


def use_report_style(rc=None):
    """Apply the SciencePlots 'science' style plus the report settings; rc overrides any of them."""
    plt.style.use("science")
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Times"],
        "text.latex.preamble": plt.rcParams["text.latex.preamble"] + " " + UNICODE_PREAMBLE,
        "axes.titlelocation": "left",
        "xtick.top": False,  # ticks on the left and bottom axes only (Owen, 15 December)
        "ytick.right": False,
        "savefig.dpi": 400,
        "savefig.pad_inches": 0.02,
    })
    if rc:
        plt.rcParams.update(rc)


def bold(s):
    """Bold text under usetex, one line at a time (fontweight is ignored when LaTeX sets the text)."""
    return "\n".join(r"\textbf{" + line + "}" if line else line for line in s.split("\n"))


def italic(s):
    """Italic text under usetex, one line at a time (style='italic' is ignored when LaTeX sets the text)."""
    return "\n".join(r"\textit{" + line + "}" if line else line for line in s.split("\n"))


def heatmap_ticks(ax):
    """Remove the minor and the top and right ticks that the style adds, for image and category axes."""
    ax.minorticks_off()
    ax.tick_params(which="both", top=False, right=False)


def three_two_axes(fig, hspace=0.55, wspace=0.38):
    """Five panels, three on the top row and two centred below (Owen, 16 December 2026).

    Built on a 2 x 6 grid: each panel spans two columns, and the bottom row starts one column in.
    wspace is the gap between panels as a fraction of a panel's width, as in plt.subplots.
    """
    gs = fig.add_gridspec(2, 6, hspace=hspace, wspace=2 * wspace / (1 - wspace))
    spans = [(0, 0), (0, 2), (0, 4), (1, 1), (1, 3)]
    return [fig.add_subplot(gs[r, c:c + 2]) for r, c in spans]
