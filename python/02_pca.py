# -*- coding: utf-8 -*-
"""02_pca.py — PCA on bucketed, area-normalized wine 1H-NMR."""
import os
import numpy as np
import matplotlib.pyplot as plt
from sklearn.decomposition import PCA
import nmr_utils as U

U.apply_style()
meta, Xb, ctr = U.load()
Xp = U.preprocess(Xb.values)
Xc = Xp - Xp.mean(0)
pca = PCA(n_components=8).fit(Xc); T = pca.transform(Xc)
evr = pca.explained_variance_ratio_ * 100; cum = np.cumsum(evr)
tgt = meta[U.TARGET].values

# scree
fig, ax = plt.subplots(figsize=(8.4, 4.6))
xs = np.arange(1, 9)
ax.bar(xs, evr, color=U.TEAL, alpha=.9)
ax.set_xlabel("Principal component"); ax.set_ylabel("Variance explained (%)")
ax.set_title("Scree plot — how many components?")
ax2 = ax.twinx(); ax2.plot(xs, cum, "-o", color=U.CORAL, lw=2.4); ax2.set_ylim(0, 105)
ax2.set_ylabel("Cumulative (%)", color=U.CORAL); ax2.grid(False)
for x, c in zip(xs[:3], cum[:3]):
    ax2.annotate(f"{c:.0f}%", (x, c), textcoords="offset points", xytext=(0, 9),
                 color=U.CORAL, fontweight="bold", ha="center")
fig.tight_layout(); fig.savefig(os.path.join(U.FIGDIR, "nm03_pca_scree.png")); plt.close(fig)

# scores coloured by ethanol
fig, ax = plt.subplots(figsize=(8.6, 6.0))
sc = ax.scatter(T[:, 0], T[:, 1], c=tgt, cmap="viridis", s=90, edgecolor="white", linewidth=.6)
cb = fig.colorbar(sc, ax=ax); cb.set_label(U.TARGET_LABEL)
ax.set_xlabel(f"PC1 ({evr[0]:.1f}%)"); ax.set_ylabel(f"PC2 ({evr[1]:.1f}%)")
ax.set_title("PCA scores — wines spread by composition (colour = malic acid)")
ax.axhline(0, color="#ccc", lw=.8); ax.axvline(0, color="#ccc", lw=.8)
fig.tight_layout(); fig.savefig(os.path.join(U.FIGDIR, "nm04_pca_scores.png")); plt.close(fig)

# loadings vs ppm
P = pca.components_
fig, ax = plt.subplots(figsize=(9.2, 4.8))
ax.plot(ctr, P[0], color=U.TEAL, lw=1.6, label=f"PC1 ({evr[0]:.0f}%)")
ax.plot(ctr, P[1], color=U.CORAL, lw=1.3, alpha=.8, label=f"PC2 ({evr[1]:.0f}%)")
ax.axhline(0, color="#bbb", lw=.8); ax.invert_xaxis()
ax.set_xlabel("Chemical shift (ppm)"); ax.set_ylabel("Loading")
ax.set_title("Loadings — which NMR regions drive the axes")
ax.legend(frameon=False)
fig.tight_layout(); fig.savefig(os.path.join(U.FIGDIR, "nm05_pca_loadings.png")); plt.close(fig)

with open(os.path.join(U.DATA, "metrics_pca.txt"), "w", encoding="utf-8") as f:
    f.write("# PCA (bucket+area-norm+center)\n")
    for i in range(4): f.write(f"PC{i+1}_var={evr[i]:.2f}%  cum={cum[i]:.2f}%\n")
print("[02_pca] PC1=%.1f%% PC2=%.1f%% cum3=%.1f%%" % (evr[0], evr[1], cum[2]))
