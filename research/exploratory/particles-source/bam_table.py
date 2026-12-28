"""Table 7, Recknagel et al., 2025. CC BY 4.0. DOI 10.1007/s00216-025-05766-7."""
import csv, pathlib, hashlib, statistics, urllib.request, xml.etree.ElementTree as et
url="https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12003504/fullTextXML"
path=pathlib.Path("12003504.xml")
if not path.exists():
    path.write_bytes(urllib.request.urlopen(url,timeout=40).read())
tree=et.parse(path)
table=tree.find(".//table-wrap[@id='Tab7']")
rows=[["".join(y.itertext()).strip() for y in tr] for tr in table.iter("tr")]
assert rows[0]==["Line no","d10","d50","d90"] and len(rows)==10
vals=rows[1:8]
for i,(line,p10,p50,p90) in enumerate(vals,1):
    assert i==int(line) and 0<float(p10)<float(p50)<float(p90)
for j,col in enumerate(list(zip(*vals))[1:],1):
    ys=list(map(float,col))
    print(j,statistics.mean(ys),statistics.stdev(ys),rows[8][j],rows[9][j])
    # Reported means and individual lines independently displayed to 0.01 µm.
    assert abs(statistics.mean(ys)-float(rows[8][j]))<=0.0101
    assert round(statistics.stdev(ys),2)==float(rows[9][j])
out=pathlib.Path("bam_s014_table7.csv")
with out.open('w',newline='') as fp:
    csv.writer(fp,lineterminator='\n').writerows([['line_no','d10_um','d50_um','d90_um'],*vals])
for p in (path,out):
    print(p,hashlib.sha256(p.read_bytes()).hexdigest())
