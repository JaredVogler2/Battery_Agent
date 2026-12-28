"""Read printed discharge traces. No pixel data or reconstructed traces exported."""
from struct import unpack_from

from quadrature import integral


def controls(emf):
    """Wang S9. Read eight EMR_POLYLINE16 records and the tick-mark scales."""
    paths = []
    i = 0
    while i < len(emf):
        tag, size = unpack_from("<II", emf, i)
        if size < 8 or i+size > len(emf):
            raise ValueError("bad graphics record")
        if tag == 87:
            n = unpack_from("<I", emf, i + 24)[0]
            if n > 2:
                if n*4+28 != size:
                    raise ValueError("bad path")
                paths.append([unpack_from("<hh", emf, i+28+4*k) for k in range(n)])
        i += size
    if len(paths) != 8:
        raise ValueError("wrong curve count")
    for j, c in enumerate((.1, .2, .5, 1.)):
        ch, out = paths[2*j:2*j+2]
        factor = 1 if j == 0 else 2
        if not (ch[0][0] == out[0][0] == 3632*factor):
            raise ValueError("bad x origin")
        # 0,200 mAh/g at 3632,21832. 2.5,4.0 V at 11532,3028.
        q = lambda x: (x/factor-3632) * 200/18200
        v = lambda y: 4.-(y/factor-3028) * 1.5/8504
        if abs(v(out[-1][1])-2.4) > .007 or abs(v(ch[-1][1])-4.2) > .005:
            raise ValueError("unexpected cutoff")
        coords = [(q(x), v(y)) for x, y in out[:-1]] + [(q(out[-1][0]), 2.4)]
        yield ("Wang_S9", "Si", c, "C", q(ch[-1][0]), coords, 2.4, 4.2, .5, .005)


def rows(image, y, start, stop, color):
    """Consecutive non-white pixel clusters in a horizontal scan."""
    import numpy as np
    line = image[y, start:stop]
    mask = line.min(axis=1) < 169
    if color:
        mask = (np.ptp(line, axis=1) >= 15) & (line.min(axis=1) < 224)
    x = np.flatnonzero(mask) + start
    return [float(g.mean()) for g in np.split(x, np.where(np.diff(x) > (3 if color else 2))[0]+1)
            if len(g)]


def scan(image, start, stop, y0, y1, n, color):
    # Below the charge/discharge intersections the n discharges on
    # the right are all separated, in order of decreasing current.
    traces = [[] for _ in range(n)]
    for y in range(y0, y1+1):
        x = rows(image, y, start, stop, color)
        if len(x) == n:
            for trace, u in zip(traces, x[-n:]):
                trace.append((u, y))
    if any(len(t)<.9*(y1-y0) for t in traces):
        raise ValueError("sparse branch")
    return traces


def raster(image, label, anode, rate, unit, x0, xspan, qspan, y4, y25, cutoff,
           vmax, xend, qcharge, top, lower):
    """Top coordinates are interpreted landmarks where curves cross.

    The bottom part, usually >100 rows, is resolved directly by scan.
    dx allows 3 pixels on x, one at zero and 2 on calibrated span.
    dv allows 3 pixels plus origin and scale error.
    """
    q = lambda u: (u-x0)*qspan/xspan
    v = lambda y: 4. - (y-y4)*1.5/(y25-y4)
    if label != "Wang_S8":
        # Check the interpreted landmarks, including both terminal widths.
        # This cannot certify the choice of trace where colors intersect.
        import numpy as np
        end = lambda x,y: (x,round(y4+(4-y)*(y25-y4)/1.5))
        for x,y in top + [end(xend,cutoff),end(qcharge,vmax)]:
            x = int(round(x))
            box = image[y-2:y+3,x-2:x+3]
            if label.startswith("Ji"):
                valid = ((np.ptp(box,axis=2)>15)&(box.min(axis=2)<224)).any()
            else:
                valid = (box.min(axis=2)<177).any()
            if not valid:
                raise ValueError(f"landmark not supported by source {label}, {rate}, {x}, {y}")
    pts = [(q(u), v(y)) for u, y in top+lower if cutoff < v(y) <= vmax]
    pts.append((q(xend), cutoff))
    dx = (4*qspan+2*q(xend))/(xspan-2)
    dv = (4*1.5+2*max(4-cutoff, vmax-4))/(y25-y4-2)
    return label, anode, rate, unit, q(qcharge), pts, cutoff, vmax, dx, dv


