"""Predictions for the same recovered inventory at two discharge currents."""
import csv
from math import exp, factorial
import sys

from readout import cases, HOURS


def value(t, j, data):
    def component(k):
        if not k:
            return 1.
        x = float(k)*(t-int(j==1))
        return 1-exp(-x)*sum(x**i/factorial(i) for i in range(j))
    return sum(float(m)*component(k) for _,k,m in data)


def cutoff(h,r,j,data):
    a,b = 0.,100.
    for _ in range(60):
        q = (a+b)/2
        if value(h+q/r,j,data)>q:
            a = q
        else:
            b = q
    return b


def rows():
    yield ['model','fit_rate','error','start_hour','instant','q50','q100','extra_at_50']
    for (r,e,j,kind),data in cases().items():
        if kind!='path' or r!=50:
            continue
        for h in HOURS:
            a,b = (cutoff(h,s,j,data) for s in (50,100))
            yield ['P' if j==1 else 'E',r,float(e),h]+[
                f'{x:.5f}' for x in (value(h,j,data),a,b,a-b)]


if __name__=='__main__':
    csv.writer(sys.stdout,lineterminator='\n').writerows(rows())
