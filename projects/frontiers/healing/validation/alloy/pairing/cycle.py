"""Independent reading of Kitaba SI Fig. S21, native raster 115 on page 17."""
from math import pi
from pair import MASS, AREA, FOILS, KITABA
from compare import LOAD

# Approximate manual center rows at x=100+1222i/50. The first two points
# overlie the square efficiency marks. The last circles meet the right spine.
ROWS = {
    "Si": [215,230,324,332,333,343,350,351,357,365,
           369,371,372,380,379,384,385,388,390,392,
           394,396,396,395,400,402,407,408,408,408,
           409,416,418,419,421,420,420,421,421,427,
           430,434,433,432,432,429,433,437,440,444],
    "sulfide": [194,205,276,278,291,300,301,319,325,327,
                337,355,363,374,378,389,397,409,411,418,
                419,426,426,433,444,449,443,449,451,452,
                452,455,456,457,460,462,465,467,467,470,
                474,475,451,474,476,480,485,487,487,490],
    "FG": [136,133,241,246,241,242,251,251,262,257,
           279,267,265,268,280,284,286,291,293,296,
           301,299,300,306,314,318,321,326,333,337,
           340,343,346,350,356,362,368,372,375,377,
           381,381,384,387,390,394,392,394,399,403],
}


def points():
    yield "negative cycle x_px y_px Q_mAh_cm2"
    for k,ys in ROWS.items():
        for i,y in enumerate(ys,1):
            yield k,i,round(100+1222*i/50),y,4*(511-y)/493


def verify(im):
    im = im.convert("RGB")
    if im.size != (1430,616):
        raise ValueError("Check SI object 115")
    for name,i,x,y,_ in list(points())[1:]:
        hits = []
        for u in range(x-10,x+11):
            for v in range(y-10,y+11):
                if not (6.5**2 <= (u-x)**2+(v-y)**2 <= 10**2):
                    continue
                r,g,b = im.getpixel((u,v))
                color = {"Si":max(r,g,b)<160, "FG":b-max(r,g)>45,
                         "sulfide":r-max(g,b)>45}[name]
                if color:
                    hits.append((u,v))
        if len(hits) < 8:
            raise ValueError((name,i,x,y,len(hits)))


def area():
    # Mass in mg per cm² on actual test diameter. Stress common inert mass.
    p = LOAD/.75
    pellet = 100/(pi/4)
    return {"no_separator_or_metal":{k:p+MASS[k] for k in KITABA},
            "test_pellet":{k:p+MASS[k]+pellet for k in KITABA},
            "thin_projection":{k:p+FOILS+AREA*(3.28+MASS[k]) for k in KITABA}}


def cycles():
    yield ("negative start end Q_sum_mAh_cm2 capacity_last_over_first "
           "Q_sum_min Q_sum_max assumed_vertical_error_px")
    for err in (0,2,4):
        for k,rows in ROWS.items():
            for start in (1,3):
                qs = [4*(511-y)/493 for y in rows[start-1:]]
                total = sum(qs)
                d = len(qs)*4*err/493
                yield k,start,50,total,qs[-1]/qs[0],total-d,total+d,err


def duty():
    yield ("start end competitor error_px mass_case mass_FG_mg_cm2 mass_other_mg_cm2 "
           "FG_low_mAh_cm2 other_high_mAh_cm2 required_FG_to_other_mean_V_ratio "
           "guaranteed_energy_ratio_at_2p4_to_4p2")
    for start in (1,3):
        for end in range(start,51):
            for k in ("sulfide","Si"):
                for err in (0,2,4,5):
                    def amount(name,dy):
                        return sum(4*(511-y-dy)/493 for y in ROWS[name][start-1:end])
                    q,other = amount("FG",err),amount(k,-err)
                    for label,m in area().items():
                        req = (other/m[k])/(q/m["FG"])
                        yield start,end,k,err,label,m["FG"],m[k],q,other,req,2.4/4.2/req


