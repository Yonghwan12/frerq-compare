#!/usr/bin/env bash
# run_all.sh : 데이터 생성 -> 빌드 -> 검증 -> 측정 -> 그래프 (처음부터 끝까지 한 번에)
set -e
cd "$(dirname "$0")"

python3 tools/gen_signal.py
make
./bench verify | tee results/verify.txt

rm -f results/raw.csv
# 실험 A: N이 큰 경우 DFT가 오래 걸려서 신호 수를 20개로 줄인다 (보고서에 명시)
for n in 64 128 256 512 1024 2048; do ./bench data/A_$n.txt results/raw.csv 100 5; done
for n in 4096 8192 16384;          do ./bench data/A_$n.txt results/raw.csv 20 5;  done
# 실험 B: 잡음
for s in -10 -5 0 5 10 15 20;      do ./bench data/B_$s.txt results/raw.csv 100 5; done
# 실험 C: 치우친 입력
for c in dc two harm;              do ./bench data/C_$c.txt results/raw.csv 100 5; done

python3 tools/plot.py
