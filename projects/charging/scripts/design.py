"""Independent, disjoint pairs for a future one-sided test against chance."""
from math import comb
import csv
from run import OUT


def tail(n, k, prob):
    return sum(comb(n, i)*prob**i*(1-prob)**(n-i) for i in range(k, n+1))


def design(prob, power=.9):
    for n in range(1, 501):
        k = n//2 + 1
        while tail(n, k, .5) > .05:
            k += 1
        achieved = tail(n, k, prob)
        if achieved >= power:
            return n, k, tail(n, k, .5), achieved
    raise ValueError('increase search limit')


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    with (OUT/'design.csv').open('w', newline='') as file:
        writer = csv.writer(file, lineterminator='\n')
        writer.writerow(['assumed_accuracy','independent_pairs','wins_required','alpha','power'])
        for p in [.60, .65, .70]:
            writer.writerow([p, *design(p)])
