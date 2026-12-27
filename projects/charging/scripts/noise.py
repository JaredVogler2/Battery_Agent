"""Expected concordance with independent Gaussian errors added to each reading."""
from math import erf, sqrt
import numpy as np
from run import load, OUT


def expected(margins, sigma):
    # Each comparison subtracts four independent means of five observations.
    sd = sigma * sqrt(4/5)
    return np.mean([.5 + .5*erf(x/(sqrt(2)*sd)) for x in margins])


if __name__ == '__main__':
    _, _, profiles, q, y = load()
    delta = 1000*(q[:, 15:20].mean(1) - q[:, 5:10].mean(1))
    margins = [(delta[i]-delta[j])*np.sign(y[j]-y[i])
               for i in range(len(y)) for j in range(i)
               if y[i] != y[j] and np.array_equal(profiles[i], profiles[j])]
    assert len(margins) == 120 and sum(x > 0 for x in margins) == 86
    rows = [(s, expected(margins, s)) for s in (.01, .05, .1, .2, .5, 1, 2)]
    np.savetxt(OUT/'noise.csv', rows, delimiter=',', fmt='%.6g', comments='',
               header='added_sd_mAh,expected_pair_accuracy')
