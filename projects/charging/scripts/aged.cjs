// C09: April measurements with frozen January model selections.
'use strict';
const {parse,chargeCheck,check,mean,median,peak,sum,csv,readTable,metrics,fast,levels,
       pulseFits,simpleFits,inputs}=require('./particles.cjs');
const april={
    "figures/SI/cell_char/2019-04-19-GITT_aged_CH34.csv": "c1cbea1d91f5cbe944c4d237baaeacf37b9bd0bf",
    "figures/SI/cell_char/unused/2019-04-19-GITT_aged_CH33.csv": "8c83c115adfdc7c06c9930405049527ec69d0944",
    "figures/SI/cell_char/unused/2019-04-19-GITT_aged_CH33_Metadata.csv": "f252fd974c37ca747ed3797e5f7dacfa2134d619",
    "figures/SI/cell_char/unused/2019-04-19-GITT_aged_CH34_Metadata.csv": "f0c51509f283be367141ef1c1f5180b204f40641"
};
const primary=['sphere','history','exponential','planar','log','inverse','last','state'];

function clocks(file,raw,metadata) {
    const rows=raw.trim().split(/\r?\n/).slice(1).map(l=>l.split(','));
    const first=rows[0], last=rows.at(-1);
    const offsets=rows.map(a=>+a[2]-a[1]);
    const temp=rows.filter(a=>a[14].trim()!=='' && Number.isFinite(+a[14])).map(a=>+a[14]);
    // The fields used here precede the first quoted field of the metadata.
    const meta=metadata.trim().split(/\r?\n/)[1].split(',');
    check(rows.every((a,i)=>i===0 || +a[1]>=(+rows[i-1][1])),'clock order');
    const channel=+file.match(/CH(\d+)\.csv/)[1];
    return {channel,n:rows.length,elapsed_s:+last[1],wall_span_s:+last[2]-first[2],
        clock_spread_s:Math.max(...offsets)-Math.min(...offsets),
        first_minus_meta_s:+first[2]-meta[4],last_minus_meta_s:+last[2]-meta[7],
        temperature_n:temp.length,min_C:Math.min(...temp),max_C:Math.max(...temp)};
}

function evaluate(files,jan,calibration) {
    const errors=[];
    for(const r of files.flatMap(f=>f.rests)) {
        const {channel,nominal,pos,rate,eligible}=r.row;
        if(!eligible)continue;
        const prior=jan.filter(e=>e.minutes===10 && e.soc===nominal && e.rate===rate);
        const fits={...simpleFits(r),sphere:pulseFits(r,420).sphere,history:pulseFits(r,510).history,
                    exponential:pulseFits(r,300).exponential};
        const row={channel,nominal,pos,rate,references:prior.length};
        for (const [k,v] of Object.entries(fits))row[k]=1000*(v-r.target);
        row.state=row.last+calibration.find(c=>c.level===nominal).shift_mV;
        row.position=prior.length?row.last-median(prior.map(e=>e.last)):'';
        errors.push(row);
    }
    return errors;
}

function score(rows) {
    const results=[],omissions=[],gates=[],paired=[];
    for (const channel of [34,33]) {
        const data=rows.filter(r=>r.channel===channel);
        const shared=data.filter(r=>r.position!=='');
        check(data.length===36 && shared.length===35,'April coverage');
        const groups=[['all',data],['matched',shared],['first',data.filter(r=>r.pos===1)],
                      ['later',data.filter(r=>r.pos!==1)],...levels.map(n=>['label_'+n,data.filter(r=>r.nominal===n)])];
        for (const [sample,sub] of groups) {
            const names=sample==='matched'?[...primary,'position']:primary;
            for(const key of names)results.push({channel,sample,...metrics(sub,key)});
        }
        const decide=sub=>{
            const [s,...others]=primary.map(k=>metrics(sub,k));
            const best=others.sort((a,b)=>a.mae-b.mae)[0];
            return {channel,n:s.n,mae:s.mae,worst:s.worst,best:best.method,best_mae:best.mae,
                    mean_pass:s.mae<=1,max_pass:s.worst<=3,gain_pass:s.mae<=.8*best.mae};
        };
        gates.push(decide(data));
        for(const rate of fast)omissions.push({...decide(data.filter(r=>r.rate!==rate)),excluded:rate});
    }
    for (const r of rows.filter(r=>r.channel===34)) {
        const b=rows.find(t=>t.channel===33 && t.nominal===r.nominal && t.pos===r.pos);
        paired.push({nominal:r.nominal,pos:r.pos,rate:r.rate,drop_difference_mV:r.last-b.last});
    }
    return {results,omissions,gates,paired};
}

