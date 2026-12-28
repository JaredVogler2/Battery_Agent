"""Patent indexes, published balances and crystallographic controls."""
from collections import Counter
from hashlib import sha256
import os
from pathlib import Path
import unittest

import crystal
import deck
import inventory
from literature import HERE,tags
from variants import controls
import review
import families
from test_art import check_claims


class Oxide(unittest.TestCase):
    def test_selection(self):
        self.assertIn('wash',tags('Washing a lithium manganese cathode using tungstate'))
        self.assertFalse(tags('Light bulb with a tungsten filament'))
        self.assertIn('solution',controls('Lithium cathode wash water conductivity'))
        self.assertFalse(controls('Lithium surface oxide'))
        self.assertEqual(len(review.index(HERE)),1308)
        hits=review.read(HERE,'matches.csv')
        extra=review.read(HERE,'variants.csv')
        self.assertEqual(Counter((r['publication'][:2],r['claims']) for r in hits),
                         {('US','1'):672,('US','0'):6,('EP','0'):14,('WO','0'):17})
        self.assertEqual(len(extra),771)
        self.assertEqual(Counter(t for row in extra for t in row['tests'].split('|')),
                         {'surface':570,'solution':188,'Li':14})
        self.assertEqual(len(review.read(HERE,'pages.csv')),14)
        check_claims(self,HERE,16,77,75)

    def test_relations(self):
        families.check(self,HERE)
        by={d['publication']:d for d in review.read(HERE,'families.csv')}
        self.assertEqual(by['US12785091B2']['application'],by['US20230231125A1']['application'])
        self.assertEqual(by['US12785091B2']['published'],'2026-11-03')
        self.assertIn('US11152617B2',by['US11532815B2']['parentApps'])
        self.assertEqual(by['US11424448B2']['childApps'],'US11777090B2')
        self.assertIn('DE102023131742A1',by['US20250105270A1']['docdbFamily'])
        self.assertIn('CN119673984A',by['US20250105270A1']['docdbFamily'])

    def test_balances(self):
        inventory.run()
        _,main,metals=inventory.inventory()
        self.assertAlmostEqual(main[5],1.693332,6)
        self.assertGreater(metals[5],1)
        self.assertAlmostEqual(main[6],592.677558881,6)
        self.assertAlmostEqual(main[9],199*(1-main[8])-195)
        self.assertAlmostEqual(199*(1-main[8])*(1-main[-1]/100)-195*(1+main[-1]/100),main[10])
        _,*doses=inventory.loading()
        for g,waters,reagent,equiv,mg,ratio,pre,post,balance,limit in doses:
            self.assertAlmostEqual(ratio*inventory.W/inventory.LRMO,mg/1000)
            self.assertAlmostEqual(limit*inventory.WO3,equiv*inventory.SALT)
            self.assertAlmostEqual(ratio*pre,.0171)
            self.assertAlmostEqual(ratio*post,.0125)
        _,*sequence=inventory.sequence()
        self.assertEqual([r[0] for r in sequence if not r[4]],['E1'])
        self.assertAlmostEqual(min(r[7] for r in sequence[:4]),1.6)
        self.assertAlmostEqual(min(r[-1] for r in sequence[:4]),.3)
        _,*wash=inventory.filtrate()
        self.assertEqual(sum(r[-1] for r in wash),4)
        self.assertEqual({r[0] for r in wash if r[-2]>26.7},{'E3','C5'})

    def test_cell(self):
        crystal.check_cif(HERE/'1514066.cif')
        a=crystal.expand()
        self.assertEqual(Counter(x.element for x in a),{'Li':32,'Mn':16,'O':48})
        self.assertEqual(sum(x.sub for x in a),0)
        self.assertEqual(a[0].sub,-1)
        for i,j,rad in [(27,28,2.876744),(31,32,4.926837),(19,23,2.835420),(20,24,4.998185)]:
            for p in (a[i-1],a[j-1]):
                self.assertAlmostEqual(crystal.distance(a[0],p),rad,5)
        for name in ('full','near','far'):
            for w in (False,True):
                text=deck.render(name,w)
                self.assertEqual(text.count('GTH-PBE-q'),5 if w else 4)
                self.assertIn('MULTIPLICITY '+('4' if w else '1'),text)
        with self.assertRaises(ValueError):
            deck.render('full',True,0)

    @unittest.skipUnless(os.getenv('F19_OXIDE_HITS'),'optional patgr records')
    def test_extraction(self):
        paths=list(map(Path,os.environ['F19_OXIDE_HITS'].split(os.pathsep)))
        review.verify(HERE,'selected.csv',review.select(HERE,paths))

    @unittest.skipUnless(os.getenv('F19_ART_DOCS'),'optional source files')
    def test_scans(self):
        cache=Path(os.environ['F19_ART_DOCS'])
        review.verify(HERE,'comparison.csv',review.compare(HERE,cache))
        review.verify(HERE,'pages.csv',review.scans(HERE,cache))

    @unittest.skipUnless(os.getenv('F19_FAMILY_DOCS'),'optional connected publications')
    def test_tables(self):
        cache=Path(os.environ['F19_FAMILY_DOCS'])
        review.verify(HERE,'families.csv',families.families(HERE,cache))
        for row in review.read(HERE,'additional.csv'):
            self.assertEqual(sha256((cache/row['file']).read_bytes()).hexdigest(),row['sha256'])


if __name__=='__main__':
    unittest.main()
