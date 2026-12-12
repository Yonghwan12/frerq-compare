"""gen_signal.py : 실험 A·B·C 입력 신호 생성 (시드 고정)

x[n] = A·sin(2π f n / fs + φ) + w[n],  w ~ N(0, σ²)
SNR(dB) = 10·log10((A²/2) / σ²)

출력: data/<실험>_<조건>.txt
  첫 줄  : exp param N fs count
  이후   : f_true x0 x1 ... x(N-1)   (신호 하나당 한 줄)

실행: python3 tools/gen_signal.py
"""
import os
import numpy as np

FS = 1000.0
A = 1.0
COUNT = 100
SEED = 2026
OUT = os.path.join(os.path.dirname(__file__), "..", "data")


def tone(rng, n, f, amp=A):
    t = np.arange(n)
    phi = rng.uniform(0, 2 * np.pi)
    return amp * np.sin(2 * np.pi * f * t / FS + phi)


def noise(rng, n, snr_db):
    sigma = np.sqrt((A ** 2 / 2) / 10 ** (snr_db / 10))
    return rng.normal(0.0, sigma, n)


def write(exp, param, n, signals):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, f"{exp}_{param}.txt")
    with open(path, "w") as fp:
        fp.write(f"{exp} {param} {n} {FS:g} {len(signals)}\n")
        for f, x in signals:
            fp.write(f"{f:.6f} " + " ".join(f"{v:.6f}" for v in x) + "\n")
    print("생성:", path)


def make(exp, param, n, seed, builder):
    rng = np.random.default_rng(seed)
    signals = []
    for _ in range(COUNT):
        f = rng.uniform(50, 400)          # FFT 칸에 딱 맞지 않는 값이 대부분
        signals.append(builder(rng, n, f))
    write(exp, param, n, signals)


def main():
    # 실험 A: 크기 N = 64 ~ 16384, SNR 20 dB
    for i, n in enumerate([64 * 2 ** k for k in range(9)]):
        make("A", str(n), n, SEED + i,
             lambda rng, n, f: (f, tone(rng, n, f) + noise(rng, n, 20)))

    # 실험 B: SNR = -10 ~ 20 dB, N = 1024
    for i, snr in enumerate(range(-10, 21, 5)):
        make("B", str(snr), 1024, SEED + 100 + i,
             lambda rng, n, f, snr=snr: (f, tone(rng, n, f) + noise(rng, n, snr)))

    # 실험 C: 치우친 입력, N = 1024, SNR 20 dB
    n = 1024
    # C1. 직류 오프셋 1.0 (신호 진폭과 같은 크기)
    make("C", "dc", n, SEED + 200,
         lambda rng, n, f: (f, tone(rng, n, f) + 1.0 + noise(rng, n, 20)))
    # C2. 두 주파수 합성: 정답은 진폭 1인 주성분, 방해 성분 진폭 0.5
    make("C", "two", n, SEED + 201,
         lambda rng, n, f: (f, tone(rng, n, f) + tone(rng, n, rng.uniform(50, 400), 0.5)
                            + noise(rng, n, 20)))
    # C3. 고조파 포함: 2f(진폭 0.6), 3f(진폭 0.4). 3f가 fs/2를 넘지 않도록 f를 50~160 Hz로 제한
    def harm(rng, n, f):
        f = 50 + (f - 50) * (160 - 50) / (400 - 50)
        x = tone(rng, n, f) + tone(rng, n, 2 * f, 0.6) + tone(rng, n, 3 * f, 0.4)
        return f, x + noise(rng, n, 20)
    make("C", "harm", n, SEED + 202, harm)


if __name__ == "__main__":
    main()