def wang(image):
    # Fig. 5a. Legend and inset are left of both lower branches from row 320.
    top = [[(106,109), (115,125), (143,145), (177,165), (209,185), (242,205)],
           [(105,100), (118,115), (149,135), (183,155), (221,175), (268,195), (293,210)]]
    curves = scan(image, 238, 507, 215, 300, 2, False)
    tails = scan(image, 321, 507, 301, 417, 2, False)
    for i, name in enumerate(["Si", "treated"]):
        yield raster(image, "Wang_5a", name, .1, "C", 103, 525, 250, 121, 402.5, 2.4, 4.2,
                     [479, 486][i], [592, 570][i], top[i], curves[i]+tails[i])
    # Fig. 5f. The first two rows of each branch near zero are not
    # separately resolvable. Use landmarks until crossings end.
    rate_top = [
        [(53,151), (67,178), (87,197), (107,216)],
        [(53,130), (66,150), (84,170), (110,190), (144,210)],
        [(53,110), (64,130), (88,150), (122,170), (170,190), (198,210)],
        [(53,100), (64,120), (92,140), (124,160), (168,180), (214,200), (238,210)]]
    traces = scan(image[995:1500, 760:1340], 103, 500, 231, 374, 4, False)
    for i, rate in enumerate((1., .5, .2, .1)):
        yield raster(image[995:1500,760:1340], "Wang_5f", "treated", rate, "C", 52, 512, 200, 117.5, 359, 2.4, 4.2,
                     [300, 363, 433, 480][i], [300, 364, 435, 480][i], rate_top[i], traces[i])


def ji(image):
    # Ji et al. Fig. 6E/F. Colors alone are unreliable near the origin
    # where curves cross. Factual landmarks guide that short portion.
    p = image[770:1290, 810:1940]
    lower = scan(p, 109, 517, 210, 388, 7, True)
    front = [
        [(88, 165), (96, 182), (111, 202)],
        [(88, 155), (96, 172), (121, 200)],
        [(88, 149), (96, 160), (116, 181), (132, 200)],
        [(88, 141), (96, 155), (119, 170), (150, 200)],
        [(88, 136), (102, 153), (121, 168), (177, 200)],
        [(88, 132), (110, 155), (143, 174), (206, 200)],
        [(88, 128), (110, 151), (141, 170), (233, 200)]]
    # Label order left to right at the discharge endpoints.
    for i, current in enumerate((16.8, 12.6, 8.4, 4.2, 2.1, .84, .42)):
        yield raster(p, "Ji_6E", "nitride_C", current, "mA_cm2", 86, 429, 150, 136, 409,
                     2.6, 4.1, lower[i][-1][0], [314, 373, 410, 438, 464, 487, 513][i],
                     front[i], lower[i])
    lower = scan(p, 690, 1082, 194, 388, 3, True)
    front = [[(633, 135), (650, 161), (674, 180)],
             [(633, 132), (651, 156), (685, 179)],
             [(633, 128), (651, 152), (676, 170), (721, 190)]]
    for i, current in enumerate((1.2, .6, .3)):
        yield raster(p, "Ji_6F", "nitride_C", current, "mA_cm2", 631, 458, 150, 135, 409,
                     2.6, 4.1, lower[i][-1][0], [992, 1008, 1032][i], front[i], lower[i])



def activation_profiles(image):
    """Black first-cycle traces in S8. Ignore overprinted or ambiguous rows."""
    import numpy as np
    r, g, b = image.transpose(2, 0, 1)
    grey = (abs(r-g) < 9) & (abs(g-b) < 9) & (r < 170)
    for name, x0, y4, y25, qin, qout, windows in [
            ("Si", 122, 65, 209, 546, 448, [(58, 102, 122, 237), (108, 218, 237, 463)]),
            ("treated", 756.5, 94, 323, 1162, 1089.5,
             [(77, 148, 757, 882), (152, 220, 884, 1078), (220, 338, 1058, 1101)])]:
        knots = []
        for ya, yb, xa, xb in windows:
            for y in range(ya, yb):
                x = np.flatnonzero(grey[y, xa:xb])+xa
                if len(x) and x[-1]-x[0] < 16:
                    knots.append((float(np.median(x)), y))
        yield raster(image, "Wang_S8", name, .05, "C", x0, 455, 250, y4, y25,
                     2.4, 4.2, qout, qin, [], knots)

def profiles(fig5, fig6, emf, s8):
    yield ("source", "anode", "rate", "unit", "knots", "in_mAh_g", "out_mAh_g",
           "dq_mAh_g", "dv_V", "mean_V", "Wh_kg_CAM", "low_Wh_kg_CAM", "high_Wh_kg_CAM")
    for group in [activation_profiles(s8), wang(fig5), controls(emf), ji(fig6)]:
        for label, name, rate, unit, qin, pts, floor, top, dx, dv in group:
            try:
                mid, low, high = integral(pts, floor, top, dx, dv)
            except ValueError as exc:
                raise ValueError((label, rate, name)) from exc
            qout = pts[-1][0]
            yield (label, name, rate, unit, len(pts), qin, qout, dx, dv, mid/qout, mid, low, high)
