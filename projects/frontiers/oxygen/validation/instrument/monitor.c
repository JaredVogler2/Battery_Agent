#include "monitor.h"

#define BUS UINT64_C(3000000)
#define ERROR_UV UINT64_C(5000)
#define UWH_PJ UINT64_C(3600000000)
#define MAX_Q UINT64_C(360000000000)
#define MAX_I UINT64_C(100000)

/* All calculations are integer. Use rounded nearest for measurements and
 * directed rounding for the delivered energy bounds. */
static uint64_t nearest(uint64_t x, uint64_t d) { return (x + d/2) / d; }
static uint64_t up(uint64_t x, uint64_t d) { return (x + d-1) / d; }
static uint64_t sub0(uint64_t a, uint64_t b) { return a > b ? a-b : 0; }

f19_status f19_init(f19_meter *m, f19_mode mode, int64_t endpoint_V, int64_t expected)
{
    *m = (f19_meter){0};
    if ((mode != F19_Q_UAS && mode != F19_I_MA) ||
        (endpoint_V != 2 && endpoint_V != 3) || expected < 2 || expected > 1000000)
        return m->status = F19_CONFIG;
    m->mode = mode;
    m->expected = (uint32_t)expected;
    m->end_uV = (uint32_t)endpoint_V * 1000000u;
    return F19_OK;
}

/* a,b are ordered voltages, independent of direction. Each interval has
 * constant mean current. Only its below-bus share enters the two tail sums. */
static void add_interval(f19_meter *m, uint64_t a, uint64_t b,
                         uint64_t dq, uint64_t dt)
{
    uint64_t us = dt * 1000u;
    m->energy_pJ += nearest(dq * (a + b), 2);
    /* Split the quotient to avoid squaring the largest possible charge step. */
    m->i2_mA2ms += dq * (dq/dt) + nearest(dq * (dq%dt), dt);
    /* Guard for arbitrary +/-5 mV voltage error, using complete intervals.
     * For linear endpoint perturbations there is at most one crossing per step. */
    if (a <= BUS + ERROR_UV) {
        m->possible_tail_ms += (uint32_t)dt;
        m->possible_tail_pJ += nearest(dq * (a+b), 2);
        if (b >= BUS - ERROR_UV) ++m->possible_crossings;
    }
    if (b < BUS - ERROR_UV) {
        m->safe_tail_ms += (uint32_t)dt;
        m->safe_tail_pJ += nearest(dq * (a+b), 2);
    }
    if (a >= BUS) return;
    if (b >= BUS) {
        ++m->crossings;
        us = nearest(us * (BUS-a), b-a);
        dq = nearest(dq * (BUS-a), b-a);
        b = BUS;
    }
    m->tail_us += us;
    m->tail_pJ += nearest(dq * (a + b), 2);
    /* Exact mean of V(1-V/U) on a linear segment, via Simpson's rule.
     * Split the quotient before multiplying by dq for uint64_t safety. */
    const uint64_t num = a*(BUS-a) + b*(BUS-b) + (a+b)*(2*BUS-a-b);
    const uint64_t den = 6*BUS;
    m->moment_pJ += dq * (num/den) + nearest(dq * (num%den), den);
}

