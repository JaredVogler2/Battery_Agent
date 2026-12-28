def voltage_box(curve):
    """Exact mean-voltage extremes under independent display-rounding boxes.

    q in 0.01 mAh/g, v in 0.0001 V, the first q fixed at zero.
    Use half a capacity tick and half a voltage tick as integer units.
    """
    q,v = curve
    # m[i] is the midpoint voltage over interval i in half-ticks.
    m = [a+b for a,b in pairwise(v)]
    total = sum(2*(b-a)*s for (a,b),s in zip(pairwise(q),m,strict=True))
    lo = hi = total
    i = 1
    while i<len(q):
        k = i+1
        while k<len(q) and q[k]==q[i]:
            k += 1
        bottom = 0 if not q[i] else -1
        # Within each equal-q block an extreme sequence has a lower prefix
        # and an upper suffix. Raising the suffix inserts a step at the cut.
        baseline = bottom*m[i-1]
        if k==len(q):
            # The final capacity also appears in the denominator. Either
            # the entire block is low, or the final point is high.
            L = min((lo+baseline)/(2*q[-1]+bottom),
                    (lo+baseline+(1-bottom)*min(m[i-1:]))/(2*q[-1]+1))
            U = max((hi+baseline)/(2*q[-1]+bottom),
                    (hi+baseline+(1-bottom)*max(m[i-1:]))/(2*q[-1]+1))
            return (L-1)/20000,(U+1)/20000
        baseline -= m[k-1]
        lo += baseline+(1-bottom)*min(m[i-1:k])
        hi += baseline+(1-bottom)*max(m[i-1:k])
        i = k
    raise ValueError('empty discharge')


def compatibility(boxes,anchors=ANCHORS):
    """Joint feasibility with one uncertain value per shared checkpoint."""
    feasible = {k:list(boxes[k]) for k in anchors}
    possible = forced = 0
    for a,b in pairwise(anchors):
        if boxes[a][0]<=boxes[b][1]:
            raise ValueError('this test requires separated, decreasing anchors')
        for n in range(a+1,b):
            l,u = boxes[n]
            feasible[a][0] = max(feasible[a][0],l)
            feasible[b][1] = min(feasible[b][1],u)
            possible += int(u>boxes[a][0] or l<boxes[b][1])
            forced += int(l>boxes[a][1] or u<boxes[b][0])
    slack,k = min((u-l,k) for k,(l,u) in feasible.items())
    return dict(individually_possible=possible,individually_forced=forced,
                joint_feasible=slack>=0,limiting_k=k,min_slack_mV=1000*slack)


def rounding(records):
    out = []
    for j,arm in enumerate(records):
        avg = {k:r['mean_voltage']/r['q'] for k,r in arm.items()}
        displays = {k:(v-.000005,v+.000005) for k,v in avg.items()}
        curves = {k:voltage_box(r['curve']) for k,r in arm.items()}
        for source,boxes in [('profiles',curves),('average',displays)]:
            out.append(dict(arm=ARMS[j],source=source,**compatibility(boxes)))
    return out


