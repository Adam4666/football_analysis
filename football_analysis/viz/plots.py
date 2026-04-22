"""
football_analysis/viz/plots.py
Publication-quality football visualisations
- pass_map()      : Pass map
- pass_network()  : Pass network
- heatmap()       : Touch heatmap
- shot_map()      : Shot map
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from mplsoccer import Pitch
from football_analysis.viz.theme import (
    COLORS, FONT_SIZES, apply_theme,
    add_footer, add_title_block, add_legend
)


def _short_name(full_name):
    return str(full_name).split()[-1]


def pass_map(passes_df, team, match_info=None, save_path=None):
    """
    Publication-quality pass map

    Parameters
    ----------
    passes_df  : pd.DataFrame  StatsBomb pass events
    team       : str           Team name
    match_info : str           Match description for footer
    save_path  : str           Output path (None = no save)

    Returns
    -------
    fig, ax
    """
    apply_theme()

    df = passes_df[passes_df["team"] == team].copy()
    df["x"]     = df["location"].apply(lambda l: l[0])
    df["y"]     = df["location"].apply(lambda l: l[1])
    df["end_x"] = df["pass_end_location"].apply(lambda l: l[0])
    df["end_y"] = df["pass_end_location"].apply(lambda l: l[1])

    completed = df[df["pass_outcome"].isna()]
    failed    = df[df["pass_outcome"].notna()]
    success_rate = len(completed) / len(df) * 100 if len(df) > 0 else 0

    fig = plt.figure(figsize=(14, 9))
    fig.patch.set_facecolor(COLORS["background"])
    ax  = fig.add_axes([0.02, 0.06, 0.96, 0.82])

    pitch = Pitch(
        pitch_type="statsbomb",
        pitch_color=COLORS["background"],
        line_color=COLORS["pitch_line"],
        line_alpha=0.6, linewidth=0.8
    )
    pitch.draw(ax=ax)

    pitch.arrows(
        completed["x"], completed["y"],
        completed["end_x"], completed["end_y"],
        ax=ax, color=COLORS["pass_success"],
        alpha=0.5, width=1.2, headwidth=3
    )
    pitch.arrows(
        failed["x"], failed["y"],
        failed["end_x"], failed["end_y"],
        ax=ax, color=COLORS["pass_fail"],
        alpha=0.35, width=0.9, headwidth=2.5
    )

    add_legend(ax, [
        (COLORS["pass_success"], f"Completed ({len(completed)})"),
        (COLORS["pass_fail"],    f"Incomplete ({len(failed)})"),
    ])

    ax.text(0.98, 0.02,
            f"Pass completion: {success_rate:.1f}%",
            transform=ax.transAxes,
            fontsize=FONT_SIZES["label"],
            color=COLORS["text_secondary"],
            ha="right", va="bottom")

    add_title_block(
        fig,
        title=f"{team} — Pass Map",
        subtitle=(f"Completed {len(completed)}  |  "
                  f"Incomplete {len(failed)}  |  "
                  f"Completion {success_rate:.1f}%")
    )
    add_footer(fig, match_info)

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight",
                    facecolor=fig.get_facecolor())
    plt.close(fig)
    return fig, ax


def pass_network(passes_df, team, min_passes=3,
                 match_info=None, save_path=None):
    """
    Publication-quality pass network

    Parameters
    ----------
    passes_df  : pd.DataFrame
    team       : str
    min_passes : int   Minimum passes to draw an edge
    match_info : str
    save_path  : str

    Returns
    -------
    fig, ax
    """
    apply_theme()

    df = passes_df[
        (passes_df["team"] == team) &
        (passes_df["pass_outcome"].isna())
    ].copy()

    df["x"] = df["location"].apply(lambda l: l[0])
    df["y"] = df["location"].apply(lambda l: l[1])

    player_pos = df.groupby("player").agg(
        avg_x=("x", "mean"),
        avg_y=("y", "mean"),
        touch_count=("x", "count")
    ).reset_index()
    player_pos["short"] = player_pos["player"].apply(_short_name)

    pair_counts = (
        df.groupby(["player", "pass_recipient"])
        .size().reset_index(name="pass_count")
    )
    pair_counts = pair_counts[pair_counts["pass_count"] >= min_passes]

    fig = plt.figure(figsize=(14, 9))
    fig.patch.set_facecolor(COLORS["background"])
    ax  = fig.add_axes([0.02, 0.06, 0.96, 0.82])

    pitch = Pitch(
        pitch_type="statsbomb",
        pitch_color=COLORS["background"],
        line_color=COLORS["pitch_line"],
        line_alpha=0.25, linewidth=0.6
    )
    pitch.draw(ax=ax)

    max_count = pair_counts["pass_count"].max() \
                if len(pair_counts) > 0 else 1
    max_touch = player_pos["touch_count"].max()

    for _, row in pair_counts.iterrows():
        p1 = player_pos[player_pos["player"] == row["player"]]
        p2 = player_pos[player_pos["player"] == row["pass_recipient"]]
        if len(p1) == 0 or len(p2) == 0:
            continue
        x1, y1 = p1["avg_x"].values[0], p1["avg_y"].values[0]
        x2, y2 = p2["avg_x"].values[0], p2["avg_y"].values[0]
        lw    = row["pass_count"] / max_count * 5 + 0.5
        alpha = row["pass_count"] / max_count * 0.7 + 0.1
        ax.plot([x1, x2], [y1, y2],
                color=COLORS["edge"],
                linewidth=lw, alpha=alpha, zorder=2)

    for _, player in player_pos.iterrows():
        size = (player["touch_count"] / max_touch) * 800 + 100
        pitch.scatter(
            player["avg_x"], player["avg_y"],
            s=size, color=COLORS["node"],
            edgecolors="white", linewidths=1.2,
            ax=ax, zorder=4
        )
        ax.annotate(
            player["short"],
            (player["avg_x"], player["avg_y"]),
            color="white", fontsize=7, fontweight="bold",
            ha="center", va="bottom",
            xytext=(0, 8), textcoords="offset points", zorder=5
        )

    ax.text(0.01, 0.02,
            f"Node size = touches  |  Edge width = pass frequency (≥{min_passes})",
            transform=ax.transAxes,
            fontsize=FONT_SIZES["caption"],
            color=COLORS["text_secondary"],
            ha="left", va="bottom")

    add_title_block(
        fig,
        title=f"{team} — Pass Network",
        subtitle=f"Completed passes {len(df)}  |  Showing connections ≥{min_passes} passes"
    )
    add_footer(fig, match_info)

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight",
                    facecolor=fig.get_facecolor())
    plt.close(fig)
    return fig, ax


def heatmap(events_df, team, bins=(24, 16),
            match_info=None, save_path=None):
    """
    Publication-quality touch heatmap

    Parameters
    ----------
    events_df  : pd.DataFrame
    team       : str
    bins       : tuple   Grid resolution
    match_info : str
    save_path  : str

    Returns
    -------
    fig, ax
    """
    apply_theme()

    df = events_df[events_df["team"] == team].copy()
    has_loc = df["location"].apply(lambda l: isinstance(l, list))
    df = df[has_loc & (df["position"] != "Goalkeeper")].copy()
    df["x"] = df["location"].apply(lambda l: l[0])
    df["y"] = df["location"].apply(lambda l: l[1])

    fig = plt.figure(figsize=(14, 9))
    fig.patch.set_facecolor(COLORS["background"])
    ax  = fig.add_axes([0.02, 0.06, 0.96, 0.82])

    pitch = Pitch(
        pitch_type="statsbomb",
        pitch_color=COLORS["background"],
        line_color=COLORS["pitch_line"],
        line_alpha=0.7, linewidth=0.8,
        line_zorder=3
    )
    pitch.draw(ax=ax)

    bin_statistic = pitch.bin_statistic(
        df["x"], df["y"],
        statistic="count", bins=bins
    )
    pitch.heatmap(
        bin_statistic, ax=ax,
        cmap=COLORS["heat_cmap"],
        edgecolors=COLORS["background"],
        linewidths=0.4, alpha=0.75
    )
    pitch.kdeplot(
        df["x"], df["y"], ax=ax,
        color="white", fill=False,
        alpha=0.12, levels=5, bw_adjust=0.8, zorder=2
    )

    ax.text(0.01, 0.02,
            "Darker = higher touch density  |  Goalkeeper excluded",
            transform=ax.transAxes,
            fontsize=FONT_SIZES["caption"],
            color=COLORS["text_secondary"],
            ha="left", va="bottom")

    add_title_block(
        fig,
        title=f"{team} — Touch Heatmap",
        subtitle=f"Total touches: {len(df)}"
    )
    add_footer(fig, match_info)

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight",
                    facecolor=fig.get_facecolor())
    plt.close(fig)
    return fig, ax


def shot_map(shots_df, team, match_info=None, save_path=None):
    """
    Publication-quality shot map

    Parameters
    ----------
    shots_df   : pd.DataFrame  Must contain xg column
    team       : str
    match_info : str
    save_path  : str

    Returns
    -------
    fig, ax
    """
    apply_theme()

    df = shots_df[shots_df["team"] == team].copy()
    if "xg" not in df.columns and "shot_statsbomb_xg" in df.columns:
        df["xg"] = df["shot_statsbomb_xg"]

    df["x"] = df["location"].apply(lambda l: l[0])
    df["y"] = df["location"].apply(lambda l: l[1])

    goals  = df[df["shot_outcome"] == "Goal"]
    missed = df[df["shot_outcome"] != "Goal"]
    total_xg = df["xg"].sum() if "xg" in df.columns else 0

    fig = plt.figure(figsize=(12, 8))
    fig.patch.set_facecolor(COLORS["background"])
    ax  = fig.add_axes([0.02, 0.06, 0.96, 0.82])

    pitch = Pitch(
        pitch_type="statsbomb",
        half=True,
        pitch_color=COLORS["background"],
        line_color=COLORS["pitch_line"],
        line_alpha=0.6, linewidth=0.8
    )
    pitch.draw(ax=ax)

    if len(missed) > 0 and "xg" in missed.columns:
        pitch.scatter(
            missed["x"], missed["y"],
            s=missed["xg"] * 600 + 30,
            c=COLORS["shot_miss"], alpha=0.45,
            edgecolors="#555555", linewidths=0.6,
            ax=ax, zorder=3
        )

    if len(goals) > 0 and "xg" in goals.columns:
        pitch.scatter(
            goals["x"], goals["y"],
            s=goals["xg"] * 600 + 60,
            c=COLORS["shot_goal"], alpha=0.9,
            edgecolors="#EF9F27", linewidths=1.2,
            ax=ax, zorder=4
        )

    ax.text(0.01, 0.02,
            "Circle size = xG value  |  Gold = goal",
            transform=ax.transAxes,
            fontsize=FONT_SIZES["caption"],
            color=COLORS["text_secondary"],
            ha="left", va="bottom")

    add_legend(ax, [
        (COLORS["shot_goal"], f"Goal ({len(goals)})"),
        (COLORS["shot_miss"], f"No goal ({len(missed)})"),
    ], loc="upper right")

    add_title_block(
        fig,
        title=f"{team} — Shot Map",
        subtitle=(f"Shots {len(df)}  |  "
                  f"Goals {len(goals)}  |  "
                  f"xG {total_xg:.2f}")
    )
    add_footer(fig, match_info)

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight",
                    facecolor=fig.get_facecolor())
    plt.close(fig)
    return fig, ax
