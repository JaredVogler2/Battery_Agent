/* Synthetic host benchmark of the portable core. No acquisition or control. */
#include "monitor.h"
#include <inttypes.h>
#include <stdio.h>
#include <time.h>

int main(void)
{
    enum { steps = 20000, passes = 500 };
    printf("meter=%zu bytes, report=%zu bytes\n", sizeof(f19_meter), sizeof(f19_report));
    for (int chatter = 0; chatter <= 1; chatter++) {
        f19_meter m;
        f19_report r;
        uint64_t checksum = 0;
        const clock_t start = clock();
        if (start == (clock_t)-1) return 2;
        for (int pass = 0; pass < passes; pass++) {
            if (f19_init(&m, F19_I_MA, 2, steps+1) ||
                f19_push(&m, 0, 0, 4300000, 0)) return 1;
            for (int j = 1; j <= steps; ++j) {
                const int64_t t = (int64_t)j * 500;
                int64_t v = 4300000 - (int64_t)115*j;
                if (chatter && j < steps) v = (j%2) ? 2995000 : 3005000;
                if (f19_push(&m, t, t, v, 11700)) return 1;
            }
            if (f19_finish(&m, &r)) return 1;
            checksum += r.series_low_uWh;
        }
        const clock_t end = clock();
        if (end == (clock_t)-1 || end <= start) return 2;
        double elapsed = (double)(end - start) / CLOCKS_PER_SEC;
        printf("%s %d intervals %.2f ns/interval checksum=%" PRIu64 "\n",
               chatter ? "crossings" : "linear", steps*passes,
               1e9 * elapsed / (steps*passes), checksum);
    }
    return 0;
}
