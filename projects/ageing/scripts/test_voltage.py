"""Offline checks of calibration, split boundaries and decision thresholds."""
import unittest
from collections import Counter
from voltage import estimate, predict, report, decision, table
from sequence import summarize, valid


class Voltage(unittest.TestCase):
    def test_interpolation_ties_and_range(self):
        train=[dict(cell=str(i),last_V=v,arrival_Wh=w,suffix='50')
               for i,(v,w) in enumerate([(2,0),(3,1),(3,3),(4,3)])]
        case=dict(cell='x',last_V=2.5,suffix='50')
        self.assertEqual(estimate(train,case)['lookup'],1)
        self.assertEqual(estimate(train,dict(case,last_V=3))['lookup'],2)
        self.assertTrue(estimate(train,dict(case,last_V=1))['clipped'])
        self.assertEqual(estimate(train,dict(case,last_V=5))['lookup'],3)
        with self.assertRaises(ValueError):
            estimate(train,dict(case,cell='1'))

    def test_frozen_model(self):
        rows=table('voltage_inputs')
        self.assertEqual(Counter(r['visit'] for r in rows),{'1':24,'9':22})
        self.assertFalse(any(r['excluded'] for r in rows))
        keys={r['cell']:r['end'] for r in table('calendar_pairs') if r['baseline']=='00_Init_CUs'}
        final=[dict(r,start=keys[r['cell']]) for r in table('arrival_cells')]
        estimates=list(predict(rows,final))
        for r,stored in zip(estimates,table('voltage_predictions'),strict=True):
            self.assertEqual(r['cell'],stored['cell'])
            self.assertEqual(r['n_train'],23 if r['own_first'] is not None else 24)
            for key in ('actual','lookup','assignment','linear','median'):
                self.assertAlmostEqual(r[key],float(stored[key]),places=8)
        metrics=list(report(estimates))
        for r,stored in zip(metrics,table('voltage_summary'),strict=True):
            self.assertEqual(r['model'],stored['model'])
            for key in ('mae_Wh','bias_Wh','max_over_Wh','max_abs_Wh'):
                self.assertAlmostEqual(r[key],float(stored[key]),places=8)
        self.assertTrue(all(decision(metrics).values()))
        self.assertEqual({k:str(v) for k,v in decision(metrics).items()},table('voltage_gate')[0])
        self.assertGreater(max(r['lookup']-r['actual'] for r in estimates if r['cohort']=='final'),.25)

    def test_no_own_cell_fit(self):
        rows=table('voltage_inputs')
        original=next(predict(rows,[]))
        for r in rows:
            if r['cell']==original['cell']:
                r['arrival_Wh']='123'
        altered=next(predict(rows,[]))
        for k in ('linear','lookup','median','assignment'):
            self.assertEqual(original[k],altered[k])
        self.assertEqual(altered['own_first'],123)
        self.assertEqual(altered['actual'],123)

    def test_cell_weighting_and_matched_comparators(self):
        self.assertFalse(valid(dict(excluded='',discharge_C=-59),True))
        common=dict(actual=0,clipped=False,linear=1,median=1,assignment=2,own_first=2,
                    minus_5mV=1,plus_5mV=1)
        a=dict(common,cell='a',lookup=1,previous=3)
        b=dict(common,cell='b',lookup=-5,previous=None)
        stats={r['model']:r for r in summarize([a,a,b],'all','2-8','all')}
        self.assertEqual(stats['lookup']['mae_Wh'],3)
        self.assertEqual(stats['lookup']['max_over_Wh'],1)
        self.assertEqual(stats['previous']['matched_lookup_mae_Wh'],1)
        self.assertEqual(stats['assignment']['cells_lookup_better'],1)

    def test_sensor_sensitivity(self):
        import sequence
        rows=table('voltage_inputs')
        stats=[]
        for filtered in (False,True):
            sample=list(sequence.score(rows,filtered))
            stats.extend(sequence.summarize(sample,'filtered' if filtered else 'all','9','all'))
        for r,s in zip(stats,table('sequence_ninth'),strict=True):
            self.assertEqual((r['scenario'],r['model']),(s['scenario'],s['model']))
            self.assertEqual(r['cells_lookup_better'],int(s['cells_lookup_better']))
            self.assertAlmostEqual(r['mae_Wh'],float(s['mae_Wh']),places=8)

    def test_synthetic_history(self):
        import sequence
        # Exercise the multi-visit code separately from any measured result.
        rows=[dict(cell=str(i),visit=str(v),storage='25' if i<14 else '45',suffix='10',
                   start=f'2000-01-0{v}',last_V=2+i*.01,arrival_Wh=.2+i*.01+.001*v,
                   discharge_C=25,excluded='') for v in range(1,10) for i in range(22)]
        out=[r for filtered in (False,True) for r in sequence.score(rows,filtered)]
        self.assertEqual(len(out),22*8*2)
        stats=list(sequence.report(out))
        prev=next(r for r in stats if r['model']=='previous' and r['visits']=='2-8')
        self.assertEqual(prev['records'],22*7)
        self.assertAlmostEqual(prev['mae_Wh'],.001)
        self.assertFalse(sequence.decision(stats)['vs_linear'])
        with self.assertRaises(ValueError):
            list(sequence.score(rows+rows[:1],False))
        with self.assertRaises(ValueError):
            list(sequence.score(rows[:22]+rows[23:],False))
