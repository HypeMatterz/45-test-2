import os

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import display

from helper_style_configs import (
    apply_style, DPI, TICK_LABELSIZE, LEGEND_FONTSIZE, TITLE_FONTWEIGHT, BG_COLOR,
    FULL_WIDTH, AXIS_LABELSIZE, TITLE_FONTSIZE, SCATTER_SIZE,
    DATA_LINEWIDTH, REF_LINEWIDTH, SPINE_LINEWIDTH, GRID_LINEWIDTH,
    CAPSIZE, ERRORBAR_LINEWIDTH, PAD_INCHES, LEGEND_TITLE_FONTSIZE,
)

apply_style()

# ── Theme constants ────────────────────────────────────────────────────────
_BG = BG_COLOR
_FG = "#000000"
_SPINE = "#000000"

DEFAULT_PALETTE = [
    '#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd',
    '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf',
]

DEFAULT_LABEL_MAP = {
    "Voice_Gender": "Voice Gender",
    "Voice_Gender_bin": "Voice Gender",
    "Artificiality": "Artificiality",
    "Artificiality_bin_scaled": "Artificiality",
    "Respondent_Gender": "Respondent Gender",
    "Respondent_Gender_bin": "Respondent Gender",
    "Age_Group": "Age Group",
    "Age_Group_num": "Age Group",
    "Income_Group": "Income Level",
    "Income_num": "Income Level",
    "Political_Views": "Political Views",
    "Political_Views_num": "Political Views",
    "Region": "Region",
    "Topic": "Topic",
    "Relationship": "Intimate Relationship Status",
    "Education": "Education Level",
    "Education_num": "Education Level",
    "Race": "Race",
    "Children_Count": "Children Count",
    "Agree": "Agreement",
    "Agree_std": "Agreement (std)",
    "Competency": "Competency",
    "Competency_std": "Competency (std)",
    "Trust": "Trust",
    "Trust_std": "Trust (std)",
    "Comfort": "Comfort",
    "Comfort_std": "Comfort (std)",
    "Pleasant": "Pleasantness",
    "Pleasant_std": "Pleasantness (std)",
    "Eerie": "Eeriness",
    "Eerie_std": "Eeriness (std)",
    "AgeGrp_36_55": "Age Group: 36-55",
    "AgeGrp_56_65": "Age Group: 56-65",
    "AgeGrp_66+": "Age Group: 66+",
    "Income_Low": "Income: Low",
    "Income_Lower-Middle": "Income: Lower-Middle",
    "Income_Upper-Middle": "Income: Upper-Middle",
    "Income_Upper": "Income: Upper",
    "Income_Missing": "Income: Not Shared",
    "PolViews_Conservative": "Political Views: Conservative",
    "PolViews_Liberal": "Political Views: Liberal",
    "PolViews_Not Comfortable Sharing": "Political Views: Not Shared",
    "PolViews_Very Conservative": "Political Views: Very Conservative",
    "PolViews_Very Liberal": "Political Views: Very Liberal",
    "Region_Midwest": "Region: Midwest",
    "Region_Northeast": "Region: Northeast",
    "Region_West": "Region: West",
}


# ═══════════════════════════════════════════════════════════════════════════
# DATA HELPER
# ═══════════════════════════════════════════════════════════════════════════

def get_obs_means(df, dv, x_col, color_col=None,
                  filter_col=None, filter_val=None):
    """Compute observed means and standard errors grouped by x_col.

    Parameters
    ----------
    df : DataFrame
    dv : str
        Column name for the dependent variable.
    x_col : str
        Column for the x-axis grouping.
    color_col : str or None
        Optional second grouping variable (for color/hue).
    filter_col : str or None
        Column to filter on before computing means.
    filter_val : scalar or list
        Value(s) to keep in filter_col.

    Returns
    -------
    DataFrame with columns: x_col, [color_col], mean, sem, n
    """
    data = df.copy()

    if filter_col is not None and filter_val is not None:
        if isinstance(filter_val, list):
            data = data[data[filter_col].isin(filter_val)]
        else:
            data = data[data[filter_col] == filter_val]

    group_cols = [x_col]
    if color_col is not None:
        group_cols.append(color_col)

    grouped = data.groupby(group_cols)[dv]
    stats = grouped.agg(
        mean='mean', sem='sem', n='count',
    ).reset_index()

    return stats


