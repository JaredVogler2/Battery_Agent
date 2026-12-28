"""Offline cross-check of the supplementary comparison."""
import json
import unittest

import repeats as m
import repeats_figure
from station import HERE,table


class TestRepeats(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=m.link()

    def test_calendar(self):
        calendar=[r for r in self.rows if r['mode']=='cal']
        self.assertEqual(len(calendar),104)
        self.assertEqual(len(set(r['cell'] for r in calendar)),16)
        self.assertTrue(all(r['selected']==2 for r in calendar))
        self.assertTrue(all(r['EffAhNewFirst']!=r['EffAhNewSecond'] for r in calendar))
        self.assertEqual(sum(r['numCurve']==3 for r in calendar),29)

    def test_individuals(self):
        raw=table(HERE,'repeats_good')
        self.assertEqual(sum(int(v['rows']) for v in raw),208559)
        for v in raw:
            self.assertEqual(float(v['max_abs_diff']),0.)
            if v['suffix']=='8186':
                continue
            a,=[r for r in self.rows if r['record'].endswith('_'+v['suffix']+'.txt')]
            for k in ('ce1','ce2'):
                self.assertAlmostEqual(100*a[k],float(v[k+'_pct']),6)

    def test_distinct_phases(self):
        rows=[r for r in self.rows if r['mode']=='cyc']
        self.assertEqual([r['selected'] for r in rows[16:19]],[2,1,1])
        self.assertEqual(rows[17]['plan'],rows[16]['plan'])
        a,b=rows[17],rows[77]
        self.assertGreater(a['d2_Ah'],b['d2_Ah'])
        self.assertEqual(a['d2_n'],b['d2_n'])
        self.assertEqual(b['selected'],2)
        self.assertGreater(a['d2_total_h'],1.)
        self.assertTrue(all(r['EffAh']>1.04 and r['ce2']<1 for r in rows[17:35]))

    def test_replay(self):
        self.assertEqual(json.loads(json.dumps(m.audit())),json.loads((HERE/'repeats.json').read_text()))
        boxes=json.loads((HERE/'repeats_figure.json').read_text())['orange']
        for r in table(HERE,'impact_dma'):
            if r['row'] in boxes:
                for col,box in zip(('EffAhNewFirst','EffAhNewSecond'),boxes[r['row']]):
                    self.assertEqual(list(repeats_figure.marker(float(r['EFC']),100*float(r[col]))),box['center'])
        self.assertEqual(boxes['14'][1]['white'],273)
        self.assertEqual(boxes['14'][0]['colored'],120)


if __name__=='__main__':
    unittest.main()
