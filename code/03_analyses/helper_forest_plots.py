import math

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from IPython.display import display

from helper_style_configs import (
    apply_style, DPI, TICK_LABELSIZE, LEGEND_FONTSIZE, TITLE_FONTWEIGHT, BG_COLOR,
)

apply_style()


def forest_plot(coef_df, title="Ordinal Logistic Regression Results",
                bold=False, ax=None, show=True, *, x_label="Coefficient"):
    """Plot coefficients from a pre-parsed coefficient DataFrame."""
    R = coef_df.copy()
    R = R[~R.vari.str.contains('/', na=False)].reset_index(drop=True)
    R = R.sort_values('coef').reset_index(drop=True)

    colors = R.p_val.apply(
        lambda p: 'green' if p < 0.05
        else ('red' if p < 0.10 else 'gray'))

    if ax is None:
        fig, ax = plt.subplots(figsize=(10, max(4, len(R) * 0.4)), dpi=DPI,
                               facecolor=BG_COLOR)
    for i, row in R.iterrows():
        c = colors[i]
        ax.hlines(i, row.low_b, row.up_b, color=c, linewidth=2)
        ax.scatter(row.coef, i, color=c, s=60, zorder=3)

    ax.axvline(0, linestyle='--', color='black', linewidth=0.8)
    ax.set_yticks(R.index)
    ax.set_yticklabels(R.vari, fontsize=TICK_LABELSIZE)
    fw = 'bold' if bold else TITLE_FONTWEIGHT
    ax.set_xlabel(x_label, fontsize=TICK_LABELSIZE, fontweight=fw)
    ax.set_title(title, fontsize=20, fontweight=fw)

    legend = [
        Line2D([0], [0], marker='o', color='w',
               markerfacecolor='green', markersize=8,
               label='p < 0.05'),
        Line2D([0], [0], marker='o', color='w',
               markerfacecolor='red', markersize=8,
               label='0.05 < p < 0.10'),
        Line2D([0], [0], marker='o', color='w',
               markerfacecolor='gray', markersize=8,
               label='p > 0.10'),
    ]
    ax.legend(handles=legend, loc='lower right', fontsize=LEGEND_FONTSIZE)

    if show:
        plt.tight_layout()
        plt.show()
        plt.close(fig)

    plot_df = R[["vari", "coef", "std_err", "p_val", "low_b", "up_b"]].copy()
    plot_df = plot_df.rename(columns={"coef": "estimate"})
    display(plot_df)
    return ax, plot_df


