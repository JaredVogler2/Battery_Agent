// C12. Held-out-time comparison. All voltages use mV relative to the reading
// at 600 s. Models use only the first five samples and at most one later one.
'use strict';
const {parse,readTable,check,mean,peak,csv}=require('./particles.cjs');
const {sources}=require('./aged.cjs');
const {certify,times,verifyCandidates}=require('./timing_bounds.cjs');
function collect(root,early) {
    const files=sources(root);
    const records=Object.entries(files).filter(([p])=>!p.includes('Metadata'))
        .flatMap(([name,text])=>parse(text,name).rests).filter(r=>r.row.eligible);
    check(records.length===early.length,'same rests as C10');
    return records.map((r,id)=>{
        const e=early[id],base=r.early[4].v;
        check(['series','channel','nominal','pos','bin'].every(k=>e[k]===r.row[k]) &&
              Math.abs(1000*(r.target-base)-e.observed)<1e-6,'source identity');
        const row={id};
        for(let k=1;k<=30;k++){
            const t=k*120, a=r.restRows.reduce((x,y)=>Math.abs(y.t-t)<Math.abs(x.t-t)?y:x);
            if(k<=5) {
                check(Math.abs(e['s'+(k-1)]-a.t)<1e-6 &&
                      Math.abs(e['y'+(k-1)]-1000*(a.v-base))<1e-6,'early identity');
                continue;
            }
            const ok=Math.abs(a.t-t)<=.1;
            row['dt'+k]=ok?(a.t-t)*1000:'';
            if(k!==30)row['v'+k]=ok?1000*(a.v-base):'';
        }
        return row;
    });
}
function prepare(e,late) {
    const t=[0,e.s0,e.s1,e.s2,e.s3,e.s4];
    const y=[0,e.y0,e.y1,e.y2,e.y3,e.y4];
    for(let k=6;k<=30;k++){
        const dt=late['dt'+k];
        t.push(dt===''?null:120*k+dt/1000);
        y.push(k===30?e.observed:late['v'+k]);
    }
    check(t[30]!==null && t.slice(1).every((s,i)=>s===null?y[i+1]==='':
        Number.isFinite(y[i+1]) && Math.abs(s-120*(i+1))<=.100001),'sample time');
    return {id:late.id,file:e.series+e.channel,bin:e.bin,first:e.pos===1,t,y,complete:!t.includes(null)};
}
function drift(k,time) {
    // Supremum over all positive time constants of |d exp(-t/tau)/dt| is 1/(et).
    const nominal=120*k;
    return 200*Math.abs(nominal-time)/(Math.E*Math.min(nominal,time));
}
function forecast(r,plan) {
    const {ids,c,center,upper}=plan;
    const target=r.y[30],k=ids.at(-1),j=ids.at(-2);
    const estimate=c.reduce((s,v,i)=>s+v*r.y[ids[i]],center);
    const last=r.y[k];
    const line=last+(last-r.y[j])*(3600-r.t[k])/(r.t[k]-r.t[j]);
    const adjustment=c.reduce((s,v,i)=>s+Math.abs(v)*drift(ids[i],r.t[ids[i]]),drift(30,r.t[30]));
    const allowance=upper+.1+adjustment;
    return {id:r.id,file:r.file,bin:r.bin,first:r.first,complete:r.complete,estimate:estimate-target,
            last:last-target,line:line-target,allowance,excess:Math.abs(estimate-target)-allowance};
}

function model(record){
    const result=certify(record);
    check(record.uv===100,'primary tolerance');
    return {ids:times(record.minute/2),c:record.coeff.map(v=>v/1e12),
            center:-100*(result.lo+result.hi)/1e12,upper:result.upper_mV};
}
function metrics(rows,key) {
    const v=rows.map(r=>r[key]),a=v.map(Math.abs);
    return {method:key,n:v.length,bias:mean(v),mae:mean(a),worst:peak(a),within:a.filter(x=>x<=1).length};
}

