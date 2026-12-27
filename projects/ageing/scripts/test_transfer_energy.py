import unittest
from collections import defaultdict
from statistics import mean

import cycling_energy as energy
import follow_up
import repeat_energy
import rollback
import sequence
from voltage import table


class TransferTests(unittest.TestCase):
    def test_earlier_only(self):
        one = dict(cell='a',start='2020-01-01',end='2020-01-03')
        later = dict(cell='a',start='2020-01-07',end='2020-01-09')
        ongoing = dict(cell='a',start='2020-01-08',end='2020-01-11')
        other = dict(later,cell='b',start='2020-01-08')
        target = dict(cell='a',start='2020-01-11')
        self.assertIs(energy.previous([ongoing,other,one,later],target),later)
        self.assertIsNone(energy.previous([ongoing,other],target))
        with self.assertRaises(ValueError):
            energy.paired([],target,{},ongoing)

    def test_cell_weights(self):
        a = dict(cell='a',protocol='p',record='a',actual=0,lookup=.2,arrival_Wh=1)
        b = dict(a,cell='b',record='b',lookup=-1,arrival_Wh=3)
        c = dict(a,cell='c',arrival_Wh=10)
        stats,_ = energy.metrics([a,a,b],'lookup')
        self.assertAlmostEqual(stats['mae_Wh'],.6)
        self.assertAlmostEqual(stats['bias_Wh'],-.4)
        self.assertAlmostEqual(stats['max_over_Wh'],.2)
        self.assertEqual(energy.context([a,a,b,c],c),2)

    def test_reference_leakage_and_lookup(self):
        data = table('cycling_inputs')
        train = [r for r in data if r['cohort']=='visit1']
        first = next(r for r in energy.predict(data,False) if r['prior'])
        target = next(t for t in data if t['record']==first['record'])
        prior = next(t for t in data if t['record']==first['prior'])

        def manual(row, normalized=False):
            knots = defaultdict(list)
            for r in train:
                y = float(r['arrival_Wh'])
                knots[float(r['last_V'])].append(y/float(r['ref_Wh']) if normalized else y)
            v = float(row['last_V'])
            lo = max((x for x in knots if x<=v),default=min(knots))
            hi = min((x for x in knots if x>=v),default=max(knots))
            if lo==hi:
                return mean(knots[lo])
            return (mean(knots[lo])*(hi-v)+mean(knots[hi])*(v-lo))/(hi-lo)

        self.assertAlmostEqual(first['scaled'],manual(target,True)*float(prior['ref_Wh']))
        self.assertAlmostEqual(first['corrected'],manual(target)-manual(prior)+float(prior['arrival_Wh']))
        target.update(ref_Wh='321',arrival_Wh='123')
        altered = next(r for r in energy.predict(data,False) if r['record']==first['record'])
        self.assertEqual(altered['actual'],123)
        for name in ('lookup','linear','median','peers','scaled','corrected','previous'):
            self.assertEqual(first[name],altered[name])

    def test_timing_and_disjoint_records(self):
        data = table('cycling_inputs')
        old = [r for r in data if r['cohort']=='cycling']
        new = table('repeat_inputs')
        repeat_energy.check_split(old,new)
        with self.assertRaises(ValueError):
            repeat_energy.check_split(old,new+[old[0]])
        for group, name in ((old,'cycling_predictions'),(new,'repeat_predictions')):
            for row in table(name):
                if row['cohort']!='later':
                    continue
                self.assertGreater(row['start'],row['training_end'])
                eligible = [r for r in group if not r['excluded'] and r['cell']==row['cell']
                            and r['end']<row['start'] and (row['scenario']=='all' or
                                                          15<=float(r['discharge_C'])<=35)]
                self.assertEqual(row['prior'],max(eligible,key=lambda r:r['start'])['record']
                                 if eligible else '')

    def test_sequence_and_repeats(self):
        rows = table('voltage_inputs')+table('sequence_inputs')
        predictions = [r for f in (False,True) for r in sequence.score(rows,f)]
        stats = list(sequence.report(predictions))
        for name, output in [('predictions',predictions),('summary',stats),('gate',[sequence.decision(stats)])]:
            for r, saved in zip(output,table('sequence_'+name),strict=True):
                self.assertEqual({k:str(round(v,9) if isinstance(v,float) else v) if v is not None else ''
                                  for k,v in r.items()},saved)
        self.assertFalse(sequence.decision(stats)['overestimate'])
        energy.run()
        repeat_energy.run()
        follow_up.run()
        rollback.run()
