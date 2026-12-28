"""Two synthetic 16-cell duty traces with byte-identical F19 C meter summaries."""
from tempfile import TemporaryDirectory
from pathlib import Path
import sys
from bench import HERE, classify, integrated, select

sys.path.insert(0, str(HERE.parent / "instrument"))
import replay


def traces():
    # 10 s / 0.0325 Ah per frame. Shared ramps plus 160 plateau intervals.
    for name, weights in [("A", (1, 0, 3, 0)), ("B", (0, 3, 0, 1))]:
        vs = [49.]
        for v, k in zip((34.34, 34.14, 33.94, 33.74), weights):
            vs.extend([v]*(1+40*k))
        vs.append(32.)
        frames = [(10000*j, 10000*j, round(v*1e6/16), 117000000*j) for j,v in enumerate(vs)]
        yield name, frames, [(q/3.6e9, 16*uv/1e6) for _, _, uv, q in frames]


def demonstrate():
    prev = None
    with TemporaryDirectory() as temp:
        program = replay.build(Path(temp))
        for name, frames, trace in traces():
            status, fields = replay.transmit(program, frames)
            if status != "ok" or (prev is not None and fields != prev):
                raise ValueError("the C meter comparison failed")
            prev = fields
            bins = select(classify(trace, 1), True)
            t = sum(s.energy for s in bins)
            pct = lambda x: 100*(1-x/t)
            lower, upper = (sum(x) for x in zip(*(s.bounds(.868) for s in bins)))
            yield dict(name=name, fields=len(fields), records=len(frames), tail_Wh=t,
                       fourth_Wh=sum(s.energy for s in bins if s.n == 4),
                       lower_pct=pct(upper), upper_pct=pct(lower),
                       flat_pct=pct(integrated(trace, 11.7, 1, fixed_eta=.868)[0]),
                       mapped_pct=pct(integrated(trace, 11.7, 1)[0]))


if __name__ == "__main__":
    for row in demonstrate():
        print(row)
    print("C reports identical in all fields.")
