import sys, subprocess, json
from pathlib import Path
if sys.platform.startswith('win'):
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.detach()); sys.stderr = codecs.getwriter('utf-8')(sys.stderr.detach())
NARR = Path(__file__).resolve().parent / "assets" / "narration"
SUBTITLES = [
    "NMR 把一支酒拆成 8712 個化學位移點",
    "每支酒是一條 ppm 光譜，橫軸是化學位移",
    "乙醇高峰在 1.17 / 3.65 ppm，其餘訊號被蓋住",
    "bucketing 消偏移，面積標準化消濃度差",
    "PC1＝最大分散方向，PC2 與它垂直",
    "X ≈ T·Pᵀ：分數看樣本，負荷量看 ppm",
    "PC1=78.5%，前 3 個成分佔 95.7%",
    "蘋果酸高低在 PC1 方向有梯度分佈",
    "負荷量高峰對應乙醇、有機酸、糖的 ppm 位",
    "1.17 = 乙醇 CH₃，2.96 ≈ 蘋果酸 CH₂",
    "PCA 非監督：探索分群看結構，不做預測",
    "光譜 → bucketing → PCA → 分數 / 負荷量 / 陡坡",
    "PCA：把 8712 個化學位移，壓縮成看得懂方向",
    "下一支：PLS 回歸，從 NMR 預測蘋果酸含量",
]
def dur(p):
    r=subprocess.run(["ffprobe","-v","quiet","-print_format","json","-show_format",str(p)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
    return float(json.loads(r.stdout.decode())["format"]["duration"])
PAGES,total=[],0
for i in range(1,15):
    p=NARR/f"page-{i:02d}.mp3"
    if not p.exists(): print(f"missing {p.name}"); sys.exit()
    d=dur(p); pd=int(round(d+2.5)); total+=pd
    PAGES.append(f'  {{ i: {i}, dur: {pd}, sub: "{SUBTITLES[i-1]}" }}')
    print(f"page-{i:02d}: {d:.2f}s -> {pd}s")
print("\nconst PAGES = [\n"+",\n".join(PAGES)+"\n];")
print("\nPAGES_TIMINGS = ["+", ".join(f'{{"i": {i+1}, "dur": {int(x.split("dur: ")[1].split(",")[0])}}}' for i,x in enumerate(PAGES))+"]")
print(f"\nTOTAL = {total}s   (record waitForTimeout = {total*1000+800} ms)")
