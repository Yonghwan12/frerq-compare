/* bench.c : 세 방식의 시간·오차·곱셈 횟수 측정
 *
 * 사용법
 *   ./bench verify                         DFT와 FFT 스펙트럼 일치 검증
 *   ./bench <입력.txt> <결과.csv> [신호수] [반복]
 *       입력 파일 첫 줄: exp param N fs count
 *       이후 한 줄에 신호 하나: f_true x0 x1 ... x(N-1)
 *       결과는 CSV에 한 줄씩 덧붙인다 (없으면 헤더부터 만든다).
 */
#define _POSIX_C_SOURCE 199309L
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
#include "methods.h"

unsigned long long g_mults = 0;

static double now_ms(void)
{
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec * 1e3 + ts.tv_nsec / 1e6;
}

static int cmp_d(const void *a, const void *b)
{
    double x = *(const double *)a, y = *(const double *)b;
    return (x > y) - (x < y);
}

/* 방식 번호 -> 실행 */
static const char *NAMES[] = { "dft", "fft", "ac", "ac_interp" };
static double run(int m, const double *x, int n, double fs)
{
    switch (m) {
    case 0: return est_dft(x, n, fs);
    case 1: return est_fft(x, n, fs);
    case 2: return est_autocorr(x, n, fs, 0);
    default: return est_autocorr(x, n, fs, 1);
    }
}

static int verify(void)
{
    int n = 1024;
    double *x = malloc(sizeof(double) * n);
    double *r1 = malloc(sizeof(double) * n), *i1 = malloc(sizeof(double) * n);
    double *r2 = malloc(sizeof(double) * n), *i2 = malloc(sizeof(double) * n);
    srand(42);
    for (int i = 0; i < n; i++) x[i] = (double)rand() / RAND_MAX - 0.5;
    dft_spectrum(x, n, r1, i1);
    fft_spectrum(x, n, r2, i2);
    double maxd = 0.0;
    for (int k = 0; k < n; k++) {
        double d = hypot(r1[k] - r2[k], i1[k] - i2[k]);
        if (d > maxd) maxd = d;
    }
    printf("N = %d, DFT vs FFT 최대 차이 = %.3e  -> %s\n",
           n, maxd, maxd < 1e-9 ? "통과 (< 1e-9)" : "실패");
    free(x); free(r1); free(i1); free(r2); free(i2);
    return maxd < 1e-9 ? 0 : 1;
}

int main(int argc, char **argv)
{
    if (argc >= 2 && strcmp(argv[1], "verify") == 0) return verify();
    if (argc < 3) {
        fprintf(stderr, "usage: %s verify | <in.txt> <out.csv> [signals] [reps]\n", argv[0]);
        return 1;
    }
    FILE *in = fopen(argv[1], "r");
    if (!in) { perror(argv[1]); return 1; }
    char exp[32], param[32];
    int n, count;
    double fs;
    if (fscanf(in, "%31s %31s %d %lf %d", exp, param, &n, &fs, &count) != 5) {
        fprintf(stderr, "잘못된 헤더\n"); return 1;
    }
    int maxsig = argc >= 4 ? atoi(argv[3]) : count;
    int reps   = argc >= 5 ? atoi(argv[4]) : 5;
    if (maxsig > count) maxsig = count;

    FILE *out = fopen(argv[2], "r");
    int need_header = (out == NULL);
    if (out) fclose(out);
    out = fopen(argv[2], "a");
    if (!out) { perror(argv[2]); return 1; }
    if (need_header)
        fprintf(out, "exp,param,N,method,idx,f_true,f_est,abs_err,success,time_ms,mults\n");

    double *x = malloc(sizeof(double) * n);
    double *t = malloc(sizeof(double) * reps);
    for (int s = 0; s < maxsig; s++) {
        double f_true;
        if (fscanf(in, "%lf", &f_true) != 1) break;
        for (int i = 0; i < n; i++)
            if (fscanf(in, "%lf", &x[i]) != 1) { fprintf(stderr, "데이터 부족\n"); return 1; }
        for (int m = 0; m < 4; m++) {
            double f_est = 0.0;
            unsigned long long mults = 0;
            for (int r = 0; r < reps; r++) {
                g_mults = 0;
                double t0 = now_ms();
                f_est = run(m, x, n, fs);
                t[r] = now_ms() - t0;
                mults = g_mults;
            }
            qsort(t, reps, sizeof(double), cmp_d);
            double err = fabs(f_est - f_true);
            int ok = err <= 0.02 * f_true;          /* 성공 = 오차가 f의 2% 이내 */
            fprintf(out, "%s,%s,%d,%s,%d,%.6f,%.6f,%.6f,%d,%.6f,%llu\n",
                    exp, param, n, NAMES[m], s, f_true, f_est, err, ok,
                    t[reps / 2], mults);
        }
    }
    printf("%s %s (N=%d): 신호 %d개 x 반복 %d회 완료\n", exp, param, n, maxsig, reps);
    free(x); free(t);
    fclose(in); fclose(out);
    return 0;
}
