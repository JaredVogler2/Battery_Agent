"""Check selected family links and historical event rows against Google Patents."""
import argparse
import csv
import hashlib
from pathlib import Path
from urllib.request import urlopen

from review import HERE, OXIDE, read, verify

GROUPS = {
    HERE: ('US20230336015A1 US20240063642A1 WO2024039738A1 US10305298B2 US10074997B2'),
    OXIDE: ('US20250105270A1 CN119673984A DE102023131742A1 '
            'US20230231125A1 US12785091B2 WO2021246830A1 '
            'US11532815B2 US11152617B2 EP3522272B1 WO2018160023A1 '
            'US11424448B2 US11777090B2 WO2019004148A1 '
            'US11289695B2 EP3576193B1 US11437609B2'),
}
EVENTS = {
    'US20250105270A1': ('2026-12-01','STPP','FINAL REJECTION MAILED'),
    'US20230336015A1': ('2026-09-19','STCB','ABANDONED -- FAILURE TO RESPOND TO AN OFFICE ACTION'),
    'US20240063642A1': ('2026-07-21','STPP','NON FINAL ACTION MAILED'),
    'US20230231125A1': ('2026-10-21','STCF','PATENTED CASE'),
}
RELATIONS = ('pubs','parentApps','childApps','docdbFamily','countryStatus')


def url(key):
    return 'https://patents.google.com/patent/'+key+'/en'


def digest(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def families(base, cache, fetch=False):
    from lxml import html
    yield ['publication','link','application','first_priority_indexed','published',
           'date','code','event','event_row_sha256','claims_block_sha256',*RELATIONS]
    pubs = GROUPS[base].split()
    for key in pubs:
        p = cache/('gc'+key+'.html')
        if not p.exists() and fetch:
            with urlopen(url(key),timeout=90) as f:
                p.write_bytes(f.read())
        d = html.fromstring(p.read_bytes().decode('utf-8'))
        def find(tag):
            return d.xpath('//*[@itemprop="'+tag+'"]')
        def value(tag):
            return ' '.join(find(tag)[0].text_content().split())
        def links(tag):
            references = {a.split('/')[2] for item in find(tag) if item.tag=='tr'
                          for a in item.xpath('.//a/@href') if a.startswith('/patent/')}
            return ' '.join(sorted(references.intersection(pubs)-{key}))
        event = ['','','','']
        if key in EVENTS:
            day,code,note = EVENTS[key]
            rows = [' '.join(el.text_content().split()) for el in find('legalEvents')
                    if el.tag=='tr']
            row, = [s for s in rows if s.startswith(day+' '+code+' ') and note in s]
            event = [day,code,note,digest(row)]
        yield [key,url(key),value('applicationNumber'),value('priorityDate'),
               value('publicationDate'),*event,digest(value('claims')),
               *(links(tag) for tag in RELATIONS)]


def check(test,base):
    pubs=GROUPS[base].split()
    rows=read(base,'families.csv')
    test.assertEqual([r['publication'] for r in rows],pubs)
    for r in rows:
        k=r['publication']
        test.assertEqual(r['link'],url(k))
        test.assertTrue(r['first_priority_indexed']<=r['published']<='2026-12-28')
        test.assertEqual(len(r['claims_block_sha256']),64)
        test.assertEqual((r['date'],r['code'],r['event']),EVENTS.get(k,('','','')))
        test.assertEqual(len(r['event_row_sha256']),64*int(k in EVENTS))
        for key in RELATIONS:
            test.assertTrue(set(r[key].split()) <= set(pubs) - {k})


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('cache',type=Path)
    p.add_argument('--write',action='store_true')
    p.add_argument('--fetch',action='store_true')
    p.add_argument('--oxide',action='store_true')
    args=p.parse_args()
    dest=OXIDE if args.oxide else HERE
    verify(dest,'families.csv',families(dest,args.cache,args.fetch),args.write)
