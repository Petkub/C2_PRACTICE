// Accepted, but g++ -Wall warns: an unused variable and a variable that may be used uninitialized.
#include <bits/stdc++.h>
using namespace std;

// The big tests read 2 MB and write 1 MB: cin / cout of macOS's libc++ took 0.5 s of the 1 s limit on a GitHub
// macOS runner (and over 1 s now and then: the regression flake of 2026-12-13), so this sample reads and writes
// through its own buffers and stays far under the limit on every system.
static char ibuf[1 << 16], obuf[1 << 16];
static size_t ilen = 0, ipos = 0, opos = 0;

static int get() {
    if (ipos == ilen) {
        ilen = fread(ibuf, 1, sizeof ibuf, stdin), ipos = 0;
        if (ilen == 0) return -1;
    }
    return ibuf[ipos++];
}

static long long read_int() {
    int c = get();
    while (c != -1 && c != '-' && (c < '0' || c > '9')) c = get();
    if (c == -1) return 0;                     // end of input (a wrong problem's data): like cin, 0
    bool neg = c == '-';
    if (neg) c = get();
    long long v = 0;
    for (; c >= '0' && c <= '9'; c = get()) v = v * 10 + (c - '0');
    return neg ? -v : v;
}

static void flush_out() { fwrite(obuf, 1, opos, stdout), opos = 0; }

static void write_line(long long v) {
    if (opos + 24 > sizeof obuf) flush_out();
    char t[24];
    int k = 0;
    unsigned long long u = v < 0 ? 0ULL - (unsigned long long)v : (unsigned long long)v;
    do t[k++] = char('0' + u % 10), u /= 10; while (u);
    if (v < 0) obuf[opos++] = '-';
    while (k) obuf[opos++] = t[--k];
    obuf[opos++] = '\n';
}

int32_t main() {
    int unused;
    int maybe;
    int n = read_int(), m = read_int(), q = read_int();
    vector<long long> pa(n + 1, 0), pb(m + 1, 0);
    for (int i = 1; i <= n; i++) pa[i] = pa[i - 1] + read_int();
    for (int j = 1; j <= m; j++) pb[j] = pb[j - 1] + read_int();
    if (n > 1000000) maybe = n;
    if (q > 1000000) write_line(maybe);
    while (q--) {
        int r1 = read_int(), c1 = read_int(), r2 = read_int(), c2 = read_int();
        write_line((pa[r2] - pa[r1 - 1]) * (pb[c2] - pb[c1 - 1]));
    }
    flush_out();
    return 0;
}
