#!/usr/bin/env python3
"""Recompute the thesis CatBoost+SHAP models and export compact JSON for the
interactive web charts (importance bars, Agree/Trust beeswarm, trust lines).

Mirrors Main Analyses/run_gbt.py + Fig2.ipynb: same predictors, encodings,
CatBoost params, and full-data SHAP via TreeExplainer.
"""
import json
import sys
import numpy as np
import pandas as pd

if not hasattr(pd.DataFrame, "iteritems"):
    pd.DataFrame.iteritems = pd.DataFrame.items
import shap
from catboost import CatBoostRegressor

CSV = sys.argv[1]
OUT = sys.argv[2]

PREDICTORS = ["Artificiality", "Voice_Gender_bin", "Topic", "Respondent_Gender_bin",
              "Age_Group_num", "Political_Views_num", "Income_num", "Region"]
CAT = ["Topic", "Region"]
LABELS = {"Artificiality": "Artificiality", "Voice_Gender_bin": "Voice Gender",
          "Topic": "Topic", "Respondent_Gender_bin": "Respondent Gender",
          "Age_Group_num": "Age Group", "Political_Views_num": "Political Views",
          "Income_num": "Income", "Region": "Region"}
DVS = [("Agree", "Agree_std"), ("Competency", "Competency_std"),
       ("Trust", "Trust_std"), ("Comfort", "Comfort_std")]
PARAMS = dict(iterations=500, learning_rate=0.05, depth=6, l2_leaf_reg=3,
              verbose=0, random_seed=42)
BEESWARM_FOR = {"Agree", "Trust"}
N_SAMPLE = 1000  # points per feature in the beeswarm (downsampled for the web)

df = pd.read_csv(CSV)
df_model = df.dropna(subset=["Political_Views_num", "Income_num", "Respondent_Gender_bin"]).reset_index(drop=True)
print(f"model rows: {len(df_model)} (dropped {len(df)-len(df_model)})", flush=True)

X = df_model[PREDICTORS].copy()
for c in CAT:
    X[c] = X[c].astype("object").where(X[c].notna(), "MISSING").astype(str)


def fval_str(feat, v):
    if feat == "Voice_Gender_bin":
        return "Male" if v == 1 else "Female"
    if feat == "Respondent_Gender_bin":
        return "Male" if v == 1 else "Female"
    if feat in CAT:
        return str(v)
    return str(int(v)) if float(v).is_integer() else f"{v:.2f}"


out = {"features": PREDICTORS, "labels": LABELS,
       "importance": {}, "beeswarm": {}, "trustLines": {}}

rng = np.random.default_rng(42)
samp = rng.choice(len(X), size=min(N_SAMPLE, len(X)), replace=False)

for name, dv in DVS:
    y = df_model[dv].values
    model = CatBoostRegressor(**PARAMS)
    model.fit(X, y, cat_features=CAT, verbose=0)
    expl = shap.TreeExplainer(model)
    sv = expl(X)
    vals, data, feats = sv.values, sv.data, list(sv.feature_names)
    mean_abs = np.abs(vals).mean(axis=0)
    out["importance"][name] = {feats[i]: round(float(mean_abs[i]), 5) for i in range(len(feats))}
    print(f"{name}: " + ", ".join(f"{LABELS[feats[i]]}={mean_abs[i]:.3f}" for i in np.argsort(mean_abs)[::-1][:3]), flush=True)

    if name in BEESWARM_FOR:
        order = [feats[i] for i in np.argsort(mean_abs)[::-1]]
        pts = {}
        for fi, feat in enumerate(feats):
            col = data[:, fi]
            num = pd.to_numeric(pd.Series(col), errors="coerce").values
            is_num = not np.isnan(num).all()
            if is_num:
                lo, hi = np.nanmin(num), np.nanmax(num)
                rng_ = (hi - lo) or 1.0
            arr = []
            for j in samp:
                s = round(float(vals[j, fi]), 4)
                if is_num and not np.isnan(num[j]):
                    fn = round(float((num[j] - lo) / rng_), 3)
                    arr.append([s, fn, fval_str(feat, col[j])])
                else:
                    arr.append([s, -1, fval_str(feat, col[j])])
            pts[feat] = arr
        out["beeswarm"][name] = {"order": order, "points": pts}

# observed mean Trust by artificiality level x voice gender (raw 1-7, pooled across topics)
levels = [1, 2, 3, 4, 5]
tl = {"levels": levels, "male": {"mean": [], "sem": []}, "female": {"mean": [], "sem": []}}
for g, key in [("Male", "male"), ("Female", "female")]:
    for lv in levels:
        s = df[(df.Voice_Gender == g) & (df.Artificiality == lv)]["Trust"].dropna()
        tl[key]["mean"].append(round(float(s.mean()), 3))
        tl[key]["sem"].append(round(float(s.std() / np.sqrt(len(s))), 3))
out["trustLines"] = tl

with open(OUT, "w") as f:
    json.dump(out, f, separators=(",", ":"))
import os
print(f"wrote {OUT} ({os.path.getsize(OUT)//1024} KB)", flush=True)
print("trust male:", tl["male"]["mean"], "| female:", tl["female"]["mean"], flush=True)