// C13. Endpoint amplitude check and exploratory checks at other available times.
function audit(r) {
    const {t,y}=r;
    function amplitude(i,j){
        const ratio=t[i]/t[j];
        const contrast=(1-ratio)*ratio**(ratio/(1-ratio));
        return Math.max(0,y[i]-y[j]-.2)/contrast;
    }
    const a=amplitude(1,30);
    let required=0,rise=0,convex=0,pair='',triple='';
    for(let i=1;i<30;i++)if(t[i]!==null)for(let j=i+1;j<=30;j++)if(t[j]!==null){
        const v=amplitude(i,j);
        if(v>required){required=v;pair=i+'-'+j;}
        rise=Math.max(rise,y[j]-y[i]);
        for(let k=i+1;k<j;k++)if(t[k]!==null) {
            const chord=y[i]+(y[j]-y[i])*(t[k]-t[i])/(t[j]-t[i]);
            if(y[k]-chord>convex){convex=y[k]-chord;triple=i+'-'+k+'-'+j;}
        }
    }
    return {id:r.id,file:r.file,bin:r.bin,first:+r.first,drop:y[1]-y[30],endpoint_min:a,
        cap_fail:+(a>200.000001),pair_min:required,pair,pair_fail:+(required>200.000001),
        rise,rise_fail:+(rise>.200001),above_chord:convex,triple,convex_fail:+(convex>.200001)};
}
function compare(rows,records) {
    const primary=records.filter(r=>r.uv===100);
    const crossing=primary.find(r=>certify(r).decision==='within').minute;
    const files=[...new Set(rows.map(r=>r.file))];
    const bins=[...new Set(rows.map(r=>r.bin))].sort((a,b)=>a-b);
    const groups={all:()=>true};
    for(const file of files)groups[file]=r=>r.file===file;
    for(const bin of bins)groups['bin'+bin]=r=>r.bin===bin;
    const summary=[],errors=[],violations=[],gates=[];
    for(const record of primary){
        const {minute}=record,m=model(record);
        const fits=rows.filter(r=>r.t[m.ids.at(-1)]!==null).map(r=>forecast(r,m));
        const flags=fits.filter(r=>r.excess>1e-6);
        for(const f of flags)violations.push({minute,id:f.id,file:f.file,error:f.estimate,
            allowance:f.allowance,excess:f.excess});
        if(minute===crossing)for(const f of fits)errors.push(f);
        for(const cohort of ['complete','available'])for(const [group,include] of Object.entries(groups)){
            const subset=fits.filter(r=>include(r) && (cohort==='available' || r.complete));
            const [test,last,line]=['estimate','last','line'].map(k=>metrics(subset,k));
            for(const item of [test,last,line]) {
                const {method,n,bias,mae,worst,within}=item;
                const id=subset.find(r=>Math.abs(r[method])===worst).id;
                summary.push({minute,cohort,group,method,n,bias,mae,worst,id,within,fraction:within/n,
                    violations:method==='estimate'?subset.filter(r=>r.excess>1e-6).length:''});
            }
            if(minute===crossing && files.includes(group)){
                const max_pass=test.worst<=1,mae_pass=test.mae<=.8*Math.min(last.mae,line.mae);
                gates.push({minute,cohort,group,n:test.n,worst:test.worst,mae:test.mae,
                    last:last.mae,line:line.mae,max_pass,mae_pass,pass:max_pass && mae_pass});
            }
        }
    }
    check(gates.length===14 && gates.every(r=>r.max_pass) && !gates.some(r=>r.pass),'C12 gates');
    check(errors.length===248 && violations.map(r=>r.id).join(',')==='203,239,203,203','model audit');
    return {summary,errors,violations,gates};
}
function tests() {
    // Predictions must be invariant to a common change of voltage reference.
    const t=Array.from({length:31},(_,k)=>120*k);
    const m={ids:[1,2,3,4,5],c:[0,0,0,-1,2],center:0,upper:1};
    const a=forecast({t,y:t},m),b=forecast({t,y:t.map(v=>v+2345)},m);
    check(a.estimate===b.estimate && a.line===0 && b.line===0 && a.last===-3000,'affine control');
    check(a.allowance===1.1 && drift(1,119.9)>0,'endpoint and drift');
    const falling=t.map(s=>200*Math.exp(-s/600)),x=audit({t,y:falling});
    check(!x.cap_fail && !x.pair_fail && !x.rise_fail && !x.convex_fail,'single exponential');
}

