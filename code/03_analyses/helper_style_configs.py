import matplotlib.pyplot as plt

FONT_FAMILY = "DejaVu Sans"
DPI = 300
TICK_LABELSIZE = 15
AXIS_LABELSIZE = 16
TITLE_FONTSIZE = 18
LEGEND_FONTSIZE = 12
LEGEND_TITLE_FONTSIZE = 13
TITLE_FONTWEIGHT = "normal"
BG_COLOR = "#ffffff"
FULL_WIDTH = 8
SCATTER_SIZE = 50
DATA_LINEWIDTH = 1.5
REF_LINEWIDTH = 1.0
SPINE_LINEWIDTH = 0.8
GRID_LINEWIDTH = 0.5
CAPSIZE = 4
ERRORBAR_LINEWIDTH = 1.2
PAD_INCHES = 0.1


def apply_style():
    """Set global matplotlib rcParams for consistent thesis figures."""
    plt.rcParams.update({
        "font.family": FONT_FAMILY,
        "mathtext.fontset": "dejavusans",
        "figure.facecolor": BG_COLOR,
        "axes.facecolor": BG_COLOR,
        "savefig.facecolor": BG_COLOR,
        "figure.dpi": DPI,
        "savefig.dpi": DPI,
    })