f19_status f19_push(f19_meter *m, int64_t q_ms, int64_t v_ms,
                    int64_t voltage_uV, int64_t signed_value)
{
    if (m->status != F19_OK) return m->status;
    if (m->samples >= m->expected) return m->status = F19_COUNT;
    if (q_ms != v_ms) return m->status = F19_SYNC;
    if (q_ms < 0 || q_ms > 86400000 || (m->samples && q_ms <= m->elapsed_ms))
        return m->status = F19_CLOCK;
    if (voltage_uV < (int64_t)m->end_uV - 20000 || voltage_uV > 5000000)
        return m->status = F19_VOLTAGE;
    if (signed_value < 0) return m->status = F19_SIGN;
    const uint32_t v = (uint32_t)voltage_uV;
    if (!m->samples) {
        if (q_ms || signed_value || v < 3050000u) return m->status = F19_ORIGIN;
        m->min_uV = v;
    } else {
        const uint64_t dt = (uint64_t)q_ms - m->elapsed_ms;
        const uint64_t value = (uint64_t)signed_value;
        uint64_t dq;
        if (dt > 60000u) return m->status = F19_GAP;
        if (m->mode == F19_I_MA) {
            if (value > MAX_I) return m->status = F19_CURRENT;
            dq = value * dt; /* mA ms = microampere seconds */
        } else {
            if (value < m->q_uAs) return m->status = F19_SIGN;
            dq = value - m->q_uAs;
            if (dq > MAX_I * dt) return m->status = F19_CURRENT;
        }
        if (m->q_uAs + dq > MAX_Q) return m->status = F19_CAPACITY;
        const uint32_t old = m->voltage_uV;
        add_interval(m, v < old ? v : old, v < old ? old : v, dq, dt);
        m->q_uAs += dq;
        if (v < m->min_uV) m->min_uV = v;
    }
    m->voltage_uV = v;
    m->elapsed_ms = (uint32_t)q_ms;
    ++m->samples;
    return F19_OK;
}

f19_status f19_finish(f19_meter *m, f19_report *out)
{
    *out = (f19_report){0};
    if (m->status != F19_OK) return m->status;
    if (m->samples != m->expected) return m->status = F19_COUNT;
    if (!m->q_uAs) return m->status = F19_EMPTY;
    if (m->voltage_uV > m->end_uV + 20000u) return m->status = F19_ENDPOINT;

    /* Per-step allowances in pJ. One rounded microampere-second split
     * contributes <= 0.5 * 3000000 pJ for either tail accumulator. */
    const uint64_t e_err = m->samples;
    const uint64_t t_err = e_err + UINT64_C(1500000) * m->crossings;
    const uint64_t el = sub0(m->energy_pJ, e_err) / UWH_PJ;
    const uint64_t eh = up(m->energy_pJ + e_err, UWH_PJ);
    const uint64_t tl = sub0(m->tail_pJ, t_err) / UWH_PJ;
    const uint64_t th = m->min_uV < BUS ? up(m->tail_pJ + t_err, UWH_PJ) : 0;
    const uint64_t ml = sub0(m->moment_pJ, t_err) / UWH_PJ;
    const uint64_t mh = th ? up(m->moment_pJ + t_err, UWH_PJ) : 0;
    /* Loss at 85% efficiency, bounded by chord and Jensen. All in microWh. */
    const uint64_t ll = (3*ml*BUS) / (17*BUS + 3*sub0(BUS, m->min_uV));
    const uint64_t lh = th ? up(3*mh*th, 17*th + 3*mh) : 0;
    out->loss_low_uWh = (uint32_t)ll;
    out->loss_high_uWh = (uint32_t)lh;
    out->series_low_uWh = (uint32_t)(98*sub0(el, lh)/100);
    out->series_high_uWh = (uint32_t)up(98*sub0(eh, ll), 100);
    out->boost_low_uWh = (uint32_t)(98*sub0(el, up(th, 20))/100);
    out->boost_high_uWh = (uint32_t)up(98*sub0(eh, tl/20), 100);
    /* Conservative extra load energy, before any differential overhead.
     * A +/-5 mV shift costs at most ERROR_UV * Q in each of M and safe T. */
    const uint64_t d = ERROR_UV * m->q_uAs;
    const uint64_t safe = sub0(m->safe_tail_pJ, e_err + d) / UWH_PJ;
    const uint64_t moment = up(m->moment_pJ + t_err + d, UWH_PJ);
    out->adv95_low_uWh = (int32_t)(98*(safe/20)/100) -
                          (int32_t)up(98*up(3*moment, 17), 100);
    /* z <= 0.35 even at the lowest admissible perturbed endpoint.
     * Then 3M/(17+3Z) >= 60M/361. */
    const uint64_t possible = up(m->possible_tail_pJ + e_err + d, UWH_PJ);
    const uint64_t m_min = sub0(m->moment_pJ, t_err + d) / UWH_PJ;
    out->adv95_high_uWh = (int32_t)up(98*up(possible, 20), 100) -
                           (int32_t)(98*((60*m_min)/361)/100);
    m->status = F19_CLOSED;
    return F19_OK;
}
