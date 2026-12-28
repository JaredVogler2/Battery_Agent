"""Offline claim integrity and topology checks, optional public records replay."""
from collections import Counter
from fractions import Fraction
import os
from pathlib import Path
import unittest

import review as r
import families
from landscape import tags
import counting


class Art(unittest.TestCase):
    def test_related(self):
        families.check(self,r.HERE)
        papers={p['publication']:p for p in r.read(r.HERE,'families.csv')}
        self.assertEqual(papers['US20230336015A1']['code'],'STCB')
        self.assertIn('US10074997B2',papers['US10305298B2']['parentApps'])
        self.assertIn('WO2024039738A1',papers['US20240063642A1']['countryStatus'])

    def test_controls(self):
        self.assertIn('title',tags('Reconfigurable battery'))
        self.assertIn('count',tags('Pack','Battery switch voltage controls number of cells in series and parallel'))
        self.assertEqual(tags('Voltage of series and parallel switches'), [])
        self.assertEqual(tags('Circuit-switchable electrochemical network'), [])

    def test_coverage(self):
        hits = r.index(r.HERE)
        self.assertEqual(len(hits),944)
        self.assertEqual(Counter((k[:2],v['claims']) for k,v in hits.items()),
                         {('US','1'):821,('US','0'):1,('EP','0'):65,('WO','0'):57})
        self.assertEqual(max(x['published'] for x in hits.values()),'20260916')
        self.assertEqual(len(r.read(r.HERE,'pages.csv')),2)
        check_claims(self,r.HERE,11,39,39)

    def test_obstruction(self):
        self.assertEqual(counting.headroom(0), (Fraction(35,24),26,Fraction(13,48)))
        self.assertEqual(counting.headroom(1), (Fraction(69,49),29,Fraction(29,98)))
        for g in (0,1,2,5,8,10):
            for k in range(1,35):
                for n in range(k,36):
                    ratio, excess, fraction = counting.headroom(g,Fraction(n,k))
                    overlap = Fraction(48+g,k)<=Fraction(70-g,n)
                    self.assertEqual(overlap,excess==0)
                    self.assertEqual(overlap,fraction==0)
                    self.assertEqual(overlap,Fraction(n,k)<=ratio)

    def test_devices(self):
        r.verify(r.HERE,'counts.csv',counting.count())
        for s in r.read(r.HERE,'counts.csv'):
            a,b,n = map(int,(s['devices'],s['units'],s['cells']))
            self.assertEqual(int(s['under_three']),a<3*b)
            self.assertEqual(Fraction(s['ratio']),Fraction(a,b))
            seq = list(map(int,s['series'].split()))
            block = max(d for d in range(1,n+1) if all(i%d==0 for i in seq))
            self.assertEqual(int(s['greatest_uniform_module_cells']),block)
            m = sum(any(i%v==0 for v in seq) for i in range(1,n+1))
            self.assertEqual(int(s['permanent_groups']),m)
            if s['basis']=='light':
                self.assertEqual(a,3*(m-1) if s['numerator']=='banks' else {120:240,240:490}[n])

    @unittest.skipUnless(os.getenv('F19_ROUTE_HITS'),'optional extracted records')
    def test_patgr(self):
        r.verify(r.HERE,'selected.csv',r.select(r.HERE,[Path(os.environ['F19_ROUTE_HITS'])]))

    @unittest.skipUnless(os.getenv('F19_ART_DOCS'),'optional downloaded documents')
    def test_documents(self):
        documents = Path(os.environ['F19_ART_DOCS'])
        r.verify(r.HERE,'comparison.csv',r.compare(r.HERE,documents))
        r.verify(r.HERE,'pages.csv',r.scans(r.HERE,documents))
        if os.getenv('F19_FAMILY_DOCS'):
            cache=Path(os.environ['F19_FAMILY_DOCS'])
            r.verify(r.HERE,'families.csv',families.families(r.HERE,cache))


def check_claims(test, base, n, total, exact):
    rows = r.read(base,'selected.csv')
    items = r.index(base)
    comparison = r.read(base,'comparison.csv')
    test.assertEqual(len(rows),total)
    test.assertEqual(len(set(x['publication'] for x in rows)),n)
    test.assertEqual([(x['publication'], x['claim']) for x in rows],
                     [(x['publication'], j) for x in r.read(base,'selection.csv')
                      for j in x['claims'].split()])
    test.assertEqual(sum(x['status']=='same' for x in comparison),exact)
    for x,y in zip(rows,comparison,strict=True):
        pub = x['publication']
        test.assertEqual((pub,x['claim']),(y['publication'],y['claim']))
        test.assertEqual(items[pub]['published'],x['published'])
        test.assertEqual(x['official'],r.identifier(pub)[0])
        test.assertEqual(r.digest(x['transcription']),x['sha256'])
        if y['status']=='same':
            test.assertEqual(r.digest(r.key(x['transcription'])),y['second_key_sha256'])


if __name__=='__main__':
    unittest.main()