function figure(limits,summary){
    const ink='#15314a',slate='#455e70',teal='#00756d',rust='#ab4024',line='#ccd9de';
    const svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="510" viewBox="0 0 1080 510" role="img" aria-labelledby="title desc">',
        '<title id="title">When does one extra voltage reading suffice?</title>',
        '<desc id="desc">The model first guarantees one millivolt at 58 minutes for 0.1 mV noise. At that time the estimator lowers the maximum observed error and increases mean absolute error relative to both controls.</desc>',
        '<rect width="1080" height="510" fill="#fbfcfa"/>','<g font-family="sans-serif">'];
    function label(x,y,s,size=14,color=ink,anchor='start',weight=400){
        svg.push('<text x="'+x+'" y="'+y+'" text-anchor="'+anchor+'" font-size="'+size+
                 '" font-weight="'+weight+'" fill="'+color+'">'+s+'</text>');
    }
    function rule(x,y,u,v,color=line,dash=''){
        svg.push('<line x1="'+x+'" y1="'+y+'" x2="'+u+'" y2="'+v+'" stroke="'+color+
            '" stroke-width="1.3"'+(dash?' stroke-dasharray="'+dash+'"':'')+'/>');
    }
    label(32,39,'One more reading before the hour',26,ink,'start',700);
    label(32,67,'All forecasts start with 2, 4, 6, 8 and 10 minute readings. The target is the voltage at 60 minutes.',16,slate);
    rule(32,83,1048,83);
    label(32,116,'A   Model error bound',19,ink,'start',700);
    label(32,141,'Worst case in mV on a log scale, by input tolerance',14,slate);
    const X=t=>76+9.45*(t-12),Y=e=>401-235*Math.log(e/.45)/Math.log(45/.45);
    for(const tick of [.5,1,2,5,10,20,40]){
        rule(76,Y(tick),514,Y(tick),tick===1?ink:line,tick===1?'5 4':'');
        label(66,Y(tick)+5,tick,13,slate,'end');
    }
    for(const t of [12,20,30,40,50,58])label(X(t),420,t,13,slate,'middle');
    label(294,443,'Minute of extra reading',14,ink,'middle');
    [50,100,250,500].forEach((u,i)=>{
        const color=['#7051a4',teal,rust,'#936605'][i];
        const rows=limits.filter(r=>r.uv===u && r.minute);
        const pts=rows.map(r=>X(r.minute).toFixed(2)+','+Y(r.upper_mV).toFixed(2));
        svg.push('<polyline points="'+pts.join(' ')+'" fill="none" stroke="'+color+
            '" stroke-width="'+(u===100?3.4:2)+'" stroke-linejoin="round"/>');
        const end=rows.at(-1);
        svg.push('<circle cx="'+X(58)+'" cy="'+Y(end.upper_mV)+'" r="3" fill="'+color+'"/>');
        const x=36+i*128;
        rule(x,474,x+21,474,color);
        label(x+28,479,'±'+u/1000+' mV',14,color);
    });
    rule(548,108,548,482);
    label(576,116,'B   Measured errors at 58 minutes',19,ink,'start',700);
    label(576,141,'247 complete rests, errors in mV',14,slate);
    const names={estimate:'Model',last:'Last value',line:'Straight line'};
    const items=summary.filter(r=>r.cohort==='complete' && r.group==='all' && r.minute===58);
    for(const tick of [0,1,2,3]){
        const x=689+tick*103;
        rule(x,166,x,400,tick===1?ink:line,tick===1?'5 4':'');
        label(x,420,tick,13,slate,'middle');
    }
    items.forEach((r,i)=>{
        const y=182+80*i;
        label(576,y+23,names[r.method],15);
        for(const [v,d,color] of [[r.mae,0,teal],[r.worst,24,rust]]){
            svg.push('<rect x="689" y="'+(y+d)+'" width="'+(103*v).toFixed(2)+'" height="15" fill="'+color+'"/>');
            label(696+103*v,y+d+13,v.toFixed(3),14,color);
        }
    });
    label(689,444,'Dashed lines mark 1 mV.',14,slate);
    label(576,479,'■  Mean absolute error',15,teal);
    label(807,479,'■  Maximum absolute error',15,rust);
    return svg.concat('</g>','</svg>','').join('\n');
}

function main(args) {
    const fs=require('node:fs'),path=require('node:path');
    const write=args.at(-1)==='--write';
    if(write)args.pop();
    check(!args.length || (args.length===2 && args[0]==='--source'),
        'usage: node timing.cjs [--source ROOT] [--write]');
    tests();
    const file=k=>path.join(__dirname,'..','results',k);
    const read=k=>fs.readFileSync(file(k),'utf8').replace(/\r\n/g,'\n');
    const records=JSON.parse(read('timing_candidates.json'));
    const {limits}=verifyCandidates(records);
    const early=readTable(read('ambiguity_samples.csv')),pending={};
    if(args.length)pending['timing_samples.csv']=csv(collect(args[1],early));
    const late=readTable(pending['timing_samples.csv']??read('timing_samples.csv'));
    check(early.length===248 && late.length===early.length && late.every((r,i)=>r.id===i),'cohort');
    const rows=early.map((e,i)=>prepare(e,late[i]));
    const missing=rows.flatMap(r=>r.t.flatMap((v,k)=>v===null?[2*k]:[]));
    check(rows.filter(r=>r.complete).length===247 && missing.join(',')==='16,46','missing times');
    const result=compare(rows,records.fixed);
    const caps=rows.map(audit);
    check(caps.filter(r=>r.cap_fail).map(r=>r.id).join(',')==='96,131,167,203,239' &&
          caps.every(r=>r.cap_fail===r.pair_fail && !r.rise_fail && !r.convex_fail),'shape checks');
    for(const [name,values] of Object.entries({...result,caps}))pending['timing_'+name+'.csv']=csv(values);
    pending['timing.svg']=figure(limits,result.summary);
    for(const [name,value] of Object.entries(pending)){
        if(write)fs.writeFileSync(file(name),value);
        else check(read(name)===value,'stale output '+name);
    }
    console.log('Checked 247 complete and 248 total rests. Zero of seven files passed both forecast criteria.');
}
module.exports={prepare};
if(require.main===module)main(process.argv.slice(2));
