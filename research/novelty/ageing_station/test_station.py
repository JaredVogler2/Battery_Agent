"""Small offline cross-checks on the reductions and time matching."""
import csv
from datetime import datetime,timedelta
import json
from pathlib import Path
import sys
import unittest

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from station import table, summarize, nearby, record, event


class TestStation(unittest.TestCase):
    def test_source_subset(self):
        data=table(HERE,'records')
        with (HERE.parents[2]/'projects'/'ageing'/'results'/'folds.csv').open() as f:
            expected={Path(row['path']).stem+'.txt' for row in csv.DictReader(f)}
        self.assertEqual(len(data),818)
        self.assertEqual({r['record'] for r in data},expected)
        chosen=json.loads((HERE.parent/'ageing_clock.json').read_text())['files']
        for item in chosen.values():
            r,=(r for r in data if r['record']==item['file'])
            self.assertEqual(item['start'],r['start'])
            self.assertAlmostEqual(item['elapsed_s'],float(r['elapsed_s']),delta=.00001)
            self.assertEqual(len(item['repeats']),int(r['repeat']))
            if item['repeats']:
                e,=(e for e in table(HERE,'events') if e['record']==r['record'] and e['id']==e['prev_id'])
                self.assertEqual(float(e['t_s']),item['repeats'][0]['t_s'])
                self.assertAlmostEqual(float(e['back_mAh']),item['repeats'][0]['rollback_mAh'],places=6)

    def test_mismatch(self):
        r=record(dict(record='a_1234.txt',cell='A',channel='1 CH05',start='2025-03-29T23:00:00',
                      end='2025-03-30T05:00:00',elapsed_s='18000'))
        self.assertEqual((r['gap'],r['adjusted']),(3600,0))
        m=dict(line='11',prev_line='11',prev_cmd='Discharge',cmd='Discharge',
               id='3',prev_id='3',state='4',prev_state='1',back_mAh='1.001',t_s='9000')
        x=event(m,r)
        self.assertTrue(x['primary'])
        self.assertEqual((x['from_end']-x['from_start']).total_seconds(),3600)
        self.assertEqual((x['stretch']-x['from_start']).total_seconds(),1800)
        y=event(dict(m,t_s='9005',back_mAh='1'),dict(r,channel='1 CH06'))
        self.assertFalse(y['primary'])
        self.assertEqual(nearby([x,y])['from_start']['counts'],[0,1,1,1])
        self.assertFalse(nearby([x,dict(y,unit=None)])['overlapping_pairs'])
        self.assertFalse(nearby([x,dict(y,channel=x['channel'])])['overlapping_pairs'])

    def test_saved(self):
        result=summarize(HERE)
        self.assertEqual(json.loads(json.dumps(result)),json.loads((HERE/'summary.json').read_text()))
        self.assertEqual(len(result['active_March']),2)
        self.assertEqual(result['status']['adjacent'],32084822)
        self.assertEqual(result['checks']['primary']['events'],3)
        self.assertEqual(result['checks']['state']['events'],4)
        self.assertEqual(result['checks']['normal']['events'],818)
        self.assertEqual(len(result['paired_windows']),2)
        self.assertTrue(all(len(a['active_ever'])==2 for a in result['paired_windows']))
        result_fit=result['common_fraction']
        self.assertAlmostEqual(result_fit['max_gap_s'],51.1147575444)
        self.assertTrue(result_fit['ten_second_sets'][0][1]<result_fit['ten_second_sets'][1][0])
        self.assertTrue(all(row['fit_mae_mV'] for row in table(HERE,'shape')))


if __name__=='__main__':
    unittest.main()
