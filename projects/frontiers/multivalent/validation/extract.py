"""Optional SHA-256 verified replay. Nothing downloaded is saved by default."""

import argparse
import csv
import hashlib
from io import BytesIO
from pathlib import Path
import re
from urllib.request import urlopen

import numpy as np
from PIL import Image
import pymupdf


ROOT = Path(__file__).resolve().parent
SOURCES = {
    'ca28SI': (None, 'https://ndownloader.figshare.com/files/34002251',
               'c91e81c526374e1eb8d17cdf76e1e92562f08f385f9fc775de744de20850d838'),
    'zir': (None, 'https://www.osti.gov/servlets/purl/1466290',
            '6c2321a489933c83cdca3242e102e86cf7db439df6e9fd3a4962753321796915'),
    'vs4SI': (None, 'https://ndownloader.figshare.com/files/17385482',
              '0070702d7666feb9b07633e8c3f7408ffbbd7c287f94889fbbfb10ceb9ac5b85'),
    'yoo': ('PMC5569106', 'PMC5569106.1.pdf',
            'f97615ff90a2a5379c25b791ca354535d7401726324d9ca03fa809e2dc33b801'),
    'yooSI2': ('PMC5569106', '41467_2017_431_MOESM2_ESM.pdf',
               '5c805a71bf0d127c2450b80d13e23f495571a8bb166e6c583e382d04ae63bff1'),
    'dual': ('PMC10786895', 'PMC10786895.1.pdf',
             'f7965f99df3b6a4bba744eeb99a056090e0ec13110849ae75b956f90b5d8cda9'),
    'dualSI': ('PMC10786895', '41467_2023_44495_MOESM1_ESM.pdf',
               '6470ffb06b346879a877451743528a48f85c08313fa97001eb1cdbf87bc5e338'),
    'act': ('PMC11791179', 'PMC11791179.1.pdf',
            '35d5c53826c66a90248d39a1de1d79ffb3aebc742827882f3020a6d8287943a7'),
    'actSI': ('PMC11791179', '41467_2025_56556_MOESM1_ESM.pdf',
              '2739afddfb06299a8001ff936edf93b3d79d518c4a643c1ef8711ed7cad74a2f'),
}


def document(key, folder):
    pmc, filename, digest = SOURCES[key]
    if folder is not None:
        data = (folder / (key + '.pdf')).read_bytes()
    else:
        url = filename if pmc is None else f'https://pmc-oa-opendata.s3.amazonaws.com/{pmc}.1/{filename}'
        with urlopen(url, timeout=45) as response:
            data = response.read(8_000_000)
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError('Unexpected PDF for ' + key)
    return pymupdf.open(stream=data, filetype='pdf')


def values(pattern, page):
    match = re.search(pattern, ' '.join(page.get_text().split()))
    if not match:
        raise ValueError('Source mismatch on PDF page ' + str(page.number + 1))
    return list(map(float, match.groups()))


def yoo(obs, folder):
    with document('yooSI2', folder) as si:
        for j in (2, 3, 4):
            ratio, mg = values(r'PY14/THF ratio .*?\b' + str(j)
                               + r' (\d\.\d) (\d\.\d+) ', si[18])
            obs[f'Y{j}_Mg_per_Cl'] = ratio
            obs[f'Y{j}_Mg_per_Ti'] = mg
        obs['Y3_PY_per_Ti'], = values(r'TiS2\[\(PY14\)([0-9.]+)', si[19])
    with document('yoo', folder) as main:
        page = main[3]
        obs['Ydis_mA_g'], obs['Ychg_mA_g'] = values(
            r'(\d+) mA g–1 (\d+) mA g–1', page)
        shapes = page.get_drawings()
        # Page coordinates in points, y increases down. Labels in Fig. 3a.
        for label, j in [('stage0', 1), ('stage2', 5), ('stage3', 3),
                         ('stage4', 4), ('tick0', 36), ('tick80', 38),
                         ('tick110', 39), ('tick135', 44)]:
            r = shapes[j]['rect']
            if not 287 < r.x0 < 326 or not 1 <= r.width <= 4:
                raise ValueError('Unexpected geometry in Yoo Fig. 3a')
            obs['Y_' + label + '_pt'] = round((r.y0 + r.y1)/2, 3)
        # Independent vector turning points at the end of stages 3 and 4.
        segment = [item[-1] for item in shapes[61]['items']]
        obs['Y_turn3_pt'] = round(max(segment, key=lambda p: p.x).y, 3)
        obs['Y_turn4_pt'] = round(min(segment, key=lambda p: p.x).y, 3)


