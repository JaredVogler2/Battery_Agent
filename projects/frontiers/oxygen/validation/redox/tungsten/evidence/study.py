"""Rebuild all tables from pinned numerical observations, standard library."""
import argparse
import defect
import twin
import spectroscopy
import diffraction
from util import check


def outputs():
    return {**defect.outputs(),**twin.outputs(),**spectroscopy.outputs(),**diffraction.outputs()}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    check(outputs(),p.parse_args().write)
