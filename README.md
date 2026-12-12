# 잡음 속에서 주파수를 찾는 세 가지 방법

고급알고리즘 개인프로젝트 — DFT 직접 계산 · FFT · 자기상관 비교

- 학번: 2026193217 / 이름: 김용환

## 구성
- `src/` : dft.c, fft.c, autocorr.c (세 방식), bench.c (측정), methods.h
- `tools/gen_signal.py` : 입력 신호 생성 (시드 2026 고정)
- `tools/plot.py` : 그래프·요약표 생성
- `data/` : 생성된 입력 (용량 때문에 저장소에는 없음, 스크립트로 생성)
- `results/` : raw.csv, summary.txt, 그래프 PNG
- `report/REPORT.md` : 보고서

## 필요한 것
- gcc, make, bash (Linux / macOS / Windows는 WSL)
- Python 3, numpy, matplotlib (`pip install numpy matplotlib`)

## 실행 방법
```bash
./run_all.sh
```
신호 생성 → 빌드 → DFT·FFT 일치 검증 → 실험 A·B·C 측정 → 그래프 순서로 실행됩니다.
결과는 `results/`에 저장됩니다. (실험 A의 큰 N에서 DFT가 느려 전체 약 5~10분)

## 측정 조건
- fs = 1000 Hz, 진폭 1, 위상 무작위, f는 50~400 Hz 무작위
- 시간: clock_gettime(CLOCK_MONOTONIC), 신호당 5회 반복의 중앙값
- 성공: |f_est − f| ≤ 0.02·f
- 컴파일: gcc -O2, 세 방식 모두 같은 환경
