"""plot.py : results/raw.csv 를 읽어 그래프와 요약표를 만든다

실행: python3 tools/plot.py
출력: results/*.png, results/summary.txt
"""
import csv
import os
from collections import defaultdict

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.join(os.path.dirname(__file__), "..")
RES = os.path.join(ROOT, "results")
METHODS = ["dft", "fft", "ac", "ac_interp"]
LABEL = {"dft": "DFT 직접", "fft": "FFT", "ac": "자기상관", "ac_interp": "자기상관+보간"}
MARK = {"dft": "o-", "fft": "s-", "ac": "^-", "ac_interp": "v--"}

# 한글 글꼴 (없으면 기본 글꼴, 글자가 네모로 보이면 여기만 바꾸면 됨)
for font in ["Malgun Gothic", "AppleGothic", "NanumGothic", "Noto Sans CJK KR"]:
    if any(font in f.name for f in matplotlib.font_manager.fontManager.ttflist):
        plt.rcParams["font.family"] = font
        break
plt.rcParams["axes.unicode_minus"] = False

rows = defaultdict(list)          # (exp, param, method) -> [row, ...]
with open(os.path.join(RES, "raw.csv")) as fp:
    for r in csv.DictReader(fp):
        rows[(r["exp"], r["param"], r["method"])].append(r)


def stat(exp, param, m):
    v = rows.get((exp, param, m), [])
    if not v:
        return None
    return {
        "time": float(np.median([float(r["time_ms"]) for r in v])),
        "mults": float(np.median([float(r["mults"]) for r in v])),
        "mae": float(np.mean([float(r["abs_err"]) for r in v])),
        "succ": 100.0 * np.mean([int(r["success"]) for r in v]),
    }


params = lambda exp: sorted({k[1] for k in rows if k[0] == exp}, key=float if exp != "C" else str)
out = []

# ---------- 실험 A: 크기 ----------
Ns = [int(p) for p in params("A")]
if Ns:
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    out.append("[실험 A] 로그-로그 기울기 (시간 / 곱셈 횟수)")
    for m in METHODS:
        t = [stat("A", str(n), m)["time"] for n in Ns]
        c = [stat("A", str(n), m)["mults"] for n in Ns]
        st = np.polyfit(np.log2(Ns), np.log2(t), 1)[0]
        sc = np.polyfit(np.log2(Ns), np.log2(c), 1)[0]
        ax[0].loglog(Ns, t, MARK[m], base=2, label=f"{LABEL[m]} (기울기 {st:.2f})")
        ax[1].loglog(Ns, c, MARK[m], base=2, label=f"{LABEL[m]} (기울기 {sc:.2f})")
        out.append(f"  {LABEL[m]:10s} 시간 {st:.2f}   곱셈 {sc:.2f}")
    ax[0].set(title="실험 A: N에 따른 실행 시간", xlabel="N", ylabel="시간 (ms, 중앙값)")
    ax[1].set(title="실험 A: N에 따른 곱셈 횟수", xlabel="N", ylabel="곱셈 횟수")
    for a in ax:
        a.grid(True, which="both", alpha=0.3); a.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(os.path.join(RES, "A_time_mults.png"), dpi=150)

    # DFT / FFT 시간 비 vs N / log2 N  (H2)
    ratio = [stat("A", str(n), "dft")["time"] / stat("A", str(n), "fft")["time"] for n in Ns]
    fig, ax = plt.subplots(figsize=(5.5, 4))
    ax.loglog(Ns, ratio, "o-", base=2, label="실측 DFT/FFT 시간 비")
    ax.loglog(Ns, [n / np.log2(n) for n in Ns], "k--", base=2, label="N / log2(N)")
    ax.set(title="H2: DFT 대비 FFT 속도 배율", xlabel="N", ylabel="배")
    ax.grid(True, which="both", alpha=0.3); ax.legend()
    fig.tight_layout(); fig.savefig(os.path.join(RES, "A_ratio.png"), dpi=150)

    # N에 따른 오차 (해상도, H4)
    fig, ax = plt.subplots(figsize=(5.5, 4))
    for m in METHODS:
        ax.loglog(Ns, [stat("A", str(n), m)["mae"] for n in Ns], MARK[m], base=2, label=LABEL[m])
    ax.loglog(Ns, [1000 / (4 * n) for n in Ns], "k:", base=2, label="fs/(4N) (칸 양자화 평균 오차)")
    ax.set(title="실험 A: N에 따른 평균 오차", xlabel="N", ylabel="MAE (Hz)")
    ax.grid(True, which="both", alpha=0.3); ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(os.path.join(RES, "A_error.png"), dpi=150)

    out.append("\n[실험 A] N별 표 (시간 ms / MAE Hz / 성공률 %)")
    for n in Ns:
        out.append(f"  N={n:6d} " + "  ".join(
            f"{m}:{stat('A', str(n), m)['time']:.4f}/{stat('A', str(n), m)['mae']:.2f}/{stat('A', str(n), m)['succ']:.0f}"
            for m in METHODS))

# ---------- 실험 B: 잡음 ----------
snrs = [int(p) for p in params("B")]
if snrs:
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    for m in METHODS:
        ax[0].plot(snrs, [stat("B", str(s), m)["succ"] for s in snrs], MARK[m], label=LABEL[m])
        ax[1].semilogy(snrs, [stat("B", str(s), m)["mae"] for s in snrs], MARK[m], label=LABEL[m])
    ax[0].set(title="실험 B: SNR에 따른 성공률 (N=1024)", xlabel="SNR (dB)", ylabel="성공률 (%)", ylim=(-5, 105))
    ax[1].set(title="실험 B: SNR에 따른 평균 오차", xlabel="SNR (dB)", ylabel="MAE (Hz)")
    for a in ax:
        a.grid(True, alpha=0.3); a.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(os.path.join(RES, "B_noise.png"), dpi=150)
    out.append("\n[실험 B] SNR별 성공률 %")
    for s in snrs:
        out.append(f"  SNR={s:4d} dB " + "  ".join(f"{m}:{stat('B', str(s), m)['succ']:.0f}" for m in METHODS))

# ---------- 실험 C: 치우친 입력 ----------
cases = [c for c in ["dc", "two", "harm"] if ("C", c, "fft") in rows]
if cases:
    names = {"dc": "직류 오프셋", "two": "두 주파수 합성", "harm": "고조파 포함"}
    fig, ax = plt.subplots(figsize=(7, 4))
    w = 0.2
    for i, m in enumerate(METHODS):
        ax.bar(np.arange(len(cases)) + (i - 1.5) * w,
               [stat("C", c, m)["succ"] for c in cases], w, label=LABEL[m])
    ax.set_xticks(range(len(cases)), [names[c] for c in cases])
    ax.set(title="실험 C: 치우친 입력에서의 성공률 (N=1024, SNR 20 dB)", ylabel="성공률 (%)", ylim=(0, 105))
    ax.grid(True, axis="y", alpha=0.3); ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(os.path.join(RES, "C_biased.png"), dpi=150)
    out.append("\n[실험 C] 경우별 성공률 % / MAE Hz")
    for c in cases:
        out.append(f"  {names[c]:8s} " + "  ".join(
            f"{m}:{stat('C', c, m)['succ']:.0f}/{stat('C', c, m)['mae']:.2f}" for m in METHODS))

with open(os.path.join(RES, "summary.txt"), "w") as fp:
    fp.write("\n".join(out) + "\n")
print("\n".join(out))
print("\n그래프 저장 위치:", os.path.abspath(RES))
