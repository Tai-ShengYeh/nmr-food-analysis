# -*- coding: utf-8 -*-
"""01_explore.py — wine 1H-NMR: raw spectra + bucketed/normalized."""
import os
import numpy as np
import matplotlib.pyplot as plt
import nmr_utils as U

U.apply_style()
Xr, Y, ppm, names = U._read_mat()
sel = [0, 8, 16, 24, 32]   # a few wines across the set

# nm01 raw spectra
fig, ax = plt.subplots(figsize=(9.2, 4.6))
for k, i in enumerate(sel):
    ax.plot(ppm, Xr[i] + k * 0.0, lw=0.7, color=plt.cm.viridis(k / len(sel)), alpha=0.8)
ax.invert_xaxis()
ax.set_xlabel("Chemical shift (ppm)"); ax.set_ylabel("Intensity")
ax.set_title("Wine $^1$H-NMR — each wine = an 8712-point spectrum")
ax.annotate("ethanol CH$_3$\n~1.17 ppm", (1.17, ax.get_ylim()[1]*0.7), fontsize=10,
            color=U.CORAL, ha="center", fontweight="bold")
ax.annotate("ethanol CH$_2$\n~3.65 ppm", (3.65, ax.get_ylim()[1]*0.45), fontsize=10,
            color=U.CORAL, ha="center", fontweight="bold")
fig.tight_layout(); fig.savefig(os.path.join(U.FIGDIR, "nm01_raw_spectra.png")); plt.close(fig)

# nm02 bucketed + area-normalized
meta, Xb, ctr = U.load(verbose=True)
Xp = U.preprocess(Xb.values)
fig, ax = plt.subplots(figsize=(9.2, 4.6))
for k, i in enumerate(sel):
    ax.plot(ctr, Xp[i], lw=1.1, color=plt.cm.viridis(k / len(sel)), alpha=0.85)
ax.invert_xaxis()
ax.set_xlabel("Chemical shift (ppm, 0.04-ppm buckets)"); ax.set_ylabel("Area-normalized intensity")
ax.set_title("After bucketing + area normalization (%d buckets)" % Xb.shape[1])
fig.tight_layout(); fig.savefig(os.path.join(U.FIGDIR, "nm02_buckets.png")); plt.close(fig)

with open(os.path.join(U.DATA, "metrics_explore.txt"), "w", encoding="utf-8") as f:
    f.write(f"n_wines={Xr.shape[0]}\nn_ppm_raw={Xr.shape[1]}\nn_buckets={Xb.shape[1]}\n")
    f.write(f"ppm_min={ppm.min():.2f}\nppm_max={ppm.max():.2f}\n")
    f.write(f"ethanol_range={meta['ethanol'].min():.2f}..{meta['ethanol'].max():.2f}\n")
print("[01_explore] nm01, nm02 written")
