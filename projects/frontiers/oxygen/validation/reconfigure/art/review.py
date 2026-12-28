"""Extract selected claims. Compare a second transcription. Verify cited scans."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import sys

from landscape import HERE, SOURCE
sys.path.insert(0, str(SOURCE))
from catalog import check
from compare import key, load_page, reorder
from extract import claims, digest, identifier
from documents import frames, retrieve
from screen import signature

OXIDE = HERE.parents[1]/'redox'/'tungsten'
SCAN = 'https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/'
EU = ('https://data.epo.org/publication-server/rest/v1.2/'
      'publication-dates/20221102/patents/EP3576193NWB1/document.pdf')
IMAGES = {HERE: {'20230336015': [67], '20240063642': [15]},
          OXIDE: {'11289695': [13], '11532815': [12, 13], '20250105270': [10, 11],
                  'ep3576193': [], '11424448': [18,19,20], '20230231125': [11],
                  '11437609': [9, 10], '12785091': [12], '11152617': [13]}}


def read(base, name):
    with (base/name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def index(base):
    hits = {}
    for name in ['matches.csv'] + (['variants.csv'] if base == OXIDE else []):
        for item in read(base, name):
            pub = item['publication']
            if pub in hits:
                check(item['sha256'] == hits[pub]['sha256'], 'source changed')
            hits[pub] = item
    return hits


def select(base, paths):
    hits = index(base)
    yield ['publication','official','published','claim','sha256','link','transcription']
    for entry in read(base, 'selection.csv'):
        pub = entry['publication']
        name, number = identifier(pub)
        path = next(root/(pub+'.json') for root in paths if (root/(pub+'.json')).exists())
        record = json.loads(path.read_text())
        check(record[0] == pub and signature(record) == hits[pub]['sha256'], pub)
        sections = claims(record[2])
        for n in map(int, entry['claims'].split()):
            line = sections[n]
            yield [pub, name, record[3], n, digest(line),
                   'https://patents.justia.com/patent/'+number, line]


def compare(base, cache, fetch=False):
    sources = {}
    yield ['publication','claim','status','first_chars','second_chars','second_key_sha256']
    for item in read(base, 'selected.csv'):
        pub = item['publication']
        if pub not in sources:
            info = dict(patgr_publication=pub, link=item['link'])
            sources[pub] = load_page(cache, info, fetch)
        n = int(item['claim'])
        a = key(item['transcription'])
        b = sources[pub].get(n, '')
        status = ('unread' if not b else 'same' if a == b else
                  'order' if reorder(a,b) else 'different')
        yield [pub, n, status, len(a), len(b), digest(b) if b else '']


def scans(base, cache, fetch=False):
    yield ['file','url','pdf_or_page','width','height','sha256']
    for number, pages in IMAGES[base].items():
        url = EU if number == 'ep3576193' else SCAN+number
        f = cache/(number+'.pdf')
        if fetch and not f.exists():
            f.write_bytes(retrieve(url))
        data = f.read_bytes()
        check(data.startswith(b'%PDF') and b'%%EOF' in data[-256:], 'incomplete document')
        if not pages:
            yield [f.name, url, 'file', '', '', sha256(data).hexdigest()]
        else:
            imgs = list(frames(data))
            check(len(imgs)==data.count(b'/Subtype /Image'), 'check scan order')
            for page in pages:
                yield [f.name, url, page, *imgs[page-1]]


def verify(base, name, rows, write=False):
    out = StringIO()
    w = csv.writer(out, lineterminator='\n')
    w.writerows(rows)
    dest = base/name
    if write:
        dest.write_text(out.getvalue(), encoding='utf-8')
    check(dest.read_text(encoding='utf-8') == out.getvalue(), 'changed '+str(dest))
    stored = read(base,name)
    print(base.name, name, len(stored),
          dict(Counter(r['status'] for r in stored)) if name=='comparison.csv' else '')


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--oxide', action='store_true', help='check tungsten instead of switching')
    args.add_argument('--claims', type=Path, nargs='+')
    args.add_argument('--documents', type=Path)
    args.add_argument('--fetch', action='store_true')
    args.add_argument('--write', action='store_true')
    a = args.parse_args()
    base = OXIDE if a.oxide else HERE
    if a.claims:
        verify(base, 'selected.csv', select(base,a.claims),a.write)
    if a.documents:
        if a.fetch:
            a.documents.mkdir(exist_ok=True,parents=True)
        verify(base, 'comparison.csv', compare(base,a.documents,a.fetch),a.write)
        verify(base, 'pages.csv', scans(base,a.documents,a.fetch),a.write)
    if not (a.claims or a.documents):
        args.error('provide --claims and/or --documents')
