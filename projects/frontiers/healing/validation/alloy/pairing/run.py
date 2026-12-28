"""Deterministic tables. Python standard library. Run with --write to update."""
import argparse
from cycle import points, counterparts, cycles, duty, thresholds, lifetime
import csv
from dataclasses import asdict, replace
from io import StringIO
from itertools import product
from math import floor

from pair import HERE, BASE, KITABA, AREA, MASS, Model, raw, shape, tab_offset
from limits import Recurring, inversion, required, support, EXTRA
from compare import LOAD, tests, transfer
from materials import loadings, matched
from blend import certificate, optimistic

COLUMNS = " ".join(asdict(Model("Si").run(BASE)))
NAMES = "negative sheet cutoff added_drop"
EXPERIMENT = Model("sulfide", delta_pos=tab_offset())


def profiles():
    yield ("source axis start_V end_V return mean_V area max_width_V "
           "unsmoothed_area max_charge_if_supplied")
    curves, charges = raw()
    for key,c in curves.items():
        n = key in MASS
        fit = shape(key) if n else c
        width = (max(a-b for a,b in zip(shape(key,"upper").y,shape(key,"lower").y))
                 if n else 0.)
        yield (key, "mAh_cm2" if n else "mAh_g", fit.y[0],fit.y[-1],c.total,
               fit.integral[-1]/fit.total, fit.integral[-1], width, c.integral[-1],
               charges.get(key))


def allocation():
    yield "negative O2_case loading " + COLUMNS
    for c in KITABA:
        for name,dv in [("digitized",0.),("shifted",tab_offset())]:
            t = Model(c,delta_pos=dv)
            for m in (6.,BASE,20.,22.,LOAD,25.,30.,t.max_loading):
                yield c,name,m,*asdict(t.run(m)).values()


def optimized():
    yield NAMES + " feasible_loading " + COLUMNS + " upper_Wh_kg evaluations"
    for c,s,v,d in product(KITABA,(3.28,7.9),(2.,2.4,3.),(0.,.10)):
        t = Model(c,sheet=s,cutoff=v,added_drop=d,delta_pos=tab_offset())
        m,r,ub,n = t.optimize(.02)
        yield c,s,v,d,m,*asdict(r).values(),ub,n


def perturb():
    yield ("negative mode loading charge_positive_mAh_g O2_case neg_scale neg_offset_V "
           "added_V_loss " + COLUMNS)
    for key in KITABA:
        for m in (BASE,LOAD):
            for a,mode,style,dv,scale,slope,drop in [
                (0,"middle","shifted",tab_offset(),1,0,0),
                (150,"upper","shifted",tab_offset(),.98,.025,0),
                (154,"lower","digitized",0,1.02,-.025,0),
                (0,"middle","shifted",tab_offset(),.9,.05,.1),
                (0,"middle","shifted",tab_offset(),.8,0,0)]:
                t = Model(key,unit_input=a,mode=mode,delta_pos=dv,stretch=scale,
                          delta_neg=slope,added_drop=drop)
                yield key,mode,m,t.input,style,scale,slope,drop,*asdict(t.run(m)).values()


def ceilings():
    yield ("cycles later_input_factor added_drop_V at_22p93_Wh_kg "
           "feasible_loading preload charge average_return Wh_kg upper_Wh_kg evaluations")
    for n,k,d in product((1,5,10,100,0),(1.,1.05,1.10),(0.,.10)):
        t = Recurring("sulfide",delta_pos=tab_offset(),cycles=n,multiple=k,added_drop=d)
        m,r,ub,count = t.optimize(.02)
        yield (n,k,d,t.run(LOAD).Wh_kg,m,r.preload_mAh,r.charge_mAh,r.return_mAh,
               r.Wh_kg,ub,count)


def service():
    yield ("positive_loading hardware cutoff_V goal dose input one_off_limit min_mean_output "
           "min_input_factor_in_limit min_factor_later_99 max_cycles_at_first_input "
           "max_constant_V_loss min_neg_scale")
    for m,h,c,g in product((BASE,22.,LOAD,25.,30.),(.1,.15),(2.,2.4,3.),(270.,300.)):
        t = replace(EXPERIMENT,hardware=h,cutoff=c)
        r = t.run(m)
        q = required(t,m,g)
        lift = min(EXTRA*m/1000,r.preload_mAh)
        stop = None
        if q is not None:
            gap = q-r.charge_mAh
            stop = floor(lift/gap) if gap>0 else "unlimited_by_stock"
        yield (m,h,c,g,r.preload_mAh,r.charge_mAh,lift,q,
               q/r.charge_mAh if q else None, (100*q-lift-r.charge_mAh)/(99*r.charge_mAh) if q else None,
               stop,inversion(t,m,g,"loss"),inversion(t,m,g,"scale"))


def converter():
    yield ("loading goal threshold_V tail_efficiency direct_mWh_cm2 tail_mWh_cm2 "
           "spare_system_mg_cm2 min_tail_eff_if_massless")
    for m,g,c,e in product((BASE,LOAD,30.),(270.,300.),(2.4,3.),(.9,.95,1.)):
        yield m,g,c,e,*support(EXPERIMENT,m,g,c,e)


OUTPUTS = [profiles,allocation,optimized,perturb,ceilings,service,converter,
           tests,transfer,matched,loadings,certificate,optimistic,points,counterparts,cycles,duty,thresholds,lifetime]


def csv_data(source):
    buf = StringIO()
    out = csv.writer(buf,lineterminator="\n")
    rows = source()
    fields = next(rows).split()
    out.writerow(fields)
    for row in rows:
        if len(fields) != len(row):
            raise ValueError(row)
        out.writerow([f"{v:.8f}" if isinstance(v,float) else v for v in row])
    return buf.getvalue()


def run(write=False):
    for source in OUTPUTS:
        path = HERE / (source.__name__ + ".csv")
        s = csv_data(source)
        if write:
            path.write_text(s)
        elif path.read_text() != s:
            raise ValueError("Recompute " + path.name)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--write",action="store_true")
    run(ap.parse_args().write)
    print("Verified",len(OUTPUTS),"pairing tables.")