# ═══════════════════════════════════════════════════════════════════════════
# LINE PLOT
# ═══════════════════════════════════════════════════════════════════════════

def obs_means_line_plot(
    df, dv, x_col, color_col=None,
    filter_col=None, filter_val=None,
    x_order=None, color_order=None,
    title=None, xlabel=None, ylabel=None,
    label_map=None, palette=None,
    legend_title=None, legend_labels=None,
    figsize=None, dpi=DPI, ax=None,
    savepath=None, show=True, legend=True, font_scale=1.0,
):
    """Line plot of observed means with error bars."""
    if label_map is None:
        label_map = DEFAULT_LABEL_MAP
    if palette is None:
        palette = DEFAULT_PALETTE

    stats = get_obs_means(
        df, dv, x_col,
        color_col=color_col,
        filter_col=filter_col,
        filter_val=filter_val,
    )

    own_fig = ax is None
    if own_fig:
        fig, ax = plt.subplots(
            figsize=figsize, dpi=dpi, facecolor=_BG,
        )
    else:
        fig = ax.get_figure()
    ax.set_facecolor(_BG)

    if color_col is not None:
        if color_order is not None:
            levels = color_order
        else:
            levels = (
                stats.groupby(color_col)['mean']
                .mean().sort_values(ascending=False).index.tolist()
            )

        if isinstance(palette, dict):
            color_map = palette
        else:
            color_map = {
                lv: palette[i % len(palette)]
                for i, lv in enumerate(levels)
            }

        for lv in levels:
            grp = stats[stats[color_col] == lv]
            if x_order is not None:
                grp = grp.set_index(x_col).reindex(x_order).reset_index()
            c = color_map.get(lv, '#333333')
            display_label = (
                legend_labels.get(lv, lv)
                if legend_labels else str(lv)
            )
            ax.scatter(
                grp[x_col], grp['mean'],
                s=SCATTER_SIZE, color=c, zorder=5, label=display_label,
            )
            ax.errorbar(
                grp[x_col], grp['mean'], yerr=grp['sem'],
                fmt='none', capsize=CAPSIZE, color=c, linewidth=DATA_LINEWIDTH,
            )
            ax.plot(
                grp[x_col], grp['mean'],
                linestyle='-', color=c, linewidth=DATA_LINEWIDTH,
            )

        if legend:
            leg_title = legend_title if legend_title is not None else label_map.get(color_col, color_col)
            ax.legend(
                title=leg_title, loc='best',
                fontsize=LEGEND_FONTSIZE * font_scale, title_fontsize=LEGEND_TITLE_FONTSIZE * font_scale,
            )
    else:
        if x_order is not None:
            stats = stats.set_index(x_col).reindex(x_order).reset_index()
        c = palette[0] if isinstance(palette, list) else '#1f77b4'
        ax.scatter(
            stats[x_col], stats['mean'],
            s=SCATTER_SIZE, color=c, zorder=5,
        )
        ax.errorbar(
            stats[x_col], stats['mean'], yerr=stats['sem'],
            fmt='none', capsize=CAPSIZE, color=c, linewidth=DATA_LINEWIDTH,
        )
        ax.plot(
            stats[x_col], stats['mean'],
            linestyle='-', color=c, linewidth=DATA_LINEWIDTH,
        )

    if x_order is not None:
        tick_labels = [label_map.get(str(v), str(v)) for v in x_order]
        ax.set_xticks(x_order)
        has_long_labels = any(len(str(t)) > 6 for t in tick_labels)
        ax.set_xticklabels(
            tick_labels, fontsize=TICK_LABELSIZE * font_scale,
            rotation=30 if has_long_labels else 0,
            ha="right" if has_long_labels else "center",
        )
    else:
        ax.tick_params(axis='x', labelsize=TICK_LABELSIZE * font_scale)

    if xlabel is None:
        xlabel = label_map.get(x_col, x_col)
    if ylabel is None:
        ylabel = f"Mean {label_map.get(dv, dv)}"
    if title is None:
        title = f"Observed Means of {label_map.get(dv, dv)} by {xlabel}"
        if filter_col and filter_val:
            fv = filter_val if isinstance(filter_val, str) else str(filter_val)
            title += f" ({fv})"

    ax.set_xlabel(xlabel, fontsize=AXIS_LABELSIZE * font_scale)
    ax.set_ylabel(ylabel, fontsize=AXIS_LABELSIZE * font_scale)
    ax.set_title(title, fontsize=TITLE_FONTSIZE * font_scale, fontweight=TITLE_FONTWEIGHT)
    ax.tick_params(axis='y', labelsize=TICK_LABELSIZE * font_scale)

    for spine in ax.spines.values():
        spine.set_linewidth(SPINE_LINEWIDTH)
        spine.set_color(_SPINE)

    ax.grid(axis="y", color="black", linestyle=":", linewidth=GRID_LINEWIDTH, alpha=0.3)

    if own_fig:
        plt.tight_layout()
        if savepath:
            os.makedirs(os.path.dirname(savepath) or ".", exist_ok=True)
            fig.savefig(
                savepath, dpi=dpi, facecolor=_BG,
                bbox_inches="tight", pad_inches=PAD_INCHES,
            )
            print(f"  Saved: {savepath}")
        if show:
            plt.show()

    display(stats)
    return ax, stats


