"""Retrospective baseline comparison on the previously analyzed cohorts."""
import csv
import numpy as np
from run import load, OUT
from replicate import evaluate


def main():
    final, q, profiles, other, y = load()
    OUT.mkdir(exist_ok=True)
    with (OUT/'baselines.csv').open('w', newline='') as file:
        writer = csv.writer(file, lineterminator='\n')
        writer.writerow(['cohort','rule','groups','cells','correct','pairs','accuracy','exact_p'])
        for name, data, life, labels in [
            ('exploration', q, final[:, 3:].ravel(), np.repeat(np.arange(9), 5)),
            ('test2', other, y, np.unique(profiles, axis=0, return_inverse=True)[1].ravel())]:
            initial = data[:, 5:10].mean(1)
            for key, risk in [('baseline', -initial), ('change', data[:, 15:20].mean(1)-initial)]:
                stats = evaluate(risk, life, labels, np.zeros(len(life)))
                writer.writerow([name, key, *stats[:5], stats[-1]])


if __name__ == '__main__':
    main()
