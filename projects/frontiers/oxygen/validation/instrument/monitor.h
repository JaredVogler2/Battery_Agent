#ifndef F19_MONITOR_H
#define F19_MONITOR_H

/* Offline discharge records only. Caller owns all storage.
 * See README for signs, endpoint windows, units and numerical assumptions. */
#include <stdint.h>

typedef enum { F19_Q_UAS = 1, F19_I_MA = 2 } f19_mode;
typedef enum {
    F19_OK = 0, F19_CONFIG, F19_COUNT, F19_SYNC, F19_CLOCK, F19_GAP,
    F19_VOLTAGE, F19_SIGN, F19_ORIGIN, F19_CURRENT, F19_CAPACITY,
    F19_ENDPOINT, F19_EMPTY, F19_CLOSED
} f19_status;

typedef struct {
    uint64_t q_uAs, energy_pJ, tail_pJ, moment_pJ;
    uint64_t tail_us, i2_mA2ms, safe_tail_pJ, possible_tail_pJ;
    uint32_t safe_tail_ms, possible_tail_ms, possible_crossings;
    uint32_t elapsed_ms, voltage_uV, min_uV, end_uV;
    uint32_t samples, expected, crossings;
    f19_mode mode;
    f19_status status;
} f19_meter;

typedef struct {
    uint32_t series_low_uWh, series_high_uWh;
    uint32_t boost_low_uWh, boost_high_uWh;
    uint32_t loss_low_uWh, loss_high_uWh;  /* series stage alone, before reserve */
    int32_t adv95_low_uWh, adv95_high_uWh;  /* extra useful energy, with +/-5 mV uncertainty */
} f19_report;

f19_status f19_init(f19_meter *m, f19_mode mode, int64_t endpoint_V, int64_t expected);
f19_status f19_push(f19_meter *m, int64_t q_ms, int64_t v_ms,
                    int64_t voltage_uV, int64_t signed_value);
f19_status f19_finish(f19_meter *m, f19_report *out);
#endif