def roy(obs, folder):
    with document('dualSI', folder) as si:
        rows = re.findall(r'Mg([.\d]+) (?:Li([.\d]+) )?TiS([.\d]+)', ' '.join(
            si[11].get_text().split()))
        if len(rows) != 8:
            raise ValueError('Wrong number of samples in Roy SI Table 1')
        for (mg, li, s), state in zip(rows, ('Li1D', 'Mg1D', 'Li1C', 'Mg1C',
                                            'Li5D', 'Mg5D', 'Li5C', 'Mg5C')):
            obs['R' + state + '_Mg_Ti'] = float(mg)
            if li:
                obs['R' + state + '_Li_Ti'] = float(li)
            obs['R' + state + '_S_Ti'] = float(s)
        rows = re.findall(r'Mg([.\d]+) Na([.\d]+) TiS([.\d]+)', ' '.join(
            si[12].get_text().split()))
        if len(rows) != 4:
            raise ValueError('Wrong number of samples in Roy SI Table 2')
        for species, pair in zip(('Mg', 'Na', 'S'), zip(*rows[2:])):
            for endpoint, v in zip('DC', pair):
                obs['RNa1' + endpoint + '_' + species + '_Ti'] = float(v)
    with document('dual', folder) as main:
        obs['RLi1D_text_mAh_g'], obs['RMg1D_text_mAh_g'] = values(
            r'initial discharge capacity of ~(\d+) .*?initial discharge capacity of ca. (\d+)', main[2])
        obs['RLi1C_text_mAh_g'], obs['RMg1C_text_mAh_g'] = values(
            r'Mg systems were (\d+) mAh g–1 and (\d+)', main[2])
        obs['RNa1D_text_mAh_g'], obs['RNa1C_text_mAh_g'] = values(
            r'initial discharge capacity of ~(\d+).*?provided a charge capacity of ~(\d+) mAh', main[3])
        # Pixel windows avoid the legends. The rightmost dashed stroke can
        # fall short of the endpoint. Check two thresholds around the default.
        rgb = np.asarray(Image.open(BytesIO(main.extract_image(163)['image']))
                         .convert('RGB'), dtype=np.int16)[:432]
        r, g, b = rgb.transpose(2, 0, 1)
        for t in (45, 60, 80):
            black = (rgb.max(axis=2) < t) & (np.ptp(rgb, axis=2) < 20)
            purple = (r - g > t*0.9) & (b - g > t*0.9) & (abs(r-b) < 50)
            teal = (g - r > t*0.9) & (b - r > t*0.9) & (abs(g-b) < 50)
            for label, mask, left, cend, dend in [
                ('Li1', black, 300, 505, 620), ('Li5', purple, 300, 505, 620),
                ('Na1', black, 970, 1220, 1310),
                ('Mg1', black, 1590, 1800, 2000), ('Mg5', teal, 1590, 1800, 2000)
            ]:
                for state, y1, y2, right in [('C', 35, 76 if label == 'Na1' else 112, cend),
                                            ('D', 355, 426, dend)]:
                    x = np.where(mask[y1:y2, left:right])[1].max() + left
                    obs[f'R{label}{state}_x{t}_px'] = int(x)


def qu(obs, folder):
    with document('actSI', folder) as si:
        for key in ('ISEA', 'SIM'):
            f, cl, mg = values(key + r' (\S+) (\S+) (\S+)', si[27])
            for name, v in [('F', f), ('Cl', cl), ('Mg', mg)]:
                obs[f'Q{key}_{name}_atpct'] = v
    with document('act', folder) as main:
        obs['QMgTFSI2_mmol'], obs['QMgCl2_mmol'] = values(
            r'(\S+) mmol magnesium .*? and (\d) mmol MgCl2', main[7])


def comparators(obs, folder):
    with document('ca28SI', folder) as si:
        for key, label in [('pristine', 'Pristine electrode'), ('C1', '1st cycle charged'),
                           ('D1', '1st cycle discharged'), ('C2', '2nd cycle charged')]:
            ca, v, x = values(label + r' (\S+) (\S+) (\S+) 2 ', si[6])
            obs[f'J{key}_Ca_ppm'] = ca
            obs[f'J{key}_V_ppm'] = v
            obs[f'J{key}_Ca_V2'] = x
    with document('zir', folder) as d:
        block = ' '.join(d[10].get_text().split()).split('Partially Discharged,')[1]
        # Table 1 bottom. Each row contains XRD estimate(error), electrochemical
        # equivalent x tied to two electrons per Mg, and EDX estimate(error).
        rows = re.findall(r'(0[.]\d\d)\((\d)\) (0[.]\d\d) (0[.]\d\d)\((\d)\)', block)
        if len(rows) != 3:
            raise ValueError('Bonnick table mismatch')
        for label, row in zip(('partial', 'D', 'C'), rows):
            for k, raw in zip(('XRD','XRD_error','electrochem','EDX','EDX_error'), row):
                obs[f'Z_{label}_{k}'] = float(raw) / (100 if 'error' in k else 1)
    with document('vs4SI', folder) as si:
        row = values(r'Mg/V 2 4 ' + ' '.join([r'(\S+)']*6), si[4])
        for k, pair in zip(('Mg_Cl_EDS','Mg_Cl_ICP','Mg_V_ICP'), (row[:2],row[2:4],row[4:])):
            obs[f'V2_{k}'], obs[f'V4_{k}'] = pair


def replay(folder=None, write=False):
    obs = {}
    for extract in (yoo, roy, qu, comparators):
        extract(obs, folder)
    path = ROOT / 'observations.csv'
    if write:
        with path.open('w', newline='') as f:
            rows = csv.writer(f, lineterminator='\n')
            rows.writerow(['key', 'value'])
            rows.writerows(obs.items())
    with path.open() as f:
        saved = {x['key']: float(x['value']) for x in csv.DictReader(f)}
    if saved != obs:
        raise ValueError(f'Replay mismatch {set(saved.items()) ^ set(obs.items())}')
    return len(obs)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder', type=Path, help='Read local PDFs with keys as file stems')
    parser.add_argument('--write', action='store_true')
    opts = parser.parse_args()
    print(f'{replay(opts.folder, opts.write)} observations verified.')