function sources(root,includeSlow=true){
    const fs=require('node:fs'), path=require('node:path'), {createHash}=require('node:crypto');
    const data={};
    for(const [name,id] of Object.entries({...inputs,...april})) {
        if(!includeSlow && name.includes('slow'))continue;
        const d=fs.readFileSync(path.join(root,name));
        const digest=createHash('sha1').update('blob '+d.length+'\0').update(d).digest('hex');
        check(digest===id,'archive mismatch '+name);
        data[name]=d.toString('utf8');
    }
    return data;
}
function auditReturns(rows) {
    return rows.map(r=>{
        const predicted=Math.max(0,220-r.pre_discharge_mAh);
        return {series:r.series,channel:r.channel,initial_mAh:r.pre_discharge_mAh,
                removed_mAh:r.return_mAh,predicted_mAh:predicted,error_mAh:predicted-r.return_mAh};
    });
}

function main(args){
    const fs=require('node:fs'), path=require('node:path');
    const write=args.includes('--write');
    args=args.filter(x=>x!=='--write');
    check(!args.length || (args.length===2 && args[0]==='--source'),'usage: node aged.cjs [--source ROOT] [--write]');
    const dir=path.join(__dirname,'..','results');
    const key=k=>path.join(dir,'aged_'+k+'.csv');
    const pending=new Map();
    function table(k){return readTable(pending.get(key(k))??fs.readFileSync(key(k),'utf8'));}
    const read=k=>readTable(fs.readFileSync(path.join(dir,k),'utf8'));
    if(args.length) {
        const all=sources(args[1],false);
        const files=[],timing=[],jan=[];
        for(const [name,raw] of Object.entries(all)) {
            if (name.includes('Metadata'))continue;
            const f=parse(raw,name);
            if(name.includes('aged')) {
                files.push(f);
                const c=f.audit.channel;
                timing.push(clocks(name,raw,all[Object.keys(all).find(k=>k.includes('CH'+c+'_Metadata'))]));
            } else {
                for(const r of f.rests.filter(r=>r.row.eligible))jan.push({
                    soc:r.row.nominal,minutes:10,rate:r.row.rate,last:1000*(r.early[4].v-r.target)
                });
            }
        }
        const calibration=read('particle_calibration.csv');
        check(jan.length===69 && calibration.length===4 && levels.every(level=>
            Math.abs(calibration.find(r=>r.level===level).shift_mV+
                     median(jan.filter(r=>r.soc===level).map(r=>r.last)))<1e-6),'January calibration');
        const data={positions:files.flatMap(f=>f.rests.map(r=>r.row)),audit:files.map(f=>f.audit),
            voltage:files.flatMap(f=>f.ranges),timing,errors:evaluate(files,jan,calibration)};
        for(const [k,v] of Object.entries(data))pending.set(key(k),csv(v));
    }
    const counts=chargeCheck(table('audit'),table('positions')),stats=score(table('errors'));
    const returns=auditReturns([...read('particle_counts.csv'),...counts]);
    check(counts.length===2 && counts.every(r=>r.flagged===0 && r.eligible===36 &&
          r.later_min_pp>2 && r.later_max_pp<4 && r.counter_max_mAh<.2),'charge audit');
    check(stats.gates.every(r=>!r.mean_pass && !r.max_pass && !r.gain_pass),'transfer decision');
    for(const [k,v] of Object.entries({counts,returns,...stats}))pending.set(key(k),csv(v));
    for(const [name,value] of pending) {
        if(write)fs.writeFileSync(name,value);
        else check(fs.readFileSync(name,'utf8').replace(/\r\n/g,'\n')===value,'stale output '+name);
    }
    console.log((write?'Wrote ':'Verified ')+pending.size+' outputs from two April channels.');
}
module.exports={sources};
if(require.main===module)main(process.argv.slice(2));
