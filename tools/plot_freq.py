"""plot_freq.py : H5 검증 - 참 주파수 f에 따른 오차 (실험 A, N=1024, SNR 20 dB)

실행: python3 tools/plot_freq.py   (plot.py 와 같은 폴더 구조, raw.csv 필요)
출력: results/H5_freq.png, results/H5_summary.txt
"""
import csv
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RES = os.path.join(os.path.dirname(__file__), "..", "results")
for font in ["Malgun Gothic", "AppleGothic", "NanumGothic", "Noto Sans CJK KR"]:
    if any(font in f.name for f in matplotlib.font_manager.fontManager.ttflist):
        plt.rcParams["font.family"] = font
        break
plt.rcParams["axes.unicode_minus"] = False

METHODS = ["fft", "ac", "ac_interp"]
LABEL = {"fft": "FFT", "ac": "자기상관", "ac_interp": "자기상관+보간"}
COLOR = {"fft": "tab:orange", "ac": "tab:green", "ac_interp": "tab:red"}

data = {m: [] for m in METHODS}          # (f_true, abs_err, success)
with open(os.path.join(RES, "raw.csv")) as fp:
    for r in csv.DictReader(fp):
        if r["exp"] == "A" and r["param"] == "1024" and r["method"] in data:
            data[r["method"]].append((float(r["f_true"]), float(r["abs_err"]), int(r["success"])))

fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
for m in METHODS:
    f, e, _ = map(np.array, zip(*data[m]))
    ax[0].scatter(f, e, s=12, alpha=0.7, color=COLOR[m], label=LABEL[m])
ax[0].set_yscale("log")
ax[0].set(title="H5: 참 주파수에 따른 오차 (N=1024, SNR 20 dB)", xlabel="참 주파수 f (Hz)", ylabel="오차 (Hz)")
ax[0].grid(True, which="both", alpha=0.3); ax[0].legend(fontsize=8)

edges = [50, 125, 200, 275, 350, 400.001]
lines = ["[H5] 주파수 구간별 성공률 % / 평균 오차 Hz (N=1024, SNR 20 dB)"]
width = 0.25
for i, m in enumerate(METHODS):
    f, e, s = map(np.array, zip(*data[m]))
    rates = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        k = (f >= lo) & (f < hi)
        rates.append(100 * s[k].mean() if k.any() else np.nan)
        lines.append(f"  {LABEL[m]:10s} {lo:3.0f}~{min(hi, 400):3.0f} Hz: 신호 {k.sum():2d}개  "
                     f"성공 {rates[-1]:5.1f}%  MAE {e[k].mean() if k.any() else float('nan'):6.2f}")
    ax[1].bar(np.arange(len(rates)) + (i - 1) * width, rates, width, color=COLOR[m], label=LABEL[m])
ax[1].set_xticks(range(len(edges) - 1), [f"{int(a)}~{min(int(b), 400)}" for a, b in zip(edges[:-1], edges[1:])])
ax[1].set(title="H5: 주파수 구간별 성공률", xlabel="참 주파수 구간 (Hz)", ylabel="성공률 (%)", ylim=(0, 105))
ax[1].grid(True, axis="y", alpha=0.3); ax[1].legend(fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(RES, "H5_freq.png"), dpi=150)

open(os.path.join(RES, "H5_summary.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