# ═══════════════════════════════════════════════════════════════════════════
# BAR PLOT
# ═══════════════════════════════════════════════════════════════════════════

def obs_means_bar_plot(
    df, dv, x_col, color_col=None,
    filter_col=None, filter_val=None,
    x_order=None, color_order=None,
    title=None, xlabel=None, ylabel=None,
    label_map=None, palette=None,
    legend_title=None, legend_labels=None,
    bar_width=None, figsize=None, dpi=DPI, ax=None,
    savepath=None, show=True,
):
    """Bar plot of observed means with error bars.

    Parameters
    ----------
    df : DataFrame
    dv : str
        Dependent variable column (y-axis values).
    x_col : str
        Grouping variable for the x-axis.
    color_col : str or None
        Optional second grouping variable (grouped bars).
    filter_col : str or None
        Column to filter on (e.g., "Topic").
    filter_val : scalar or list
        Value(s) to keep (e.g., "Taylor Swift").
    x_order : list or None
        Custom ordering of x-axis levels.
    color_order : list or None
        Custom ordering of color levels.
    title : str or None
    xlabel : str or None
    ylabel : str or None
    label_map : dict or None
    palette : list or dict or None
    legend_title : str or None
    legend_labels : dict or None
    bar_width : float or None
    figsize : tuple or None
    dpi : int
    ax : matplotlib Axes or None
    savepath : str or None
    show : bool
    """
    if label_map is None:
        label_map = DEFAULT_LABEL_MAP
    if palette is None:
        palette = DEFAULT_PALETTE

    stats = get_obs_means(
        df, dv, x_col,
        color_col=color_col,
        filter_col=filter_col,
        filter_val=filter_val,
    )

    if figsize is None:
        figsize = (FULL_WIDTH, 3.5)

    own_fig = ax is None
    if own_fig:
        fig, ax = plt.subplots(
            figsize=figsize, dpi=dpi, facecolor=_BG,
        )
    else:
        fig = ax.get_figure()
    ax.set_facecolor(_BG)

    if color_col is not None:
        if color_order is not None:
            levels_color = color_order
        else:
            levels_color = sorted(stats[color_col].unique())

        if x_order is not None:
            levels_x = x_order
        else:
            levels_x = stats[x_col].unique().tolist()

        n_x = len(levels_x)
        n_c = len(levels_color)
        if bar_width is None:
            bar_width = 0.7 / n_c
        x_pos = np.arange(n_x)

        if isinstance(palette, dict):
            color_map = palette
        else:
            color_map = {
                lv: palette[i % len(palette)]
                for i, lv in enumerate(levels_color)
            }

        for j, lv in enumerate(levels_color):
            grp = stats[stats[color_col] == lv].set_index(x_col)
            grp = grp.reindex(levels_x)
            offset = (j - (n_c - 1) / 2) * bar_width
            c = color_map.get(lv, '#333333')
            display_label = (
                legend_labels.get(lv, str(lv))
                if legend_labels else str(lv)
            )
            ax.bar(
                x_pos + offset, grp['mean'].values, bar_width,
                yerr=grp['sem'].values, capsize=CAPSIZE,
                color=c, edgecolor="white", alpha=0.85,
                label=display_label,
                error_kw={'elinewidth': ERRORBAR_LINEWIDTH, 'capthick': ERRORBAR_LINEWIDTH},
            )

        tick_labels = [
            label_map.get(str(lv), str(lv)) for lv in levels_x
        ]
        ax.set_xticks(x_pos)
        ax.set_xticklabels(tick_labels, fontsize=TICK_LABELSIZE)

        leg_title = legend_title if legend_title is not None else label_map.get(color_col, color_col)
        ax.legend(
            title=leg_title, loc='upper left',
            bbox_to_anchor=(1.02, 1), borderaxespad=0,
            fontsize=LEGEND_FONTSIZE, title_fontsize=LEGEND_TITLE_FONTSIZE,
        )
    else:
        if x_order is not None:
            stats = stats.set_index(x_col).reindex(x_order).reset_index()

        levels_x = stats[x_col].tolist()
        n_x = len(levels_x)
        if bar_width is None:
            bar_width = 0.6
        x_pos = np.arange(n_x)

        c = palette[0] if isinstance(palette, list) else '#1f77b4'
        ax.bar(
            x_pos, stats['mean'].values, bar_width,
            yerr=stats['sem'].values, capsize=CAPSIZE,
            color=c, edgecolor="white", alpha=0.85,
            error_kw={'elinewidth': ERRORBAR_LINEWIDTH, 'capthick': ERRORBAR_LINEWIDTH},
        )

        tick_labels = [
            label_map.get(str(lv), str(lv)) for lv in levels_x
        ]
        ax.set_xticks(x_pos)
        ax.set_xticklabels(
            tick_labels, rotation=30, ha="right", fontsize=TICK_LABELSIZE,
        )

    if xlabel is None:
        xlabel = label_map.get(x_col, x_col)
    if ylabel is None:
        ylabel = f"Mean {label_map.get(dv, dv)}"
    if title is None:
        title = f"Observed Means of {label_map.get(dv, dv)} by {xlabel}"
        if filter_col and filter_val:
            fv = filter_val if isinstance(filter_val, str) else str(filter_val)
            title += f" ({fv})"

    ax.set_xlabel(xlabel, fontsize=AXIS_LABELSIZE)
    ax.set_ylabel(ylabel, fontsize=AXIS_LABELSIZE)
    ax.set_title(title, fontsize=TITLE_FONTSIZE, fontweight=TITLE_FONTWEIGHT)
    ax.tick_params(axis='y', labelsize=TICK_LABELSIZE)

    for spine in ax.spines.values():
        spine.set_linewidth(SPINE_LINEWIDTH)
        spine.set_color(_SPINE)

    ax.grid(axis="y", color="black", linestyle=":", linewidth=GRID_LINEWIDTH, alpha=0.3)

    if own_fig:
        plt.tight_layout()
        if savepath:
            os.makedirs(os.path.dirname(savepath) or ".", exist_ok=True)
            fig.savefig(
                savepath, dpi=dpi, facecolor=_BG,
                bbox_inches="tight", pad_inches=PAD_INCHES,
            )
            print(f"  Saved: {savepath}")
        if show:
            plt.show()

    display(stats)
    return ax, stats


