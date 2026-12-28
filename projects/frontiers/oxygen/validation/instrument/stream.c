/* Strict hosted adapter for the portable integer monitor. No control output. */
#include "monitor.h"
#include <stdio.h>
#include <inttypes.h>
#include <string.h>

static int number(const char **source, int64_t *out, char end)
{
    const char *p = *source;
    int neg = *p == '-';
    if (neg) ++p;
    if (*p < '0' || *p > '9') return 0;
    int64_t n = 0;
    do {
        int digit = *p++ - '0';
        if (n > (INT64_MAX - digit)/10) return 0;
        n = 10*n + digit;
    } while (*p >= '0' && *p <= '9');
    if (*p != end) return 0;
    *out = neg ? -n : n;
    *source = p+1;
    return 1;
}

static int reject(const char *msg, uint32_t n)
{
    fprintf(stderr, "rejected %s after %" PRIu32 " records\n", msg, n);
    return 1;
}

static const char *reason(f19_status status)
{
    static const char *const reasons[] = {
        "ok", "config", "count", "sync", "clock", "gap", "voltage", "sign",
        "origin", "current", "capacity", "endpoint", "empty", "closed"
    };
    return reasons[status];
}

int main(int argc, char **argv)
{
    if (argc != 4) {
        fprintf(stderr, "usage: meter {q|i} {2|3} expected_rows < samples.csv\n");
        return 2;
    }
    const char *ep = argv[2], *count = argv[3];
    int64_t volts, expected;
    f19_mode mode;
    if (!strcmp(argv[1], "q")) mode = F19_Q_UAS;
    else if (!strcmp(argv[1], "i")) mode = F19_I_MA;
    else return reject("mode", 0);
    if (!number(&ep, &volts, 0) || !number(&count, &expected, 0))
        return reject("config", 0);
    f19_meter m;
    f19_report r;
    f19_status s = f19_init(&m, mode, volts, expected);
    if (s != F19_OK) return reject(reason(s), 0);
    char line[96];
    size_t pos = 0;
    int c;
    while ((c = getchar()) != EOF) {
        if (c != '\n') {
            if (pos + 1 >= sizeof line || !c) return reject("syntax", m.samples);
            line[pos++] = (char)c;
            continue;
        }
        line[pos] = 0;
        pos = 0;
        const char *p = line;
        int64_t qt, vt, v, x;
        if (!number(&p, &qt, ',') || !number(&p, &vt, ',') ||
            !number(&p, &v, ',') || !number(&p, &x, 0))
            return reject("syntax", m.samples);
        s = f19_push(&m, qt, vt, v, x);
        if (s != F19_OK) return reject(reason(s), m.samples);
    }
    if (ferror(stdin) || pos != 0) return reject("incomplete", m.samples);
    s = f19_finish(&m, &r);
    if (s != F19_OK) return reject(reason(s), m.samples);
    puts("samples,elapsed_ms,q_uAs,min_uV,energy_pJ,tail_pJ,moment_pJ,crossings,"
         "tail_us,i2_mA2ms,loss_low_uWh,loss_high_uWh,series_low_uWh,series_high_uWh,"
         "boost_low_uWh,boost_high_uWh,safe_tail_pJ,possible_tail_ms,possible_crossings,"
         "adv95_low_uWh,possible_tail_pJ,safe_tail_ms,adv95_high_uWh");
    printf("%" PRIu32 ",%" PRIu32 ",%" PRIu64 ",%" PRIu32 ",%" PRIu64 ",%" PRIu64
           ",%" PRIu64 ",%" PRIu32 ",%" PRIu64 ",%" PRIu64 ",%" PRIu32 ",%" PRIu32
           ",%" PRIu32 ",%" PRIu32 ",%" PRIu32 ",%" PRIu32 ",%" PRIu64
           ",%" PRIu32 ",%" PRIu32 ",%" PRId32 ",%" PRIu64
           ",%" PRIu32 ",%" PRId32 "\n",
           m.samples, m.elapsed_ms, m.q_uAs, m.min_uV, m.energy_pJ, m.tail_pJ, m.moment_pJ,
           m.crossings, m.tail_us, m.i2_mA2ms, r.loss_low_uWh, r.loss_high_uWh,
           r.series_low_uWh, r.series_high_uWh, r.boost_low_uWh, r.boost_high_uWh,
           m.safe_tail_pJ, m.possible_tail_ms, m.possible_crossings, r.adv95_low_uWh,
           m.possible_tail_pJ, m.safe_tail_ms, r.adv95_high_uWh);
    return ferror(stdout) || fflush(stdout) == EOF;
}
