"""F16 anonymous retrospective readout on archived charge and discharge legs.

No classifier training or reference selection here. Provide the documented
first ordinary reference from that cell. No hardware or safety functions.
"""
from replay import features
from taper import observables
from validation import metrics


def readout(charge,discharge,ordinary_charge,ordinary_discharge,nominal_Ah):
    """Each phase consists of NumPy vectors of time s, signed current A,
    capacity counter Ah and voltage V, as returned by replay.phases.
    Returns None on failure of the two final voltage checks. This voltage
    check alone cannot establish applicability to a different protocol.
    """
    if nominal_Ah not in (2.4,2.7):
        raise ValueError('unsupported nominal capacity')
    scale=nominal_Ah/2.7
    r,clock=features(charge,discharge,scale)
    if not r['end_ok']:
        return None
    base,first=features(ordinary_charge,ordinary_discharge,scale)
    if first is None or clock is None:
        raise ValueError('no taper comparison')
    r.update(observables(first,clock))
    # Return only the main measurements. The original thresholds are
    # descriptive comparisons and do not define any operational trigger.
    m=metrics(r,base)
    return {k:m[k] for k in ('balance','time','loss','loss_delta','taper','combined')}
