/* methods.h : 세 가지 주파수 추정 방식의 함수 선언 */
#ifndef METHODS_H
#define METHODS_H

/* 곱셈 횟수 카운터 (bench.c에 정의). 각 방식이 실수 곱셈을 할 때마다 더한다. */
extern unsigned long long g_mults;

#define PI 3.14159265358979323846

/* 방식 1: DFT 직접 계산, O(N^2) */
double est_dft(const double *x, int n, double fs);

/* 방식 2: FFT (radix-2 Cooley-Tukey, 재귀), O(N log N). n은 2의 거듭제곱 */
double est_fft(const double *x, int n, double fs);

/* 방식 3: 자기상관, O(N*L). interp = 1이면 포물선 보간 사용 */
double est_autocorr(const double *x, int n, double fs, int interp);

/* 검증용: 스펙트럼 전체를 계산 (k = 0 .. n-1) */
void dft_spectrum(const double *x, int n, double *re, double *im);
void fft_spectrum(const double *x, int n, double *re, double *im);

#endif
