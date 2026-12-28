"""A local charge-balance test for the discharge points in Marie et al., Fig. 2."""
import csv
from fractions import Fraction as Q
from io import StringIO
import sys

from extract import ROOT, NODES

SHARE = {2: Q(".55"), 100: Q(".34")}
QUARTERS = (Q(1, 4),)*4


def read(cycle):
    with (ROOT/"coordinates.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if int(r["cycle"]) == cycle]
    if [r["state"] for r in rows] != list(NODES):
        raise ValueError("discharge order")
    def col(name):
        return [Q(r[name]) for r in rows]
    z, top = col("zero_y"), col("two_hundred_y")
    if len(set(z)) != 1 or len(set(top)) != 1 or z[0] <= top[0]:
        raise ValueError("axis")
    scale = 200/(z[0]-top[0])
    y = col("marker_y")
    centers = tuple(scale*(z[0]-v) for v in y)
    up = tuple(scale*(a-b) for a, b in zip(y, col("cap_top_y")))
    down = tuple(scale*(a-b) for a, b in zip(col("cap_bottom_y"), y))
    x = col("capacity_x")
    widths = tuple((a-b)/(x[0]-x[-1]) for a,b in zip(x,x[1:]))
    if min(*widths,*up,*down) <= 0:
        raise ValueError("geometry")
    return centers, up, down, widths


def allocation(values, share):
    if not 0 < share < 1 or values[0] <= values[-1]:
        raise ValueError("invalid calibration")
    return tuple(share*(a-b)/(values[0]-values[-1]) for a,b in zip(values,values[1:]))


def fit(values, up, down, share, widths, fixed=False):
    """Exact certificate for these particular data, not a generic optimizer.

    The QD to HD constraint supplies a lower bound. Return only when a
    matching witness satisfies all four intervals and all marker boxes.
    """
    if sum(widths) != 1 or min(widths) <= 0:
        raise ValueError("invalid charge intervals")
    f, w = share, widths[1]
    excess = f*(values[1]-values[2])-w*(values[0]-values[-1])
    step = [0 if fixed else up[0], -down[1], up[2], 0, 0 if fixed else -down[4]]
    leverage = f*(step[2]-step[1])+w*(step[0]-step[4])
    k = max(0*excess, excess/leverage)
    adjusted = [a+k*b for a,b in zip(values,step)]
    # Keep the last two intervals nonnegative.
    adjusted[3] = max(adjusted[4], min(adjusted[3],adjusted[2]))
    for a,b,u,d in zip(values,adjusted,up,down,strict=True):
        if b < 0 or not a-k*d <= b <= a+k*u:
            raise ArithmeticError("box witness fails")
    assigned = allocation(adjusted, share)
    if any(not 0 <= a <= b for a,b in zip(assigned,widths,strict=True)):
        raise ArithmeticError("interval witness fails")
    return k, adjusted


def rows():
    for cycle,f in SHARE.items():
        y,up,down,x = read(cycle)
        assigned = allocation(y,f)
        for i,(a,b) in enumerate(zip(NODES,NODES[1:])):
            yield "intervals", dict(cycle=cycle, segment=a+"-"+b, signal_start=y[i],
              signal_end=y[i+1], swing_fraction=assigned[i]/f, oxygen_fraction=assigned[i],
              width_from_plot=x[i], other_nominal=QUARTERS[i]-assigned[i],
              other_from_plot=x[i]-assigned[i])
        for label, widths in [("quarters",QUARTERS),("plotted_x",x)]:
            for share in (f-Q(".005"), f, f+Q(".005")):
                for fixed in (False, True):
                    k,values = fit(y,up,down,share,widths,fixed)
                    yield "bounds", dict(cycle=cycle, intervals=label, oxygen_share=share,
                        endpoints="fixed" if fixed else "free", min_bar_factor=k,
                        max_share_QD_HD_only=widths[1]*f/assigned[1],
                        **dict(zip(NODES,values,strict=True)))
        for label,delta in (("exact", Q(0)), ("coordinate_perturbation",Q(".5"))):
            # Alter each center by at most delta intensity units. Use
            # a lower-end rounded share and the wider of the two windows.
            candidate = (y[0]+delta, y[1]-delta, y[2]+delta,y[3],y[4]-delta)
            f_low = f-Q(".005")
            w = max(x[1],QUARTERS[1])
            lower = allocation(candidate,f_low)[1]
            yield "sensitivity",dict(cycle=cycle,scenario=label,delta_au=delta,
                  share=f_low, width=w, oxygen_lower=lower, excess_lower=lower-w)

    # Sufficient precision for the single QD-HD upper-limit test.
    # Hold centers fixed and reduce selected error-bar spans by factor r.
    y,up,down,x = read(100)
    for case,f,w in [("nominal",Q(".34"),Q(".25")),
                     ("wider_lower_share",Q(".335"),x[1])]:
        margin = f*(y[1]-y[2])-w*(y[0]-y[4])
        for model in ("fixed_total_share", "fixed_conversion"):
            # If gain is fixed independently, endpoints no longer set the
            # conversion. The total oxygen share can then vary with them.
            weight = w if model=="fixed_total_share" else Q(0)
            leverage = [weight*up[0], f*down[1], f*up[2], Q(0), weight*down[4]]
            for idx in [(0,), (1,), (2,), (4,), (0,1), (0,2), (0,4), (1,2), (1,4), (2,4), (0,1,2,4)]:
                variable = sum(leverage[i] for i in idx)
                if not variable:
                    continue
                fixed = sum(leverage)-variable
                yield "precision",dict(case=case, calibration=model, remeasure="+".join(NODES[j] for j in idx),
                     margin_au=margin, unchanged_au=fixed, reducible_au=variable,
                     critical_scale=(margin-fixed)/variable,
                     lower_margin_at_quarter_scale_au=margin-fixed-variable/4)



def tables():
    output = {}
    for table,record in rows():
        if table not in output:
            stream = StringIO()
            writer = csv.DictWriter(stream,list(record),lineterminator="\n")
            writer.writeheader()
            output[table] = stream,writer
        output[table][1].writerow({k:f"{float(v):.9f}" if isinstance(v,Q) else v
                                  for k,v in record.items()})
    return {name:stream.getvalue() for name,(stream,_) in output.items()}


def verify(write=False):
    for name,text in tables().items():
        path = ROOT/(name+".csv")
        if write:
            path.write_text(text)
        if text != path.read_text():
            raise ValueError("stale table "+name)
        print("Checked",len(text.splitlines())-1,name,"rows")


if __name__=="__main__":
    verify("--write" in sys.argv)
