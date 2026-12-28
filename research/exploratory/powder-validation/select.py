import glob,json,re
papers={r['pmcid']:r for f in glob.glob("qp*.json") for r in json.load(open(f)) if r.get("pmcid")}
selected={i:r for i,r in papers.items() if re.search("anodes?|cathodes?|electrode|batter|NMC|NCM|graphite|delithiation|charging|lithiation|silicon",r['title'],re.I) and not re.search('membrane|sensor|fuels?|sulfur|anode.free|carbon dioxide|CO2|zinc.air|metal anodes|polymer|graphene|electrocatal|electrolys|water splitting|cement|soil|copper|corrosion|solid electrolyte interphase|supercapacitor|adsorption|wastewater|organic electrode',r['title'],re.I)}
print(len(papers),len(selected))
for i,r in selected.items(): print(i,r.get('doi'),r['title'][:85])
json.dump(selected,open("selected.json","w"))
