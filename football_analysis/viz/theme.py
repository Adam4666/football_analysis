"""
football_analysis/viz/theme.py
Unified chart theme configuration
"""

import matplotlib.pyplot as plt
import matplotlib as mpl
from datetime import datetime

COLORS = {
    "background":    "#0f1117",
    "pitch_line":    "#ffffff",
    "pass_success":  "#1D9E75",
    "pass_fail":     "#D85A30",
    "shot_goal":     "#FAC775",
    "shot_miss":     "#cccccc",
    "node":          "#378ADD",
    "edge":          "#ffffff",
    "heat_cmap":     "YlOrRd",
    "text_primary":  "#ffffff",
    "text_secondary":"#aaaaaa",
    "accent":        "#378ADD",
}

FONT_SIZES = {
    "title":     16,
    "subtitle":  12,
    "label":     10,
    "caption":    8,
    "watermark":  7,
}

AUTHOR      = "football_analysis"
DATA_SOURCE = "StatsBomb Open Data"


def apply_theme():
    """Apply global matplotlib theme"""
    plt.rcParams.update({
        "figure.facecolor":   COLORS["background"],
        "axes.facecolor":     COLORS["background"],
        "text.color":         COLORS["text_primary"],
        "axes.labelcolor":    COLORS["text_primary"],
        "xtick.color":        COLORS["text_secondary"],
        "ytick.color":        COLORS["text_secondary"],
        "font.family":        "DejaVu Sans",
        "axes.unicode_minus": False,
        "figure.dpi":         150,
        "savefig.dpi":        150,
        "savefig.bbox":       "tight",
        "savefig.facecolor":  COLORS["background"],
    })


def add_footer(fig, match_info=None):
    """Add data source, author and date to figure bottom"""
    timestamp  = datetime.now().strftime("%Y-%m-%d")
    left_text  = f"Data: {DATA_SOURCE}"
    right_text = f"{AUTHOR}  |  {timestamp}"
    if match_info:
        left_text = f"{left_text}  |  {match_info}"
    fig.text(0.02, 0.01, left_text,
             fontsize=FONT_SIZES["watermark"],
             color=COLORS["text_secondary"],
             ha="left", va="bottom",
             transform=fig.transFigure)
    fig.text(0.98, 0.01, right_text,
             fontsize=FONT_SIZES["watermark"],
             color=COLORS["text_secondary"],
             ha="right", va="bottom",
             transform=fig.transFigure)


def add_title_block(fig, title, subtitle=None, top=0.97):
    """Add title and subtitle block to figure top"""
    fig.text(0.5, top, title,
             fontsize=FONT_SIZES["title"],
             color=COLORS["text_primary"],
             ha="center", va="top",
             fontweight="bold",
             transform=fig.transFigure)
    if subtitle:
        fig.text(0.5, top - 0.04, subtitle,
                 fontsize=FONT_SIZES["subtitle"],
                 color=COLORS["text_secondary"],
                 ha="center", va="top",
                 transform=fig.transFigure)


def add_legend(ax, items, loc="upper left"):
    """Add custom legend"""
    import matplotlib.patches as mpatches
    patches = [mpatches.Patch(color=c, label=l) for c, l in items]
    ax.legend(
        handles=patches, loc=loc,
        facecolor=COLORS["background"],
        edgecolor=COLORS["text_secondary"],
        labelcolor=COLORS["text_primary"],
        fontsize=FONT_SIZES["caption"],
        framealpha=0.8
    )
