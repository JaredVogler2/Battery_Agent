"""Offline tests on the bundled peak and median tables. See README for raw replay."""
from pathlib import Path
from statistics import mean
import sys
import unittest
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blind
import compare
import extract as src
import figure
import limit
import support
import timing
import transfer


class TestMethod(unittest.TestCase):
    def test_affine_rejection(self):
        for hz in (1,10):
            j = 150*hz
            y = [3.2+0.002*(k-j)/hz-0.008*(k>j) for k in range(300*hz)]
            raw, corrected = src.jumps(*src.local(y,j,hz),hz)
            self.assertLess(raw,0.008)
            self.assertAlmostEqual(corrected,0.008)
            a,b,c,d = src.spaced(y,j,hz,70)
            self.assertAlmostEqual(1.5*(b-c)+.5*(d-a),0.008)
            self.assertAlmostEqual(c,3.2+0.002*35.5-0.008)

    def test_exposure_and_source_guards(self):
        self.assertAlmostEqual(src.integrate([3,3.5,4],0,2,1),7/3600)
        with self.assertRaises(ValueError):
            src.uniform(([0,4],[3,4],[]),0,3,1)
        with self.assertRaises(ValueError):
            src.uniform(([1,2],[3,4],[]),0,1,1)
        with self.assertRaises(ValueError):
            blind.readout([0.]*61,[]).__next__()

    def test_two_channel_readout(self):
        # Construct ordinary current jumps and a separate downward voltage
        # step. No event times or calibration values given to readout.
        i = [5*((k//90)%2) if k<540 else 0 for k in range(2000)]
        y = [3.2+0.008*v-0.008*(850<=k<1450) for k,v in enumerate(i)]
        self.assertFalse(src.flat(i,90,10))
        out = list(blind.readout(y,i))
        for row in out:
            self.assertEqual(row['status'],'pair')
            self.assertAlmostEqual(row['on_mS'],1000/3.196)
            self.assertAlmostEqual(row['on_mS']+row['off_mS'],0.)
        quiet = list(blind.readout([3.2]*2000,i))
        self.assertTrue(all(r['status']=='quiet' for r in quiet))
        no_pulses = [3.2-.008*(850<=k<1450) for k in range(2000)]
        self.assertTrue(all(r['status']=='ambiguous' for r in blind.readout(no_pulses,[0]*2000)))

    def test_two_event_minimax(self):
        a,d=12.5,7.7
        err=limit.floor(a,d)
        for gain in [(a+d)/2]+[x/10 for x in range(1,500)]:
            self.assertGreaterEqual(max(abs(a/gain-1),abs(d/gain-1))+1e-12,err)
        self.assertAlmostEqual(a/((a+d)/2)-1,err)
        self.assertEqual(limit.floor(d,a),0)


class TestData(unittest.TestCase):
    def test_offline_replay(self):
        tables = compare.tables()
        tables.update(matched=list(transfer.matching()), ablation=list(transfer.ablation()),
                      limit=list(limit.limits(list(compare.read('wide')))))
        for label,rows in tables.items():
            self.assertEqual(src.serialize(rows),(src.HERE/(label+'.csv')).read_text(),label)
        for name,calculation in [('certificates',support.verify_bounds(list(compare.read('envelopes')))),
                                 ('annotation',timing.annotation(list(compare.read('timing_windows'))))]:
            rows,saved = list(calculation),list(compare.read(name))
            self.assertEqual(len(rows),len(saved))
            for r,s in zip(rows,saved):
                self.assertEqual(r.keys(),s.keys())
                for key,v in r.items():
                    if isinstance(v,str):
                        self.assertEqual(v,s[key])
                    else:
                        self.assertAlmostEqual(v,s[key],places=8)
        svg=(src.HERE/'replication.svg').read_text()
        self.assertEqual(figure.render(),svg)
        ElementTree.fromstring(svg)

    def test_primary_and_dynamic(self):
        rows = { (r['group'],r['spacing_s'],r['method'],r['calibration']): r
                for r in compare.read('scores') if r['shift']==0 }
        self.assertAlmostEqual(rows['rest',70,'joint','B2']['mae_mS'],18.6314474373)
        for h in (61,65,70,75):
            self.assertGreater(rows['rest',h,'joint','B2']['mae_mS'],
                               rows['rest',h,'pair','B2']['mae_mS'])
        self.assertAlmostEqual(rows['dynamic',0,'joint','B4']['mae_mS'],7.5613719482)
        self.assertGreater(rows['dynamic',0,'joint','B2']['mae_mS'],56)
        self.assertEqual(len(list(compare.read('pulses'))),59)
        self.assertTrue(all(r['delta_A']**2>=16 for r in compare.read('pulses')))

    def test_ambiguous_removal_sensitivity(self):
        for method,expected in [('pair',19.22669885),('joint',19.29039033)]:
            err = [abs(r['error_mS']) for r in compare.read('estimates')
                   if r['method']==method and r['spacing_s']==70 and not r['first_standard']
                   and (r['ohm'],r['sign'])!=(100,-1)]
            self.assertEqual(len(err),8)
            self.assertAlmostEqual(mean(err),expected)

    def test_scan(self):
        for estimate,t,extra in [('pair',1,246),('joint',1,26),('pair',2,155),('joint',2,0)]:
            rows = [r for r in compare.read('scans') if r['run'] in ('B3a','B3b','B4') and
                    r['threshold_mV']==t and r['method']==estimate]
            self.assertEqual(sum(r['found'] for r in rows),4)
            self.assertEqual(sum(r['unmatched'] for r in rows),extra)
        rows = [r for r in compare.read('certificates') if r['reference_s']=='none'
                and r['method']=='joint']
        self.assertEqual(len(rows),3)
        self.assertTrue(all(.08306<r['fixed_signed_margin_mV']<.08307 for r in rows))
        rows = [r for r in compare.read('blind') if r['method']=='joint']
        self.assertEqual([r['status'] for r in rows if r['threshold_mV']==2],['pair','pair','quiet'])
        self.assertTrue(all(r['status']=='ambiguous' for r in rows if r['threshold_mV']==1))
        for r in rows:
            if r['status']!='pair':
                continue
            p = [q for q in compare.read('prior_pulses') if q['run']==r['run'] and q['method']=='joint']
            self.assertEqual(len(p),2)
            self.assertAlmostEqual(r['on_mS'],max(q['estimate_mS'] for q in p))
            self.assertAlmostEqual(r['off_mS'],min(q['estimate_mS'] for q in p))
            self.assertAlmostEqual(r['on_mS']*r['Vh'],r['first_mAh'],places=7)

    def test_annotation(self):
        rows = [r for r in compare.read('annotation') if r['span_samples']==0]
        self.assertEqual([round(r['peak_s']) for r in rows],[4469,11674,15382,22528])
        self.assertEqual([r['correct_sign'] for r in rows],[1,1,1,0])
        self.assertEqual((rows[-1]['as_large'],rows[-1]['controls']),(34,87))

    def test_transfer_and_risk(self):
        keys=('run','ohm','sign','shift')
        reduced={tuple(r[k] for k in keys):r for r in compare.read('known') if r['spacing_s']==0}
        for row in compare.read('wide'):
            if abs(row['shift'])<=2:
                ref=reduced[tuple(row[k] for k in keys)]
                for k,v in row.items():
                    self.assertEqual(v,ref[k])
        rows=[r for r in compare.read('limit') if r['method']=='joint' and r['clock_s']==.5
              and r['sign']==1 and r['voltage_mV']==.1 and r['independent_R_fraction']==.05]
        self.assertAlmostEqual(rows[0]['relative_error_floor'],.1079820724)
        self.assertEqual(rows[1]['relative_error_floor'],0)


if __name__=='__main__':
    unittest.main()
