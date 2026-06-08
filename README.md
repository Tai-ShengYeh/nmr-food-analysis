# 核磁共振 NMR × 食品分析教學包（NMR × Food Analysis Teaching Kit）

用一份**公開的「40 支葡萄酒 ¹H-NMR」資料**，教兩個化學計量學核心方法：
**PCA**（非監督探索酒款結構）與 **PLS 回歸**（從整段光譜定量**蘋果酸 malic acid**）。
三層遞進：先看影片建直覺 → 看 Python 學「怎麼算」 → 用 Orange 親手拉一遍。

**▶ 線上課程頁：** <https://tai-shengyeh.github.io/nmr-food-analysis/teaching.html>

## 📚 教學系列 — 光譜 × 食品分析（化學計量學）

姊妹課程，同一套教學流程（互動網頁 + Python + Orange + 旁白影片）。
**🏠 課程總入口：** <https://tai-shengyeh.github.io/>

| 課程 | 方法 | 資料 / 應用 | 線上課程頁 |
|------|------|-----------|-----------|
| NIR 近紅外光譜 | PCA + PLS（定量）| Tecator 肉品 | [課程頁 ↗](https://tai-shengyeh.github.io/chemometrics-teaching/) |
| MS 質譜 | PCA + PLS-DA（鑑別）| 白酒 GC-MS | [課程頁 ↗](https://tai-shengyeh.github.io/ms-food-analysis/) |
| 拉曼光譜 Raman | 互動投影片 + 小遊戲 | 食品分析應用 | [課程頁 ↗](https://tai-shengyeh.github.io/raman-food-analysis/) |
| 高光譜影像 Hyperspectral | PCA + 分類 | SpectroFood | [課程頁 ↗](https://tai-shengyeh.github.io/hyperspectral-food-analysis/) |
| **NMR 核磁共振（本課）** | PCA + PLS（定量蘋果酸）| 40 支葡萄酒 ¹H-NMR | [課程頁 ↗](https://tai-shengyeh.github.io/nmr-food-analysis/teaching.html) |
| 螢光 EEM | PCA + 監督分類（新鮮度）| 橄欖油老化 | [課程頁 ↗](https://tai-shengyeh.github.io/olive-oil-eem/teaching.html) |

## 交付物

| 交付物 | 路徑 |
|------|------|
| 教學網頁（互動課程頁） | `index.html` → `teaching.html` |
| Python 分析 | `python/01_explore.py`、`02_pca.py`、`03_pls.py`（共用 `python/nmr_utils.py`）|
| 科學圖表 | `python/figures/`（原始光譜、分箱、PCA 陡坡 / 分數 / 負荷、PLS RMSECV / 預測 / 係數）|
| Orange 工作流 | `orange/wine_nmr_workflow.ows` + `orange/ORANGE_GUIDE.md`；特徵表 `data/wine_nmr_orange.tab`、`data/wine_nmr_buckets.csv` |
| 教學影片 | `videos/pca/final.mp4`（PCA）、`videos/pls/final.mp4`（PLS）；腳本 `videos/*/SCRIPT.md`、視覺規範 `videos/DESIGN.md` |

## 資料來源

**Wine ¹H-NMR** — 40 支不同產地與顏色的市售葡萄酒，¹H-NMR 光譜涵蓋 **6.0–0.5 ppm（8712 點）**，附 17 項化學參考值（含蘋果酸、乳酸、乙醇等）。
原始資料**未做緩衝液 / pH 校正**，共振訊號有明顯位移（misalignment）——正好用來示範「分箱（bucketing）」如何緩解位移、穩定建模。
取自哥本哈根大學 Quality & Technology 群組公開資料集（`Wine_NMR.zip`），對應 Larsen, van den Berg & Engelsen (2006), *Journal of Chemometrics* 20: 198–208。

## 重現分析

```bash
pip install numpy pandas scipy scikit-learn matplotlib
python python/01_explore.py   # 讀 .mat、看原始光譜、分箱（8712 點 → 138 桶）
python python/02_pca.py       # 面積歸一 + 置中 + PCA → 陡坡 / 分數 / 負荷
python python/03_pls.py       # PLS 回歸定量 malic acid → RMSECV / 預測 / 係數
# 圖輸出到 python/figures/
```

## Orange Data Mining 示範

1. File → 開啟 `data/wine_nmr_orange.tab`
2. Select Columns → `malicAcid` 設 Target，樣本欄設 Meta
3. Preprocess → Normalize（面積歸一）
4. PCA → 看酒款在前兩主成分的分布
5. Test & Score（含 PLS / Linear Regression）→ 比較 RMSE / R²
6. 觀察哪些 ppm 區段對蘋果酸的貢獻最大

## 關鍵結果

- **PCA**（分箱 + 面積歸一 + 置中）：PC1 **78.5%** / PC2 **11.4%**，前兩主成分累積 **89.9%**。
  最大變異主要由乙醇等主峰主導（酒精度約 11.2–14.5%），PCA 本身看不出蘋果酸這類微量成分。
- **PLS 定量蘋果酸（malic acid）**：40 支酒、7 個潛在變數（LV），
  **RMSECV ≈ 0.19、R²cv ≈ 0.93**；只用 1 個 LV 時 RMSECV 0.47，凸顯多變數共同建模的價值。
  係數最大的 ppm 落在 **約 2.96**（蘋果酸特徵）與 5.9 區段（相關訊號）。
- **教學重點**：未對齊的 NMR 用「分箱」即可穩定建模；PCA 看不到的定量資訊，PLS 用**整段光譜**就能「學」出來。

## 製作

科學圖表以 Python（scikit-learn）產生；教學影片以 **claude-code-video-kit**（純 CSS/JS + Playwright + FFmpeg）製作。
配色沿用本系列：teal `#0E7C7B` + coral `#E36414`。

> 教學提醒：本資料為示範用途。要做到出版品質，需再處理共振位移對齊、基線 / 相位校正，
> 並依「酒款身分」切分驗證集、保留獨立測試集，避免資料洩漏而高估表現。
