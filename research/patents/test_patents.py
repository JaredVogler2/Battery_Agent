"""Offline integrity checks for the first-claim screen."""
from collections import Counter
import csv
from hashlib import sha256
import re
import unittest
from search import HERE, YEARS, GATE, RULES, REVIEWED


def read(name):
    with (HERE/name).open() as f:
        return list(csv.DictReader(f))


class PatentTest(unittest.TestCase):
    def test_counts(self):
        data = read('sources.csv')
        self.assertEqual([int(d['grant_file']) for d in data],list(YEARS))
        self.assertEqual(sum(int(d['rows']) for d in data),5291756)
        self.assertEqual(sum(int(d['battery_gate']) for d in data),93093)
        hits = read('matches.csv')
        counts = Counter((d['grant_file'],d['track']) for d in hits)
        self.assertEqual(len(hits),942)
        self.assertEqual(len({d['patent_id'] for d in hits}),934)
        for row in data:
            self.assertRegex(row['sha256'],'^[a-f0-9]{64}$')
            for track in RULES:
                self.assertEqual(counts[row['grant_file'],track],int(row[track]))

    def test_expansion(self):
        from expand import EXTRA
        extra = read('expanded.csv')
        base = read('matches.csv')
        known = {(r['track'],r['patent_id']) for r in base}
        self.assertEqual(len(extra),172)
        self.assertEqual(len({r['patent_id'] for r in base+extra}),1096)
        for row in extra:
            key = (row['query'].split('-')[0],row['patent_id'])
            self.assertEqual(int(row['same_track_hit']),int(key in known))
        from expand import FOLLOW_UP
        records = read('supplement.csv')
        self.assertEqual({r['patent_id'] for r in records},FOLLOW_UP)
        for record in records:
            match, = [d for d in extra if d['patent_id']==record['patent_id']]
            self.assertEqual(sha256(record['normalized_claim_1'].encode()).hexdigest(),
                             match['claim_sha256'])
        syn, = [d for d in records if d['patent_id']=='11870067']
        self.assertEqual(syn['patent_id'],'11870067')
        claim = syn['normalized_claim_1']
        self.assertNotRegex(claim.lower(),GATE)
        self.assertTrue(all(re.search(s,claim.lower()) for s in EXTRA['F13']))
        match, = [d for d in extra if d['patent_id']=='11870067']
        self.assertEqual(sha256(claim.encode()).hexdigest(),match['claim_sha256'])

    def test_examples(self):
        hits = read('matches.csv')
        selected = read('selected.csv')
        self.assertEqual({r['patent_id'] for r in selected},REVIEWED)
        for row in selected:
            text = row['normalized_claim_1']
            self.assertRegex(text.lower(), GATE)
            expected = {track for track,rule in RULES.items() if re.search(rule,text,re.I)}
            self.assertTrue(expected)
            actual = [d for d in hits if d['patent_id']==row['patent_id']]
            self.assertEqual({d['track'] for d in actual},expected)
            for d in actual:
                self.assertEqual(d['claim_sha256'],sha256(text.encode()).hexdigest())


if __name__=='__main__':
    unittest.main()
