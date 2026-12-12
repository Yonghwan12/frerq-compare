/* dft.c : 방식 1 - DFT 직접 계산
 * 정의대로 X[k] = sum x[n] e^{-j2πkn/N} 을 k = 0 .. N/2 에 대해 계산하고
 * |X[k]|가 가장 큰 칸 k*를 찾아 f = k* · fs / N 으로 환산한다.
 * 시간 O(N^2), 추가 메모리 O(1).
 * cos/sin을 매번 새로 계산한다 (슬라이드 의사코드 그대로).
 */
#include <math.h>
#include "methods.h"

double est_dft(const double *x, int n, double fs)
{
    double best = -1.0;
    int kbest = 0;
    for (int k = 0; k <= n / 2; k++) {
        double re = 0.0, im = 0.0;
        for (int i = 0; i < n; i++) {
            double ang = 2.0 * PI * k * i / n;
            re += x[i] * cos(ang);
            im -= x[i] * sin(ang);
        }
        g_mults += 2ULL * n;          /* x·cos, x·sin */
        double mag = re * re + im * im;
        g_mults += 2;
        if (mag > best) { best = mag; kbest = k; }
    }
    return kbest * fs / n;
}

void dft_spectrum(const double *x, int n, double *re, double *im)
{
    for (int k = 0; k < n; k++) {
        re[k] = 0.0; im[k] = 0.0;
        for (int i = 0; i < n; i++) {
            double ang = 2.0 * PI * k * i / n;
            re[k] += x[i] * cos(ang);
            im[k] -= x[i] * sin(ang);
        }
    }
}
