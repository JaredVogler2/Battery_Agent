"""Independent A20 checks of extraction, fixed factors, weighting and decision."""
import csv
import tempfile
import unittest
from pathlib import Path
from statistics import mean
from unittest.mock import patch

import rate_change as a
from voltage import table


class RateChangeTests(unittest.TestCase):
    def test_second_pair_and_hold(self):
        # Distinct first cycle. Second pair has step-clock lengths .5 and .25 h.
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'conditioning.txt'
            with path.open('w', encoding='latin1') as f:
                f.write('~Battery serial: example\n')
                w = csv.writer(f, delimiter='\t')
                w.writerow(['~Time[h]', 't-Step[h]', 'U[V]', 'I[A]', 'Ah-Step', 'Wh-Step',
                            'Ah[Ah]', 'Wh[Wh]', 'Command', 'Line'])
                for j, step in enumerate([12, 13, 14, 15, 16, 17]*2 + list(range(19, 26)), 1):
                    args = [0, 0, 0, 0, 0, 8, 16]
                    if j == 11:
                        args = [.5, 3, -1, -.5, -1.5, 7.5, 14.5]
                    if j == 12:
                        args = [.25, 2, -.5, -.125, -.25, 7.375, 14.25]
                    w.writerow([j, *args, 'Discharge', step])
            result = a.reference(path, 'example', 20)
            self.assertEqual(result['start_h'], 11)
            for prefix in ('half', 'counter', 'integral'):
                self.assertEqual(result[prefix+'_Wh'], 1.75)
                self.assertEqual(result[prefix+'_Ah'], .625)
            with self.assertRaises(ValueError):
                a.reference(path, 'other', 20)

    def test_reference_checks(self):
        refs = a.indexed(table('rate_change_reference'))
        slow = a.indexed(table('intermittent_tests'))
        self.assertEqual(len(refs), 24)
        for key, row in refs.items():
            base = slow[key]
            r = (float(row['cc_Wh']) + float(row['hold_Wh']))/float(base['slow_Wh'])
            direct, extrap = a.factors(row, base)
            self.assertAlmostEqual(direct, r, places=8)
            self.assertAlmostEqual(extrap, (19*r-10)/9, places=8)
            alternative, _ = a.factors(row, base, True)
            self.assertAlmostEqual(alternative, float(row['integral_Wh'])/float(base['integral_Wh']))
            for fault in (dict(end_h=row['slow_start_h']), dict(record='other'),
                          dict(integral_Wh=0), dict(counter_Ah=0), dict(hold_Wh=0)):
                with self.assertRaises(ValueError):
                    a.factors(dict(row, **fault), base)
        with self.assertRaises(ValueError):
            a.indexed([*refs.values(), row])

    def test_matching_and_no_target_feedback(self):
        peers = [r for r in table('intermittent_predictions') if r['rate']=='1C']
        result = list(a.predict())
        self.assertEqual([r['record'] for r in result], [r['record'] for r in peers])
        changed = [dict(r, actual='99') for r in peers]
        with patch.object(a, 'table', side_effect=lambda k: changed if k=='intermittent_predictions' else table(k)):
            trial = list(a.predict())
        for r, t, peer in zip(result, trial, peers):
            self.assertEqual(r['actual'], float(peer['actual']))
            self.assertEqual(t['actual'], 99.)
            for key in a.METHODS:
                self.assertEqual(r[key], t[key])
                self.assertAlmostEqual(r[key], float(peer['slow'])*r[key+'_factor'])

    def test_cell_means_and_decision(self):
        forecasts = list(a.predict())
        summary, _, decision = a.compare(forecasts)
        for r in summary:
            own = []
            total = 0
            for cell in a.CELLS:
                errors = [v[r['model']]-v['actual'] for v in forecasts
                          if v['cell']==cell and v['chamber']==r['chamber']]
                if r['subset']=='interior':
                    errors = errors[1:-1]
                self.assertTrue(errors)
                total += len(errors)
                own.append(sum(map(abs, errors))/len(errors))
            self.assertAlmostEqual(mean(own), r['mae_Wh'])
            self.assertEqual(total, r['records'])
        for row in decision:
            passed = {r['chamber'] for r in summary if r['model']==row['model'] and
                      r['subset']==row['subset'] and r['passes']}
            self.assertEqual(set(a.PRIMARY) <= passed, row['all_three'])
        score = dict(cells=4, mae_Wh=.08, max_over_Wh=.25)
        refs = {k:dict(mae_Wh=.1) for k in a.PEERS}
        self.assertTrue(a.passes(score, refs))
        for key in a.PEERS:
            self.assertFalse(a.passes(score, {**refs, key:dict(mae_Wh=.099)}))
        for fault in (dict(cells=3), dict(max_over_Wh=.2501), dict(mae_Wh=.1)):
            self.assertFalse(a.passes(dict(score, **fault), refs))


if __name__ == '__main__':
    unittest.main()
