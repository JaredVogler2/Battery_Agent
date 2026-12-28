from recent_history import *
byfile=[]
allpairs=defaultdict(list)
for k,a in histories():
    if k[0]!='HAIDI':continue
    info=dict(model=k[0],chamber=k[1],cell=k[2],trimmed=k[2]=='MRe013')
    for L in range(1,7):
        keep=[r for r in eval_file(k,a) if r['L']==L and r['selection']=='own' and r['features']in('V','VE')]
        assert keep[0]['bound_Wh']==keep[1]['bound_Wh'] and keep[0]['conflicts']==keep[1]['conflicts']
        cert=keep[0]
        info['e'+str(L)+'_Wh']=cert['bound_Wh']
        pairs=[]
        for i,j in combinations(range(L-1,len(a)),2):
            p,m=pair(a,i,j,L)
            if m['V']: pairs.append(p)
        assert all(p['meter_crit_pct'] <=D(1)for p in pairs)
        allpairs[L].extend((k,p)for p in pairs)
    byfile.append(info)
save('per_file',byfile)
for L in range(1,7):
    print('pairs',L,len(allpairs[L]))
    for mode in ('voltage','meter','plus1','plus1fixed','fixed'):
        results=[]
        for k,a in histories():
            if k[0]!='HAIDI':continue
            gaps=[]
            F={'voltage':L,'meter':L,'plus1':L+1,'plus1fixed':7,'fixed':7}[mode]
            for i,j in combinations(range(F-1,len(a)),2):
                extra=mode.startswith('plus1')
                if max(abs(a[i-d][0]-a[j-d][0])for d in range(L))>D('.002'):continue
                if mode!='voltage' and not all(99*max(a[i-d][1],a[j-d][1])<=101*min(a[i-d][1],a[j-d][1])for d in range(1,L+extra)):continue
                gaps.append(abs(a[i][2]-a[j][2])/2)
            results.append(max(gaps,default=D(0)))
        print(mode,sum(t>D('.25') for t in results),max(results))
print('max ratio',max((p['meter_crit_pct'],k,p['i'],p['j'],L) for L,listx in allpairs.items() for k,p in listx))
