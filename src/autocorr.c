/* autocorr.c : 방식 3 - 자기상관
 * R[τ] = (1/(N-τ)) Σ x[n]·x[n+τ] 를 τ = 0 .. N/2+1 에 대해 계산하고,
 * τ ≥ TAU_MIN 에서 R[τ] > THRESH·R[0] 인 첫 번째 극대 τ*를 한 주기로 본다.
 * f = fs / τ*.  interp = 1 이면 포물선 보간으로 τ*를 소수점까지 다듬는다.
 * 시간 O(N·L), 추가 메모리 O(N).
 */
#include <stdlib.h>
#include "methods.h"

#define TAU_MIN 2      /* fs = 1000 Hz, f ≤ 400 Hz 이면 주기 ≥ 2.5 샘플 */
#define THRESH  0.2    /* 잡음이 만든 작은 봉우리를 거르는 문턱값 (보고서에 명시) */

double est_autocorr(const double *x, int n, double fs, int interp)
{
    int L = n / 2 + 1;
    double *R = malloc(sizeof(double) * (L + 1));
    for (int t = 0; t <= L; t++) {
        double r = 0.0;
        for (int i = 0; i < n - t; i++) r += x[i] * x[i + t];
        g_mults += (unsigned long long)(n - t);
        R[t] = r / (n - t);              /* 비편향 정규화 */
    }
    double tau = 0.0;
    for (int t = TAU_MIN; t < L; t++) {
        if (R[t] > R[t - 1] && R[t] >= R[t + 1] && R[t] > THRESH * R[0]) {
            tau = t;
            if (interp) {
                double y0 = R[t - 1], y1 = R[t], y2 = R[t + 1];
                double den = y0 - 2.0 * y1 + y2;
                if (den != 0.0) tau += 0.5 * (y0 - y2) / den;
            }
            break;
        }
    }
    free(R);
    return tau > 0.0 ? fs / tau : 0.0;   /* 못 찾으면 0 Hz (실패로 집계) */
}
