# -*- coding: utf-8 -*-
"""nmr_utils.py — loaders / bucketing / style for the wine 1H-NMR course.

Dataset: 40 table wines, 1H-NMR (6.0-0.5 ppm, 8712 points) + 17 chemical
reference values (ethanol, glycerol, acids, pH...). KU Quality & Technology
(models.life.ku.dk / ucphchemometrics.com), NMR_40wines.mat. Public.
PLS regression target = ethanol (% v/v).
"""
import os, io, sys
import numpy as np
import pandas as pd
from scipy.io import loadmat

if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf8"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
FIGDIR = os.path.join(HERE, "figures"); os.makedirs(FIGDIR, exist_ok=True)
MAT = os.path.join(DATA, "NMR_40wines.mat")

INK="#1A1A1A"; TEAL="#0E7C7B"; CORAL="#E36414"; GOLD="#C8941F"
# data-driven choice: malic acid predicts cleanest (R2cv~0.93, ~7 LV) vs ethanol (0.79, narrow range)
TARGET = "malicAcid"
TARGET_LABEL = "malic acid (g/L)"
CLEAN_CSV = os.path.join(DATA, "wine_nmr_buckets.csv")
ORANGE_TAB = os.path.join(DATA, "wine_nmr_orange.tab")
PPM_NPY = os.path.join(DATA, "ppm_buckets.npy")


def _read_mat():
    m = loadmat(MAT)
    X = np.asarray(m["X"], float)
    Y = np.asarray(m["Y"], float)
    ppm = m["ppm"].ravel().astype(float)
    names = [str(x[0]) if hasattr(x, "__len__") and len(x) else str(x) for x in m["Label"].ravel()]
    return X, Y, ppm, names


def bucket(X, ppm, width=0.04):
    """Sum NMR intensities into width-ppm bins (standard NMR bucketing; eases misalignment)."""
    lo, hi = ppm.min(), ppm.max()
    edges = np.arange(lo, hi + width, width)
    idx = np.digitize(ppm, edges)
    cols, centers = [], []
    for b in range(1, len(edges)):
        sel = idx == b
        if sel.sum() == 0:
            continue
        cols.append(X[:, sel].sum(1)); centers.append(ppm[sel].mean())
    return np.array(cols).T, np.array(centers)


def load(verbose=False):
    """Return (meta_df, Xb_df, ppm_centers). meta has sample_id + 17 reference values."""
    if not os.path.exists(CLEAN_CSV):
        X, Y, ppm, names = _read_mat()
        Xb, ctr = bucket(X, ppm, 0.04)
        cols = [f"p{c:.2f}" for c in ctr]
        df = pd.DataFrame(Xb, columns=cols)
        meta = pd.DataFrame({"sample_id": [f"W{i+1:02d}" for i in range(X.shape[0])]})
        for j, nm in enumerate(names):
            meta[nm] = Y[:, j]
        out = pd.concat([meta, df], axis=1)
        out.to_csv(CLEAN_CSV, index=False, encoding="utf-8")
        np.save(PPM_NPY, ctr)
        _write_orange_tab(meta, df, cols)
        if verbose:
            print(f"[load] {CLEAN_CSV} shape={out.shape}; buckets={Xb.shape[1]}; target={TARGET}")
    df = pd.read_csv(CLEAN_CSV)
    ctr = np.load(PPM_NPY)
    meta_cols = ["sample_id"] + _ref_names()
    feat = [c for c in df.columns if c.startswith("p") and c not in meta_cols]
    feat = [c for c in df.columns if c not in meta_cols]
    return df[meta_cols].copy(), df[feat].copy(), ctr


def _ref_names():
    _, _, _, names = _read_mat()
    return names


def preprocess(Xb):
    """Normalize each spectrum to unit total area (remove dilution), x100."""
    Xv = np.asarray(Xb, float)
    tot = Xv.sum(1, keepdims=True); tot[tot == 0] = 1.0
    return Xv / tot * 100.0


def _write_orange_tab(meta, feat_df, feat_cols):
    refs = [c for c in meta.columns if c != "sample_id"]
    names = ["sample_id"] + refs + list(feat_cols)
    types = ["string"] + ["continuous"] * len(refs) + ["continuous"] * len(feat_cols)
    flags = ["meta"] + ["meta" if r != TARGET else "class" for r in refs] + [""] * len(feat_cols)
    lines = ["\t".join(names), "\t".join(types), "\t".join(flags)]
    for i in range(len(meta)):
        row = [str(meta["sample_id"].iloc[i])] + \
              [f"{meta[r].iloc[i]:.6g}" for r in refs] + \
              [f"{feat_df[c].iloc[i]:.6g}" for c in feat_cols]
        lines.append("\t".join(row))
    with open(ORANGE_TAB, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def apply_style():
    import matplotlib as mpl
    mpl.rcParams.update({
        "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
        "axes.edgecolor": "#C2CBC9", "axes.labelcolor": INK, "text.color": INK,
        "xtick.color": INK, "ytick.color": INK, "axes.grid": True, "grid.color": "#E9E9E9",
        "grid.linewidth": 0.8, "font.size": 13, "axes.titlesize": 16,
        "axes.titleweight": "bold", "figure.dpi": 130,
    })


if __name__ == "__main__":
    load(verbose=True)
