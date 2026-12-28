"""Write or verify all generated F17 tables."""
from argparse import ArgumentParser

from core import HERE, table, acceptance, speciation
from assay import witness, graf
from design import candidate, envelopes, projections
from positive import substitution, thin_stack
from budget import trials
from stack import trajectories, mass, frontier, lee_ratio
from kim import benchmark, consistency, discs, reserve, operating, tradeoff
from transfer import integrated, transfer

OUTPUTS = (acceptance, speciation, projections, envelopes, candidate, trajectories,
           frontier, mass, lee_ratio, integrated, transfer, trials, substitution, thin_stack,
           benchmark, consistency, discs, reserve, operating, tradeoff, witness, graf)


def replay(write=False):
    for function in OUTPUTS:
        path = HERE / (function.__name__ + ".csv")
        raw = table(function())
        if write:
            path.write_bytes(raw)
        if raw != path.read_bytes():
            raise ValueError(f"Stale output {path.name}")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    replay(parser.parse_args().write)
    print(f"{len(OUTPUTS)} F17 output tables match")
