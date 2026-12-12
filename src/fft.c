/* fft.c : 방식 2 - FFT (radix-2 Cooley-Tukey, 재귀)
 * 짝수/홀수 번째 샘플로 나눠 재귀 계산 후 X[k] = E[k] + W^k O[k] 로 합친다.
 * 시간 O(N log N), 추가 메모리 O(N). N은 2의 거듭제곱이어야 한다.
 */
#include <math.h>
#include <stdlib.h>
#include "methods.h"

static void fft_rec(double *re, double *im, int n)
{
    if (n == 1) return;
    int h = n / 2;
    double *buf = malloc(sizeof(double) * 2 * n);   /* E, O 의 실수부·허수부 */
    double *er = buf, *ei = buf + h, *or_ = buf + 2 * h, *oi = buf + 3 * h;
    for (int i = 0; i < h; i++) {
        er[i] = re[2 * i];     ei[i] = im[2 * i];
        or_[i] = re[2 * i + 1]; oi[i] = im[2 * i + 1];
    }
    fft_rec(er, ei, h);
    fft_rec(or_, oi, h);
    for (int k = 0; k < h; k++) {
        double ang = -2.0 * PI * k / n;
        double wr = cos(ang), wi = sin(ang);
        double tr = wr * or_[k] - wi * oi[k];          /* t = W^k · O[k] */
        double ti = wr * oi[k] + wi * or_[k];
        g_mults += 4;
        re[k] = er[k] + tr;      im[k] = ei[k] + ti;
        re[k + h] = er[k] - tr;  im[k + h] = ei[k] - ti;
    }
    free(buf);
}

void fft_spectrum(const double *x, int n, double *re, double *im)
{
    for (int i = 0; i < n; i++) { re[i] = x[i]; im[i] = 0.0; }
    fft_rec(re, im, n);
}

double est_fft(const double *x, int n, double fs)
{
    double *re = malloc(sizeof(double) * n);
    double *im = malloc(sizeof(double) * n);
    fft_spectrum(x, n, re, im);
    double best = -1.0;
    int kbest = 0;
    for (int k = 0; k <= n / 2; k++) {
        double mag = re[k] * re[k] + im[k] * im[k];
        g_mults += 2;
        if (mag > best) { best = mag; kbest = k; }
    }
    free(re); free(im);
    return kbest * fs / n;
}
