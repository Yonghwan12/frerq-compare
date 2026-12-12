CC = gcc
CFLAGS = -O2 -Wall -std=c11
LDLIBS = -lm

SRC = src/bench.c src/dft.c src/fft.c src/autocorr.c

bench: $(SRC) src/methods.h
	$(CC) $(CFLAGS) -o bench $(SRC) $(LDLIBS)

clean:
	rm -f bench