def forest_plot_multi(coef_dict, title="Regression Results",
                      bold=False, ax=None, show=True, *,
                      x_label="Coefficient", keep_vars=None, label_map=None,
                      force_show=None):
    """Plot estimates for common variables across several results.

    keep_vars : list of variable names to display (default: all significant).
    label_map : dict mapping variable names to display labels.
    force_show : set of (variable, label) tuples to show even when p >= 0.05.
    """
    default_label_map = {
        "Voice_Gender_bin": "Voice Gender",
        "Artificiality": "Artificiality",
        "Artificiality_bin_scaled": "Artificiality",
        "Respondent_Gender_bin": "Respondent Gender",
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
    if label_map is not None:
        default_label_map.update(label_map)
    label_map = default_label_map

    palette = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b']
    labels = list(coef_dict.keys())
    if not labels:
        raise ValueError("coef_dict must contain at least one result.")
    n_dvs = len(labels)

    parsed = {}
    all_vars = None
    for label, df in coef_dict.items():
        R = df.copy()
        R = R[~R.vari.str.contains('/', na=False)].reset_index(drop=True)
        R['vari'] = R['vari'].str.strip()
        parsed[label] = R
        vset = set(R.vari)
        all_vars = vset if all_vars is None else all_vars & vset

    if not all_vars:
        raise ValueError("No common variables were found across the results.")

    if keep_vars is not None:
        var_order = [v for v in keep_vars if v in all_vars]
    else:
        var_order = list(all_vars)
    mean_coefs = {
        v: np.mean([parsed[l].set_index('vari').loc[v, 'coef'] for l in labels])
        for v in var_order
    }
    var_order = sorted(var_order, key=lambda v: mean_coefs[v])

    n_vars = len(var_order)
    if n_vars == 0:
        raise ValueError("No variables to plot.")

    total_rows = n_vars * n_dvs
    if ax is None:
        fig, ax = plt.subplots(figsize=(14, max(4, total_rows * 0.25)), dpi=DPI,
                               facecolor=BG_COLOR)

    for i, var in enumerate(var_order):
        for j, label in enumerate(labels):
            row_data = parsed[label].set_index('vari').loc[var]
            y = i * n_dvs + (n_dvs - 1 - j)
            color = palette[j % len(palette)]
            alpha = 0.25 if row_data.p_val >= 0.05 else 0.8

            ax.hlines(y, row_data.low_b, row_data.up_b, color=color, linewidth=2, alpha=alpha)
            ax.scatter(row_data.coef, y, color=color, s=60, zorder=3, alpha=alpha)

    for i in range(1, n_vars):
        sep_y = i * n_dvs - 0.5
        ax.axhline(sep_y, color='#6A89A7', linewidth=1.5, zorder=0, alpha=0.5)

    all_low, all_up = [], []
    for var in var_order:
        for label in labels:
            row = parsed[label].set_index('vari').loc[var]
            all_low.append(row.low_b)
            all_up.append(row.up_b)
    ax.set_xlim(math.floor(min(all_low)), math.ceil(max(all_up)))

    ax.axvline(0, linestyle='--', color='black', linewidth=1.5)
    ax.grid(axis='x', color='black', linestyle=':', linewidth=0.5, alpha=0.3)
    for spine in ax.spines.values():
        spine.set_linewidth(1)
        spine.set_color('black')

    clean_labels = [label_map.get(v, v) for v in var_order]
    ax.set_yticks([i * n_dvs + (n_dvs - 1) / 2 for i in range(n_vars)])
    ax.set_yticklabels(clean_labels, fontsize=TICK_LABELSIZE)
    fw = 'bold' if bold else TITLE_FONTWEIGHT
    ax.set_xlabel(x_label, fontsize=20, fontweight=fw)
    ax.tick_params(axis='x', labelsize=TICK_LABELSIZE)
    ax.set_title(title, fontsize=20, fontweight=fw)
    ax.set_ylim(-0.5, total_rows - 0.5)

    legend_handles = [
        Line2D([0], [0], marker='o', color=palette[j % len(palette)],
               markerfacecolor=palette[j % len(palette)], markersize=8,
               label=lbl, linewidth=2)
        for j, lbl in enumerate(labels)
    ]
    ax.legend(handles=legend_handles, loc='lower right', fontsize=LEGEND_FONTSIZE)

    if show:
        plt.tight_layout()
        plt.show()
        plt.close(fig)

    plot_rows = []
    for var in var_order:
        for label in labels:
            row = parsed[label].set_index('vari').loc[var]
            plot_rows.append({
                'variable': label_map.get(var, var),
                'model': label,
                'estimate': row.coef,
                'std_err': row.std_err,
                'p_val': row.p_val,
                'low_b': row.low_b,
                'up_b': row.up_b,
            })
    plot_df = pd.DataFrame(plot_rows)
    display(plot_df)
    return ax, plot_df


def forest_plot_treatment_by_topic(coef_dict, keep_vars, label_map, title="",
                                   absolute=False, clean_topic_labels=False,
                                   legend_title=None, legend_bbox=None,
                                   bold=False, ax=None, show=True, *,
                                   x_label=None, force_show=None):
    """Plot selected treatment estimates by topic/DV.

    force_show : set of (variable, label) tuples to display even when p >= 0.05.
    """
    palette = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b']
    labels = list(coef_dict.keys())
    if not labels:
        raise ValueError("coef_dict must contain at least one result.")
    n_dvs = len(labels)

    parsed = {}
    for label, df in coef_dict.items():
        R = df.copy()
        R = R[~R.vari.str.contains('/', na=False)].reset_index(drop=True)
        R['vari'] = R['vari'].str.strip()
        parsed[label] = R

    if absolute:
        mean_abs_coef = {
            var: np.mean([abs(parsed[l].set_index('vari').loc[var, 'coef']) for l in labels])
            for var in keep_vars
        }
        var_order = sorted(keep_vars, key=lambda v: mean_abs_coef[v])
    else:
        var_order = [v for v in parsed[labels[0]].sort_values('coef').vari if v in keep_vars]

    n_vars = len(var_order)
    total_rows = n_vars * n_dvs

    if ax is None:
        fig, ax = plt.subplots(figsize=(14, max(4, total_rows * 0.25)), dpi=DPI,
                               facecolor=BG_COLOR)

    for i, var in enumerate(var_order):
        for j, label in enumerate(labels):
            row_data = parsed[label].set_index('vari').loc[var]
            y = i * n_dvs + (n_dvs - 1 - j)
            color = palette[j % len(palette)]
            alpha = 0.25 if row_data.p_val >= 0.05 else 0.8

            if absolute:
                coef = abs(row_data.coef)
                if row_data.low_b * row_data.up_b < 0:
                    lo = 0
                else:
                    lo = min(abs(row_data.low_b), abs(row_data.up_b))
                hi = max(abs(row_data.low_b), abs(row_data.up_b))
            else:
                coef = row_data.coef
                lo = row_data.low_b
                hi = row_data.up_b

            ax.hlines(y, lo, hi, color=color, linewidth=2, alpha=alpha)
            ax.scatter(coef, y, color=color, s=60, zorder=3, alpha=alpha)

    for i in range(1, n_vars):
        ax.axhline(i * n_dvs - 0.5, color='#6A89A7', linewidth=1.5, zorder=0, alpha=0.5)

    ax.axvline(0, linestyle='--', color='black', linewidth=1.5)
    ax.grid(axis='x', color='black', linestyle=':', linewidth=0.5, alpha=0.3)
    for spine in ax.spines.values():
        spine.set_linewidth(1)
        spine.set_color('black')

    clean = [label_map.get(v, v) for v in var_order]
    ax.set_yticks([i * n_dvs + (n_dvs - 1) / 2 for i in range(n_vars)])
    ax.set_yticklabels(clean, fontsize=TICK_LABELSIZE)
    fw = 'bold' if bold else TITLE_FONTWEIGHT
    if x_label is None:
        x_label = "Absolute Coefficient" if absolute else "Coefficient"
    ax.set_xlabel(x_label, fontsize=20, fontweight=fw)
    ax.tick_params(axis='x', labelsize=TICK_LABELSIZE)
    ax.set_title(title, fontsize=20, fontweight=fw)
    ax.set_ylim(-0.5, total_rows - 0.5)

    legend_labels = [lbl.replace('Topic_', '') if clean_topic_labels else lbl for lbl in labels]
    legend_handles = [
        Line2D([0], [0], marker='o', color=palette[j % len(palette)],
               markerfacecolor=palette[j % len(palette)], markersize=8,
               label=legend_labels[j], linewidth=2)
        for j in range(len(labels))
    ]
    legend_kw = {'handles': legend_handles, 'fontsize': LEGEND_FONTSIZE, 'frameon': True}
    if legend_title:
        legend_kw['title'] = legend_title
        legend_kw['title_fontsize'] = TICK_LABELSIZE
    if legend_bbox:
        legend_kw.update(loc='upper left', bbox_to_anchor=legend_bbox, borderaxespad=0)
    else:
        legend_kw['loc'] = 'lower right'
    ax.legend(**legend_kw)

    if show:
        plt.tight_layout()
        plt.show()
        plt.close(fig)

    plot_rows = []
    for var in var_order:
        for label in labels:
            row_data = parsed[label].set_index('vari').loc[var]
            if absolute:
                est = abs(row_data.coef)
                lo = min(abs(row_data.low_b), abs(row_data.up_b))
                hi = max(abs(row_data.low_b), abs(row_data.up_b))
            else:
                est = row_data.coef
                lo = row_data.low_b
                hi = row_data.up_b
            plot_rows.append({
                'variable': label_map.get(var, var),
                'model': label,
                'estimate': est,
                'std_err': row_data.std_err,
                'p_val': row_data.p_val,
                'low_b': lo,
                'up_b': hi,
            })
    plot_df = pd.DataFrame(plot_rows)
    display(plot_df)
    return ax, plot_df


def forest_plot_avg_treatment(coef_dict, keep_vars, label_map, title="",
                              bold=False, ax=None, show=True, *,
                              x_label="Absolute Coefficient"):
    """Plot average absolute treatment estimates across several results."""
    labels = list(coef_dict.keys())
    if not labels:
        raise ValueError("coef_dict must contain at least one result.")

    parsed = {}
    for label, df in coef_dict.items():
        R = df.copy()
        R = R[~R.vari.str.contains('/', na=False)].reset_index(drop=True)
        R['vari'] = R['vari'].str.strip()
        parsed[label] = R

    avg_rows = []
    for var in keep_vars:
        abs_coefs = []
        se_list = []
        for label in labels:
            row = parsed[label].set_index('vari').loc[var]
            abs_coefs.append(abs(row.coef))
            se_list.append(row.std_err)
        mean_abs = np.mean(abs_coefs)
        pooled_se = np.sqrt(np.mean([se**2 for se in se_list])) / np.sqrt(len(se_list))
        avg_rows.append({'vari': var, 'mean_abs_coef': mean_abs, 'se': pooled_se})

    avg_df = pd.DataFrame(avg_rows).sort_values('mean_abs_coef').reset_index(drop=True)

    if ax is None:
        fig, ax = plt.subplots(figsize=(14, 4), dpi=DPI, facecolor=BG_COLOR)

    for i, row in avg_df.iterrows():
        lo = row['mean_abs_coef'] - 1.96 * row['se']
        hi = row['mean_abs_coef'] + 1.96 * row['se']
        ax.hlines(i, lo, hi, color='#1f77b4', linewidth=2, alpha=0.8)
        ax.scatter(row['mean_abs_coef'], i, color='#1f77b4', s=60, zorder=3)

    ax.axvline(0, linestyle='--', color='black', linewidth=1.5)
    ax.grid(axis='x', color='black', linestyle=':', linewidth=0.5, alpha=0.3)
    for spine in ax.spines.values():
        spine.set_linewidth(1)
        spine.set_color('black')

    clean = [label_map.get(v, v) for v in avg_df['vari']]
    ax.set_yticks(range(len(avg_df)))
    ax.set_yticklabels(clean, fontsize=TICK_LABELSIZE)
    fw = 'bold' if bold else TITLE_FONTWEIGHT
    ax.set_xlabel(x_label, fontsize=20, fontweight=fw)
    ax.tick_params(axis='x', labelsize=TICK_LABELSIZE)
    ax.set_title(title, fontsize=20, fontweight=fw)
    ax.set_ylim(-0.5, len(avg_df) - 0.5)

    if show:
        plt.tight_layout()
        plt.show()
        plt.close(fig)

    plot_df = avg_df.copy()
    plot_df = plot_df.rename(columns={"mean_abs_coef": "estimate"})
    plot_df['low_b'] = plot_df['estimate'] - 1.96 * plot_df['se']
    plot_df['up_b'] = plot_df['estimate'] + 1.96 * plot_df['se']
    plot_df['variable'] = plot_df['vari'].map(label_map).fillna(plot_df['vari'])
    display(plot_df)
    return ax, plot_df
