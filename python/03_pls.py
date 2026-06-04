# -*- coding: utf-8 -*-
"""03_pls.py — PLS regression: predict wine ethanol (% v/v) from 1H-NMR."""
import os
import numpy as np
import matplotlib.pyplot as plt
from sklearn.cross_decomposition import PLSRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, FunctionTransformer
from sklearn.model_selection import KFold, cross_val_predict
from sklearn.metrics import r2_score, mean_squared_error
import nmr_utils as U

U.apply_style()
meta, Xb, ctr = U.load()
Xraw = Xb.values
y = meta[U.TARGET].values.astype(float)


def pipe(k):
    return Pipeline([("norm", FunctionTransformer(U.preprocess)),
                     ("center", StandardScaler(with_std=False)),
                     ("pls", PLSRegression(n_components=k))])


cv = KFold(10, shuffle=True, random_state=42)
ks = range(1, 13)
rmsecv = []
for k in ks:
    yh = cross_val_predict(pipe(k), Xraw, y, cv=cv).ravel()
    rmsecv.append(np.sqrt(mean_squared_error(y, yh)))
rmsecv = np.array(rmsecv)
best_k = int(list(ks)[rmsecv.argmin()]); best_rmse = float(rmsecv.min())

# RMSECV vs LV
fig, ax = plt.subplots(figsize=(8.4, 4.6))
ax.plot(list(ks), rmsecv, "-o", color=U.TEAL, lw=2.4)
ax.scatter([best_k], [best_rmse], s=160, color=U.CORAL, zorder=5,
           label=f"min at {best_k} LV (RMSECV={best_rmse:.2f})")
ax.set_xlabel("Number of latent variables (LV)"); ax.set_ylabel("RMSECV (g/L malic acid)")
ax.set_title("Choosing latent variables — stop at the elbow"); ax.legend(frameon=False)
fig.tight_layout(); fig.savefig(os.path.join(U.FIGDIR, "nm06_pls_rmsecv.png")); plt.close(fig)

# predicted vs measured (cross-validated)
yhat = cross_val_predict(pipe(best_k), Xraw, y, cv=cv).ravel()
r2 = r2_score(y, yhat); rmse = np.sqrt(mean_squared_error(y, yhat))
fig, ax = plt.subplots(figsize=(7.4, 6.4))
lo, hi = y.min() - 0.3, y.max() + 0.3
ax.plot([lo, hi], [lo, hi], "--", color=U.INK, lw=1.2, alpha=.6)
ax.scatter(y, yhat, s=80, color=U.TEAL, edgecolor="white", linewidth=.6)
ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
ax.set_xlabel("Measured malic acid (g/L)"); ax.set_ylabel("CV-predicted malic acid (g/L)")
ax.set_title("PLS prediction vs reference")
ax.text(.05, .92, f"$R^2_{{cv}}$ = {r2:.2f}\nRMSECV = {rmse:.2f} g/L\n{best_k} LV",
        transform=ax.transAxes, fontsize=14, fontweight="bold", color=U.CORAL, va="top")
fig.tight_layout(); fig.savefig(os.path.join(U.FIGDIR, "nm07_pls_pred.png")); plt.close(fig)

# coefficient vs ppm
pls = pipe(best_k).fit(Xraw, y); coef = pls.named_steps["pls"].coef_.ravel()
fig, ax = plt.subplots(figsize=(9.2, 4.8))
ax.plot(ctr, coef, color=U.CORAL, lw=1.6); ax.axhline(0, color="#bbb", lw=.8); ax.invert_xaxis()
top = np.argsort(-np.abs(coef))[:4]
for j in top:
    ax.annotate(f"{ctr[j]:.2f}", (ctr[j], coef[j]), color=U.INK, fontsize=10,
                xytext=(0, 6 if coef[j] >= 0 else -14), textcoords="offset points",
                ha="center", fontweight="bold")
ax.set_xlabel("Chemical shift (ppm)"); ax.set_ylabel("PLS coefficient")
ax.set_title("Which NMR regions predict ethanol? (CH$_3$~1.17, CH$_2$~3.65)")
fig.tight_layout(); fig.savefig(os.path.join(U.FIGDIR, "nm08_pls_coef.png")); plt.close(fig)

with open(os.path.join(U.DATA, "metrics_pls.txt"), "w", encoding="utf-8") as f:
    f.write(f"target={U.TARGET}\nn={len(y)}\nbest_LV={best_k}\nRMSECV={rmse:.3f}\nR2cv={r2:.3f}\n")
    f.write(f"rmsecv_1LV={rmsecv[0]:.3f}\nethanol_range={y.min():.2f}..{y.max():.2f}\n")
    f.write("top_ppm=" + ", ".join(f"{ctr[j]:.2f}" for j in top) + "\n")
print(f"[03_pls] predict {U.TARGET} | best {best_k} LV -> R2cv={r2:.2f}, RMSECV={rmse:.2f}")