# ═══════════════════════════════════════════════════════════════════════════
# DIFFERENCE IN MEANS BAR PLOT
# ═══════════════════════════════════════════════════════════════════════════

def diff_in_means_bar_plot(
    df, dv, x_col, diff_col, diff_val_a, diff_val_b,
    color_col=None,
    filter_col=None, filter_val=None,
    x_order=None, color_order=None,
    title=None, xlabel=None, ylabel=None,
    label_map=None, palette=None,
    legend_title=None, legend_labels=None,
    bar_width=None, figsize=None, dpi=DPI, ax=None,
    savepath=None, show=True, font_scale=1.0,
):
    """Bar plot of difference in means between two conditions.

    Computes: mean(dv | diff_col == diff_val_a) - mean(dv | diff_col == diff_val_b)
    for each level of x_col, optionally grouped by color_col.

    Parameters
    ----------
    df : DataFrame
    dv : str
        Dependent variable column.
    x_col : str
        Grouping variable for the x-axis.
    diff_col : str
        Column to split on for the subtraction.
    diff_val_a : scalar
        Value for the first condition (minuend).
    diff_val_b : scalar
        Value for the second condition (subtrahend).
    color_col : str or None
        Optional second grouping variable (grouped bars).
    filter_col : str or None
        Column to filter on before computing.
    filter_val : scalar or list
        Value(s) to keep in filter_col.
    x_order : list or None
        Custom ordering of x-axis levels.
    color_order : list or None
        Custom ordering of color levels.
    title : str or None
    xlabel : str or None
    ylabel : str or None
    label_map : dict or None
    palette : list or dict or None
    legend_title : str or None
    legend_labels : dict or None
    bar_width : float or None
    figsize : tuple or None
    dpi : int
    ax : matplotlib Axes or None
    savepath : str or None
    show : bool
    """
    if label_map is None:
        label_map = DEFAULT_LABEL_MAP
    if palette is None:
        palette = DEFAULT_PALETTE

    data = df.copy()
    if filter_col is not None and filter_val is not None:
        if isinstance(filter_val, list):
            data = data[data[filter_col].isin(filter_val)]
        else:
            data = data[data[filter_col] == filter_val]

    data_a = data[data[diff_col] == diff_val_a]
    data_b = data[data[diff_col] == diff_val_b]

    group_cols = [x_col]
    if color_col is not None:
        group_cols.append(color_col)

    means_a = data_a.groupby(group_cols)[dv].agg(
        mean_a='mean', n_a='count',
    ).reset_index()
    means_b = data_b.groupby(group_cols)[dv].agg(
        mean_b='mean', n_b='count',
    ).reset_index()

    stats = means_a.merge(means_b, on=group_cols, how='outer')
    stats['diff'] = stats['mean_a'] - stats['mean_b']

    sem_a = data_a.groupby(group_cols)[dv].sem().reset_index(name='sem_a')
    sem_b = data_b.groupby(group_cols)[dv].sem().reset_index(name='sem_b')
    stats = stats.merge(sem_a, on=group_cols, how='left')
    stats = stats.merge(sem_b, on=group_cols, how='left')
    stats['sem_diff'] = np.sqrt(
        stats['sem_a'].fillna(0)**2 + stats['sem_b'].fillna(0)**2
    )

    if figsize is None:
        figsize = (FULL_WIDTH, 3.5)

    own_fig = ax is None
    if own_fig:
        fig, ax = plt.subplots(
            figsize=figsize, dpi=dpi, facecolor=_BG,
        )
    else:
        fig = ax.get_figure()
    ax.set_facecolor(_BG)

    if color_col is not None:
        if color_order is not None:
            levels_color = color_order
        else:
            levels_color = sorted(stats[color_col].unique())

        if x_order is not None:
            levels_x = x_order
        else:
            levels_x = stats[x_col].unique().tolist()

        n_x = len(levels_x)
        n_c = len(levels_color)
        if bar_width is None:
            bar_width = 0.7 / n_c
        x_pos = np.arange(n_x)

        if isinstance(palette, dict):
            color_map = palette
        else:
            color_map = {
                lv: palette[i % len(palette)]
                for i, lv in enumerate(levels_color)
            }

        for j, lv in enumerate(levels_color):
            grp = stats[stats[color_col] == lv].set_index(x_col)
            grp = grp.reindex(levels_x)
            offset = (j - (n_c - 1) / 2) * bar_width
            c = color_map.get(lv, '#333333')
            display_label = (
                legend_labels.get(lv, str(lv))
                if legend_labels else str(lv)
            )
            ax.bar(
                x_pos + offset, grp['diff'].values, bar_width,
                yerr=grp['sem_diff'].values, capsize=CAPSIZE,
                color=c, edgecolor="white", alpha=0.85,
                label=display_label,
                error_kw={'elinewidth': ERRORBAR_LINEWIDTH, 'capthick': ERRORBAR_LINEWIDTH},
            )

        tick_labels = [
            label_map.get(str(lv), str(lv)) for lv in levels_x
        ]
        ax.set_xticks(x_pos)
        ax.set_xticklabels(tick_labels, fontsize=TICK_LABELSIZE * font_scale)

        leg_title = legend_title if legend_title is not None else label_map.get(color_col, color_col)
        ax.legend(
            title=leg_title, loc='upper left',
            bbox_to_anchor=(1.02, 1), borderaxespad=0,
            fontsize=LEGEND_FONTSIZE * font_scale, title_fontsize=LEGEND_TITLE_FONTSIZE * font_scale,
        )
    else:
        if x_order is not None:
            stats = stats.set_index(x_col).reindex(x_order).reset_index()

        levels_x = stats[x_col].tolist()
        n_x = len(levels_x)
        if bar_width is None:
            bar_width = 0.6
        x_pos = np.arange(n_x)

        c = palette[0] if isinstance(palette, list) else '#1f77b4'
        ax.bar(
            x_pos, stats['diff'].values, bar_width,
            yerr=stats['sem_diff'].values, capsize=CAPSIZE,
            color=c, edgecolor="white", alpha=0.85,
            error_kw={'elinewidth': ERRORBAR_LINEWIDTH, 'capthick': ERRORBAR_LINEWIDTH},
        )

        tick_labels = [
            label_map.get(str(lv), str(lv)) for lv in levels_x
        ]
        ax.set_xticks(x_pos)
        ax.set_xticklabels(
            tick_labels, rotation=30, ha="right", fontsize=TICK_LABELSIZE * font_scale,
        )

    ax.axhline(0, color=_FG, linewidth=REF_LINEWIDTH, linestyle="--")

    if xlabel is None:
        xlabel = label_map.get(x_col, x_col)
    if ylabel is None:
        ylabel = (
            f"Diff in Mean {label_map.get(dv, dv)} "
            f"({diff_val_a} - {diff_val_b})"
        )
    if title is None:
        title = (
            f"Difference in {label_map.get(dv, dv)}: "
            f"{label_map.get(diff_col, diff_col)} "
            f"= {diff_val_a} vs {diff_val_b}"
        )
        if filter_col and filter_val:
            fv = filter_val if isinstance(filter_val, str) else str(filter_val)
            title += f" ({fv})"

    ax.set_xlabel(xlabel, fontsize=AXIS_LABELSIZE * font_scale)
    ax.set_ylabel(ylabel, fontsize=AXIS_LABELSIZE * font_scale)
    ax.set_title(title, fontsize=TITLE_FONTSIZE * font_scale, fontweight=TITLE_FONTWEIGHT)
    ax.tick_params(axis='y', labelsize=TICK_LABELSIZE * font_scale)

    for spine in ax.spines.values():
        spine.set_linewidth(SPINE_LINEWIDTH)
        spine.set_color(_SPINE)

    ax.grid(axis="y", color="black", linestyle=":", linewidth=GRID_LINEWIDTH, alpha=0.3)

    if own_fig:
        plt.tight_layout()
        if savepath:
            os.makedirs(os.path.dirname(savepath) or ".", exist_ok=True)
            fig.savefig(
                savepath, dpi=dpi, facecolor=_BG,
                bbox_inches="tight", pad_inches=PAD_INCHES,
            )
            print(f"  Saved: {savepath}")
        if show:
            plt.show()

    display(stats)
    return ax, stats