# Second reading, main article Fig. 7b. The upper half of each marker is filled.
# Vertical axis calibrated from ticks 0 and 160. Do not pool the two plots.
FIG7 = {
    "Si": [169,180,247,253,253,260,266,267,271,277,
           281,282,282,287,288,291,291,294,296,297,
           298,299,299,302,305,307,308,309,309,309,
           309,314,315,316,317,317,317,318,318,322,
           324,326,326,325,325,324,326,329,331,334],
    "sulfide": [154,163,213,214,224,230,231,243,248,250,
                256,270,275,283,286,295,301,309,311,315,
                316,321,321,326,334,338,334,338,339,340,
                340,342,343,344,345,347,349,350,351,353,
                355,355,338,355,357,361,364,365,366,367],
    "FG": [110,109,187,190,187,187,194,194,202,199,
           214,206,205,207,215,218,220,223,225,227,
           230,229,230,234,239,243,245,249,253,257,
           260,262,264,266,270,275,279,281,284,286,
           289,289,291,293,295,298,297,298,301,305],
}


def counterparts():
    yield ("negative cycle x7 y7 Q7_mAh_g inferred_Q7_mAh_cm2 Q21_mAh_cm2 "
           "difference_mAh_cm2")
    for k,i,_,_,q in list(points())[1:]:
        y = FIG7[k][i-1]
        reading = (383-y)*160/(383-55)
        other = reading*LOAD/1000
        yield k,i,round(522+1127*i/50),y,reading,other,q,other-q


def verify_main(im):
    if im.size != (1747,921):
        raise ValueError("Check main object 593")
    im = im.convert("RGB")
    for name,i,x,y,*_ in list(counterparts())[1:]:
        count = 0
        for u in range(x-7,x+8):
            for v in range(y-7,y+8):
                r,g,b = im.getpixel((u,v))
                hit = {"Si":max(r,g,b)<165, "FG":b-max(r,g)>45,
                       "sulfide":r-max(g,b)>45}[name]
                count += hit
        if count < 10:
            raise ValueError((name,i,x,y,count))


def thresholds():
    yield ("start competitor mass_basis prefix_first_above_1_at_4px "
           "suffix_above_1_from_4px end_ratio_at_4px max_extra_mass_FG_mg_cm2 "
           "symmetric_mass_error_relative max_total_vertical_error_px")
    for start in (1,3):
        for k in ("sulfide","Si"):
            for label,m in area().items():
                def total(name,end):
                    return sum(511-y for y in ROWS[name][start-1:end])
                a,b = 2.4/m["FG"],4.2/m[k]
                def bound(end):
                    d = 4*(end-start+1)
                    return (total("FG",end)-d)*a/((total(k,end)+d)*b)
                all_pass = [j for j in range(start,51) if bound(j)>1]
                sustained = max([start-1]+[j for j in range(start,51) if bound(j)<=1])+1
                r = bound(50)
                e = (a*total("FG",50)-b*total(k,50))/((a+b)*(51-start))
                yield (start,k,label,min(all_pass,default=None),sustained if sustained<=50 else None,
                       r,(r-1)*m["FG"],(r-1)/(r+1),e)


def lifetime():
    yield ("negative through_cycle denominator nominal_mass_mg_cm2 "
           "relative_mass_reduction cumulative_Q_high_mAh_cm2 mean_Wh_kg_upper "
           "maximum_allowable_total_mass_for_300_mg_cm2")
    for k,rows in ROWS.items():
        weights = {"oxide_and_Si": LOAD+MASS["Si"],
                   **{label:m[k] for label,m in area().items()}}
        for i in (1,3,10,20,30,40,50):
            for label,m in weights.items():
                for e in (0.,.05):
                    charge = 4*sum((511-y)+5 for y in rows[:i])/493
                    credit = 1000*4.2*charge/i
                    yield k,i,label,m,e,charge,credit/(m*(1-e)),credit/300
