import sys, subprocess, json
from pathlib import Path
if sys.platform.startswith('win'):
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.detach()); sys.stderr = codecs.getwriter('utf-8')(sys.stderr.detach())
NARR = Path(__file__).resolve().parent / "assets" / "narration"
SUBTITLES = [
    "PLS 回歸：讓模型學會定量蘋果酸含量",
    "PCA 不看答案，PLS 回歸衝著含量數值去",
    "PLS 把軸轉去對齊蘋果酸濃度梯度",
    "找潛在變量 LV，最大化與蘋果酸含量共變異",
    "交叉驗證：訓練與測試分開才誠實",
    "7 個 LV → RMSECV 最低 0.19 g/L，停在這裡",
    "R²cv=0.93，RMSECV=0.19 g/L，預測精準",
    "~2.96 ppm 係數最大，對應蘋果酸 CH₂ 訊號",
    "蘋果酸高低影響酸感，乳酸發酵是關鍵工藝",
    "成分定量、品控、真偽產地——都靠 PLS",
    "先用 PCA 探索，再用 PLS 回歸預測含量",
    "PLS 回歸：讓 NMR 光譜說出蘋果酸含量",
    "接下來：用 Orange 親手做一次",
]
def dur(p):
    r=subprocess.run(["ffprobe","-v","quiet","-print_format","json","-show_format",str(p)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
    return float(json.loads(r.stdout.decode())["format"]["duration"])
PAGES,total=[],0
for i in range(1,14):
    p=NARR/f"page-{i:02d}.mp3"
    if not p.exists(): print(f"missing {p.name}"); sys.exit()
    d=dur(p); pd=int(round(d+2.5)); total+=pd
    PAGES.append(f'  {{ i: {i}, dur: {pd}, sub: "{SUBTITLES[i-1]}" }}')
    print(f"page-{i:02d}: {d:.2f}s -> {pd}s")
print("\nconst PAGES = [\n"+",\n".join(PAGES)+"\n];")
print("\nPAGES_TIMINGS = ["+", ".join(f'{{"i": {i+1}, "dur": {int(x.split("dur: ")[1].split(",")[0])}}}' for i,x in enumerate(PAGES))+"]")
print(f"\nTOTAL = {total}s   (record waitForTimeout = {total*1000+800} ms)")
