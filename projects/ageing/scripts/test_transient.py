"""Rebuild the A04 fits and A05 comparisons from the public derived measurements."""
import csv
from collections import Counter
from statistics import mean
import unittest
from audit import ROOT
from calendar_pairs import capacity, contrast, summarize
from transient import CHAMBERS, features, predictions, metrics, gate
from transient_data import measurement, TARGETS


def table(name):
    with (ROOT/(name+'.csv')).open() as stream:
        return list(csv.DictReader(stream))


class Transient(unittest.TestCase):
    def test_clock_current_and_sign(self):
        step=[(s/3600,3.7-s/3000,-.625,25,-.625*s/3600) for s in TARGETS]
        hold=[(.1,1.5,-.1,25,-.01)]
        self.assertAlmostEqual(measurement(step,hold)['mAh'],166.25)
        for bad in (step[1:],step[:1]+step[2:],step[:-1],
                    [(10/3600,3.68,-.600,25,0)]+step[1:]):
            with self.assertRaises(ValueError):
                measurement(bad,hold)
        with self.assertRaises(ValueError):
            measurement(step,[(.1,1.5,-.1,25,.01)])

    def test_feature_order_and_leakage(self):
        rows=table('transient_inputs')
        train=[r for r in rows if r['group']=='development']
        test=[r for r in rows if r['group']=='calendar']
        with self.assertRaises(ValueError):
            predictions(train,train[:1])
        with self.assertRaises(ValueError):
            features([dict(test[0],V5=test[0]['V15'])])
        a=predictions(train,test)
        b=predictions(train,[dict(r,mAh='0') for r in test])
        for x,y in zip(a,b):
            self.assertEqual(dict(x,actual=0),y)
        f=features(test)
        self.assertAlmostEqual(f['transient'][0,1],float(test[0]['V10s'])-float(test[0]['V1']))

    def test_reproduce(self):
        rows=table('transient_inputs')
        self.assertEqual(Counter(r['group'] for r in rows),development_counts())
        self.assertEqual([r['cell'] for r in table('transient_exclusions')],['MJBRe028'])
        train=[r for r in rows if r['group']=='development']
        predicted=predictions(train,[r for r in rows if r['group']!='development'])
        for fold in '012':
            predicted.extend(predictions([r for r in train if r['fold']!=fold],
                                         [r for r in train if r['fold']==fold]))
        for a,b in zip(predicted,table('transient_predictions'),strict=True):
            self.assertEqual((a['record'],a['position']),(b['record'],b['position']))
            for k in ('trace','terminal','transient','secant','median','nominal','actual'):
                self.assertAlmostEqual(a[k],float(b[k]),places=6)
        stats=list(metrics(predicted))
        for a,b in zip(stats,table('transient_summary'),strict=True):
            self.assertEqual((a['model'],a['cohort']),(b['model'],b['cohort']))
            for k in ('mae','max_abs','bias','under','records','cells'):
                self.assertAlmostEqual(a[k],float(b[k]),places=6)
        decisions=[{k:str(v) for k,v in r.items()} for r in gate(stats)]
        self.assertEqual(decisions,table('transient_gate'))
        self.assertEqual([r['group'] for r in decisions if r['vs_trace']=='False'],
                         ['calendar','chamber_45'])


def development_counts():
    return {'development':130,'calendar':34,'efficiency':8*len(CHAMBERS)}


class Calendar(unittest.TestCase):
    def test_integral_and_command(self):
        def row(t,i,q):
            return ['','',str(t),'','Discharge','2',str(i),'','','',str(q)]
        main=[row(2,-.625,-1.25)]
        hold=[row(.1,-.1,-.01)]
        self.assertAlmostEqual(capacity(main,hold),1260.)
        for bad in (row(2,-.625,-1.1),row(2,-.6,-1.25),row(2,.625,1.25)):
            with self.assertRaises(ValueError):
                capacity([bad],hold)

    def test_history_and_retention(self):
        rows=table('calendar_pairs')
        metadata={r['cell']:r for r in table('calendar_metadata')}
        excluded={r['cell'] for r in table('calendar_exclusions')}
        self.assertEqual(excluded,{'MJBRe078','MJBRe080','MJBRe084'})
        self.assertEqual(set(metadata)-excluded,{r['cell'] for r in rows})
        primary=[r for r in rows if r['baseline']=='00_Init_CUs']
        self.assertEqual(len({r['cell'] for r in primary}),35)
        self.assertEqual(Counter(r['history'] for r in primary),{'CU10':22,'NoCU':13})
        first={r['cell']:r['mAh'] for r in table('transient_inputs') if r['group']=='calendar'}
        for r in primary:
            m=metadata[r['cell']]
            self.assertEqual(m['intermediate_count'],'9' if r['history']=='CU10' else '0')
            self.assertLess(abs(float(m['target_check_pct'])-int(r['suffix'])),.002)
            self.assertTrue(m['final_plan'].endswith('_'+r['suffix']+'per.pln'))
            self.assertEqual(r['final_tester'],m['final_channel'].split()[0])
            if r['cell'] in first:
                self.assertEqual(r['final1'],first[r['cell']])
            for i in '12':
                self.assertAlmostEqual(float(r['retention'+i]),
                    100*float(r['final'+i])/float(r['initial'+i]),delta=.000001)
            self.assertAlmostEqual(float(r['final_change_mAh']),
                                   float(r['final2'])-float(r['final1']),places=5)

    def test_stratification_and_missing_arms(self):
        rows=table('calendar_pairs')
        for r in rows:
            for k in ('days','retention1','retention2','final_change_mAh'):
                r[k]=float(r[k])
        comparisons=[c for s in ('primary','alternate','final921') for c in contrast(rows,s)]
        for a,b in zip(comparisons,table('calendar_contrasts'),strict=True):
            for k,v in a.items():
                if isinstance(v,float):
                    self.assertAlmostEqual(v,float(b[k]),places=5)
                else:
                    self.assertEqual(str(v) if v is not None else '',b[k])
        stats=list(summarize(comparisons))
        for a,b in zip(stats,table('calendar_summary'),strict=True):
            self.assertAlmostEqual(a['mean_pp'],float(b['mean_pp']),places=5)
            self.assertEqual(a['strata'],int(b['strata']))
            self.assertAlmostEqual(a['loo_min'],float(b['loo_min']),places=5)
            self.assertAlmostEqual(a['loo_max'],float(b['loo_max']),places=5)
        self.assertEqual({r['strata'] for r in stats if r['scenario']=='final921'},{5})
        # An unmatched stratum must drop out of the time sensitivity only.
        comparisons[0]['days_diff']=31
        selected=[r for r in summarize(comparisons) if r['scenario']=='primary' and r['repeat']==2]
        self.assertEqual([r['strata'] for r in selected],[8,7])
        self.assertAlmostEqual(selected[1]['mean_pp'],mean(r['retention2_diff'] for r in comparisons[1:8]))
