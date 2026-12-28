"""Optional diagnostics on the archived Zhao workbooks, with no data downloads."""
import io
from statistics import mean
from balance import elapsed


def raster_audit(pdf, q, ce):
    import fitz
    import numpy as np
    from PIL import Image
    d = fitz.open(pdf)
    image = d[33].get_images()[0]
    arr = np.array(Image.open(io.BytesIO(d.extract_image(image[0])['image'])).convert('RGB'))
    assert arr.shape == (871,1102,3)
    black = arr.max(axis=2) < 72
    red = (arr[:,:,0]>165) & (arr[:,:,1]<90) & (arr[:,:,2]<90)
    # Does ink of the correct color fall within three pixels of the expected center?
    def hits(mask, x, y):
        return sum(bool(mask[round(b)-3:round(b)+4, round(a)-3:round(a)+4].any())
                   for a,b in zip(x,y))
    ans = []
    for panel, origin, scale, data in [('q',115, (802-466)/600, q),
                                       ('ce',680, (802-496)/100, ce)]:
        for k, ink in enumerate((red, black)):
            # Omit cycle one (overlap) and cycle two (one value clipped).
            xx = [origin+(524-115)*i/50 for i in range(3,51)]
            yy = [802-scale*v for v in data[k][2:50]]
            other = [802-scale*v for v in data[1-k][2:50]]
            ans.append(dict(panel=panel, arm=k, expected=hits(ink,xx,yy),
                            swapped=hits(ink,xx,other), tested=len(xx)))
    return ans


def matched(sheet, pdf):
    rows = list(sheet.values)[2:]
    def channel(i, n):
        data = rows[:n]
        assert all(int(r[i])==k+1 for k,r in enumerate(data))
        return [float(r[i+1]) for r in data]
    q = [channel(i,50) for i in (0,2,4,6)]
    assert q[2] == q[3]
    ce = [channel(i,n) for i,n in zip((10,12,14,16),(500,400,501,197))]
    offsets = [round(a-b,6) for a,b in zip(ce[0],ce[2])]
    assert set(offsets) == {0,21,30,40,60}
    clocks = []
    for k,arm in enumerate(('BP','foil')):
        for alignment in [0,1]:
            for rate in (25,50,100):
                for idle in ((0.,.5) if rate==50 else (0.,)):
                    for hours in (200,400,1e6):
                        limits = elapsed(q[k], [s/100 for s in ce[k][:50]], rate,
                                         alignment, hours, idle)
                        clocks.append(dict(arm=arm, alignment=alignment,
                                           charge_rate=rate, idle=idle,
                                           horizon=hours if hours<1e6 else 0, **limits))
    return dict(ink=raster_audit(pdf,q,ce), timings=clocks, offsets={
        str(x):offsets.count(x) for x in sorted(set(offsets))},
        s33_capacity=[sum(v) for v in q], ce_columns=[len(v) for v in ce])


def substrate(sheet):
    import numpy as np
    rows = np.asarray(list(sheet.iter_rows(min_row=4, max_col=19, values_only=True)),
                      dtype=float)
    result = []
    for name, time_col, ce_col in [('F-BP',1,5), ('Cu',17,9), ('BP-Cu',None,7)]:
        ce = rows[:40,ce_col]
        assert np.array_equal(rows[:40,ce_col-1],np.arange(1,41))
        if time_col:
            x,y = rows[:,time_col:time_col+2].T
            ok = np.isfinite(x) & np.isfinite(y)
            x,y = x[ok],y[ok]
            assert min(np.diff(x)) >= 0 and max(np.diff(x)) < .00101
            edges = 1+np.flatnonzero(np.diff(y<0))
            long = (y[edges[:-1]]<0) & (np.diff(x[edges])>.5)
            start, end = x[edges[:-1][long]], x[edges[1:][long]]
            assert len(start)>40
            proxy = 100*(start[1:41]-end[:40])/(end[:40]-start[:40])
        for i,j in [(0,5),(5,37),(37,40),(5,40),(0,40)]:
            s = ce[i:j]
            row = dict(arm=name, first=i+1, last=j, mean=float(np.mean(s)),
                       minimum=float(np.min(s)), maximum=float(np.max(s)),
                       loss=float(.5*sum(1-s/100)))
            if time_col:
                ratio = proxy[i:j]
                row.update(proxy=float(np.mean(ratio)),
                           max_gap=float(max(abs(ratio-s))),
                           outside_1=int(np.sum(abs(ratio-s)>1)),
                           proxy_loss=float(.5*sum(1-ratio/100)))
            result.append(row)
    return result
