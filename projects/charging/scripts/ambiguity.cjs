// C10. Nonnegative sums of at most two decays. Voltages use mV relative to
// the observed ten-minute voltage. Time constants and elapsed times use seconds.
'use strict';
const {check,median,peak,sum,csv,readTable,parse}=require('./particles.cjs');
const delays=[60,120,180,240,360,480,600,900,1200,1800,3600,7200,14400];
const budgets=[.05,.1,.25,.5];
const amplitude=200;
function rangeForPair(y,x,z,budget) {
    // Intersect triples of active planes in (intercept, amplitude1, amplitude2).
    // Margins ensure that serialized witnesses still pass the original caps.
    const tol=budget-1e-6, A=amplitude-1e-6;
    const p=[[0,1,0,0],[0,0,1,0],[0,1,1,A]];
    for(let i=0;i<5;i++)p.push([1,x[i],z[i],y[i]-tol],[1,x[i],z[i],y[i]+tol]);
    let lo=null,hi=null;
    for(let i=0;i<p.length-2;i++)for(let j=i+1;j<p.length-1;j++){
        const a=p[i],b=p[j];
        const u=a[1]*b[2]-a[2]*b[1], v=a[2]*b[0]-a[0]*b[2], w=a[0]*b[1]-a[1]*b[0];
        for(let k=j+1;k<p.length;k++){
            const c=p[k], det=u*c[0]+v*c[1]+w*c[2];
            if(Math.abs(det)<1e-15)continue;
            const f=(v*c[3]+(b[2]*c[0]-b[0]*c[2])*a[3]+(c[2]*a[0]-c[0]*a[2])*b[3])/det;
            const g=(w*c[3]+(b[0]*c[1]-b[1]*c[0])*a[3]+(c[0]*a[1]-c[1]*a[0])*b[3])/det;
            if(f< -1e-8 || g< -1e-8 || f+g>A+1e-8)continue;
            const d=(u*c[3]+(b[1]*c[2]-b[2]*c[1])*a[3]+(c[1]*a[2]-c[2]*a[1])*b[3])/det;
            const m=Math.max(0,f), n=Math.max(0,g);
            let allowed=true;
            for(let h=0;h<5;h++)if(Math.abs(d+m*x[h]+n*z[h]-y[h])>tol+1e-8){allowed=false;break;}
            if(!allowed)continue;
            const end=d+m*x[5]+n*z[5];
            if(lo===null||end<lo.end)lo={d,m,n,end};
            if(hi===null||end>hi.end)hi={d,m,n,end};
        }
    }
    return lo===null?null:{lo,hi};
}

function centered(rests) {
    return rests.filter(r=>r.row.eligible).map(r=>{
        const {series,channel,nominal,pos,bin}=r.row;
        const row={series,channel,nominal,pos,bin};
        const last=r.early[4].v;
        r.early.forEach((p,i)=>{row['s'+i]=p.t;row['y'+i]=1000*(p.v-last);});
        row.observed=1000*(r.target-last);
        return row;
    });
}
function data(row) {
    const t=[row.s0,row.s1,row.s2,row.s3,row.s4,3600], y=[row.y0,row.y1,row.y2,row.y3,row.y4];
    check(y[4]===0 && t.slice(0,5).every((v,i)=>Math.abs(v-120*(i+1))<=.100001),'time or centering');
    return {t,y};
}
function solutions(t,y,budget) {
    const exp=delays.map(s=>t.map(v=>Math.exp(-v/s)));
    const ranges=[];
    for(let i=0;i<delays.length;i++)for(let j=i+1;j<delays.length;j++){
        const r=rangeForPair(y,exp[i],exp[j],budget);
        if(r)ranges.push({...r,a:delays[i],b:delays[j]});
    }
    return ranges;
}
function analyze(rows) {
    const witnesses=[],cases=[];
    for(const [id,r] of rows.entries())for(const tol of budgets) {
        const {t,y}=data(r), ranges=solutions(t,y,tol);
        const shorter=ranges.filter(p=>p.b<=3600);
        const short_gap=shorter.length?Math.max(...shorter.map(p=>p.hi.end))-Math.min(...shorter.map(p=>p.lo.end)):'';
        const entry={id,tol,pairs:ranges.length,gap:'',min_mV:'',max_mV:'',compatible:'',short_gap};
        if(ranges.length) {
            const min=ranges.reduce((v,p)=>p.lo.end<v.lo.end?p:v);
            const max=ranges.reduce((v,p)=>p.hi.end>v.hi.end?p:v);
            entry.min_mV=min.lo.end;
            entry.max_mV=max.hi.end;
            entry.gap=max.hi.end-min.lo.end;
            // For fixed time constants the feasible set is convex. Compare with
            // the union of its separate intervals, never fill in gaps between pairs.
            entry.compatible=+ranges.some(p=>p.lo.end<=r.observed+tol && p.hi.end>=r.observed-tol);
            for(const [side,pair] of [['lo',min],['hi',max]]) {
                const {a,b}=pair,{d,m,n}=pair[side];
                witnesses.push({id,tol,side,a,b,d,m,n});
            }
        }
        cases.push(entry);
    }
    return {cases,witnesses};
}

// Separate feasibility test. Eliminate the common intercept by comparing every
// pair of residuals and clip the amplitude triangle. Use the unshrunk tolerance.
function feasible(r,tol,late) {
    const {t,y}=data(r);
    if(late)y.push(r.observed);
    const exp=delays.map(k=>t.map(v=>Math.exp(-v/k)));
    function possible(x,z) {
        let poly=[[0,0],[amplitude,0],[0,amplitude]];
        for(let i=0;i<y.length;i++)for(let j=0;j<y.length;j++) {
            if(i===j)continue;
            const a=x[i]-x[j],b=z[i]-z[j],d=2*tol+y[i]-y[j];
            const next=[];
            let u=poly.at(-1),v=u[0]*a+u[1]*b-d;
            for(const w of poly) {
                const f=w[0]*a+w[1]*b-d;
                if((v<=0)!==(f<=0)){
                    const k=v/(v-f);
                    next.push([u[0]+k*(w[0]-u[0]),u[1]+k*(w[1]-u[1])]);
                }
                if(f<=0)next.push(w);
                v=f;u=w;
            }
            if(!next.length)return false;
            poly=next;
        }
        return true;
    }
    return exp.some((x,i)=>exp.slice(i+1).some(z=>possible(x,z)));
}

function validate(rows,cases,witnesses) {
    check(rows.length===248 && cases.length===rows.length*4,'case coverage');
    const map=new Map(cases.map(s=>[s.id+'/'+s.tol,s]));
    check(map.size===cases.length,'case keys');
    for(const s of cases) {
        const r=rows[s.id];
        check((s.pairs>0)===feasible(r,s.tol,false),'early feasibility check');
        check(!!s.compatible===feasible(r,s.tol,true),'endpoint feasibility check');
    }
    const seen=new Set();
    for(const w of witnesses) {
        const k=w.id+'/'+w.tol,s=map.get(k),tag=k+'/'+w.side;
        check(!seen.has(tag) && s.pairs>0 && ['lo','hi'].includes(w.side),'witness key');
        seen.add(tag);
        const {t,y}=data(rows[w.id]);
        check(w.m>=0 && w.n>=0 && w.m+w.n<=amplitude && delays.includes(w.a) &&
              delays.includes(w.b) && w.a<w.b,'inadmissible pair');
        const vals=t.map(x=>w.d+w.m*Math.exp(-x/w.a)+w.n*Math.exp(-x/w.b));
        check(peak(y.map((v,i)=>v-vals[i]))<=w.tol,'early fit failure');
        check(Math.abs(vals[5]-(w.side==='lo'?s.min_mV:s.max_mV))<3e-7,'endpoint mismatch');
    }
    check(witnesses.length===2*cases.filter(s=>s.pairs>0).length,'two witnesses per fit');
    for(const s of cases)if(s.pairs)check(s.gap>=0 && Math.abs(s.max_mV-s.min_mV-s.gap)<3e-7,
                                            'recovered gap');
}

function summarize(rows,cases) {
    const out=[];
    const files=[...new Set(rows.map(r=>r.series+r.channel))];
    for(const tol of budgets)for(const group of ['all',...files,'upper','outside_upper']) {
        const sample=cases.filter(s=>{
            if(s.tol!==tol)return false;
            const r=rows[s.id];
            if(group==='upper')return r.bin===100;
            if(group==='outside_upper')return r.bin!==100;
            return group==='all' || group===r.series+r.channel;
        });
        const fits=sample.filter(s=>s.pairs>0), ambiguous=fits.filter(s=>s.gap>2.000001);
        const short=sample.filter(s=>s.short_gap!=='');
        out.push({tol,group,n:sample.length,no_fit:sample.length-fits.length,
            fits:fits.length,ambiguous:ambiguous.length,no_pair:fits.length-ambiguous.length,
            hour_compatible:sum(fits.map(s=>s.compatible)),
            both:sum(ambiguous.map(s=>s.compatible)),median_gap:fits.length?median(fits.map(s=>s.gap)):'',
            short_fit:short.length,short_ambiguous:short.filter(s=>s.short_gap>2.000001).length});
    }
    return out;
}
function tests(){
    const t=[120,240,360,480,600,3600];
    const model=k=>t.map(s=>Math.exp(-s/k));
    const x=model(120),z=model(1800);
    const y=x.map((v,i)=>.6+2*v+8*z[i]);
    const a=rangeForPair(y,x,z,.1);
    check(a.lo.end<y[5] && a.hi.end>y[5],'synthetic two-mode fit');
    check(!rangeForPair(y.map(v=>-v),x,z,.1),'monotone direction');
    check(!rangeForPair(x.map(v=>300*v),x,z,.1),'amplitude cap');
    const one=rangeForPair([0,0,0,0,0],x,z,.1);
    check(one.lo.end<=-.1 && one.hi.end>0,'flat input');
}

function figure(rows,witnesses,nodes,certificate) {
    const svg=[
        '<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="565" viewBox="0 0 1120 565" role="img" aria-labelledby="title desc">',
        '<title id="title">Different voltage trajectories can agree through the first ten minutes</title>',
        '<desc id="desc">In the exact mathematical example, two curves agree on five readings and differ by 40.24 millivolts after an hour. Two fits to one April record differ by 24.00 millivolts. The measured hour endpoint is shown separately.</desc>',
        '<rect width="1120" height="565" fill="white"/>',
        '<g font-family="sans-serif" fill="#162f42" font-size="15">'
    ];
    function label(x,y,v,size=15,anchor='start',bold=false) {
        svg.push('<text x="'+x+'" y="'+y+'" font-size="'+size+'" text-anchor="'+anchor+'"'+
                  (bold?' font-weight="bold"':'')+'>'+v+'</text>');
    }
    label(28,38,'Five early readings can hide different one-hour voltages',25,'start',true);
    label(28,68,'Relative voltage (mV)     /     Circles mark early readings. The diamond marks the measured one-hour change.',16);
    const pair=[...new Set(witnesses.filter(w=>w.tol===.1).map(w=>w.id))];
    const id=rows.findIndex(r=>r.series==='aged' && r.channel===34 && r.nominal===20 && r.pos===6);
    check(pair.includes(id),'illustrative case');
    const example=witnesses.filter(w=>w.id===id && w.tol===.1);
    const {t,y}=data(rows[id]);
    const base=certificate.find(r=>r.quantity==='lower_baseline_mV').value;
    for(const j of [0,1]) {
        const x0=72+553*j;
        const X=min=>+(x0+7.4*min).toFixed(2);
        const Y=v=>+(464-(v+(j?30:50))*(j?7.5:2.4)).toFixed(2);
        label(x0-43,110,j?'B    April CH34, block 1, pulse 6':'A    Exact mathematical example',18,'start',true);
        label(x0-43,136,j?'Both fits are within 0.1 mV of each early reading.':'Both curves match the five values exactly.',15);
        svg.push('<rect x="'+x0+'" y="164" width="74" height="300" fill="#edf2f4"/>');
        for(const v of (j?[-30,-20,-10,0,10]:[-50,-25,0,25,50,75])) {
            svg.push('<path d="M'+x0+' '+Y(v)+'h444" stroke="#d5dfe3"/>');
            label(x0-10,Y(v)+5,v,14,'end');
        }
        for(const m of [0,10,20,30,40,50,60])label(X(m),488,m,14,'middle');
        label(X(30),513,'Rest time (min)',15,'middle');
        const curves=['lo','hi'].map(side=>{
            const w=example.find(q=>q.side===side);
            const lower=side==='lo';
            function voltage(min){
                if(j)return w.d+w.m*Math.exp(-60*min/w.a)+w.n*Math.exp(-60*min/w.b);
                return (lower?base:0)+sum(nodes.map(n=>(lower?n.lower_amplitude_mV:n.upper_amplitude_mV)*n.x**(min/2)));
            }
            const path=Array.from({length:291},(_,k)=>2+k/5).map(m=>X(m)+','+Y(voltage(m))).join(' ');
            const color=lower?'#9e3d12':'#006a72';
            svg.push('<polyline points="'+path+'" fill="none" stroke="'+color+'" stroke-width="2.6"/>');
            return voltage;
        });
        const y0=Y(curves[1](60)), y1=Y(curves[0](60));
        svg.push('<path d="M'+(X(60)+5)+' '+y0+'h7V'+y1+'h-7" stroke="#506476" fill="none"/>');
        label(X(59),(y0+y1)/2+3,(curves[1](60)-curves[0](60)).toFixed(2)+' mV',15,'end',true);
        for(let i=0;i<5;i++)svg.push('<circle cx="'+X(j?t[i]/60:(i+1)*2)+'" cy="'+
            Y(j?y[i]:curves[0]((i+1)*2))+'" r="4.5" fill="#172a43" stroke="white"/>');
        if(j)svg.push('<path d="M'+X(60)+' '+(Y(rows[id].observed)-6)+'l6 6 -6 6 -6 -6Z" fill="#653d9d"/>');
    }
    label(28,548,'A uses an arbitrary reference. B uses the measured ten-minute voltage as zero. The two panels have different vertical scales.',14);
    svg.push('</g></svg>');
    return svg.join('\n')+'\n';
}

function main(args){
    const fs=require('node:fs'), path=require('node:path');
    const write=args.includes('--write');
    args=args.filter(a=>a!=='--write');
    const source=args.length===2 && args[0]==='--source';
    check(!args.length || source || (args.length===1 && args[0]==='--solve'),
          'usage: node ambiguity.cjs [--source ROOT | --solve] [--write]');
    tests();
    const key=k=>path.join(__dirname,'..','results','ambiguity_'+k+'.csv');
    const pending=new Map();
    const table=k=>readTable(pending.get(key(k))??fs.readFileSync(key(k),'utf8'));
    if(source){
        const raw=require('./aged.cjs').sources(args[1]);
        const rests=Object.entries(raw).filter(([file])=>!file.includes('Metadata'))
            .flatMap(([file,s])=>parse(s,file).rests);
        pending.set(key('samples'),csv(centered(rests)));
    }
    const rows=table('samples');
    if(args.length) {
        const {cases,witnesses}=analyze(rows);
        pending.set(key('cases'),csv(cases));
        pending.set(key('witnesses'),csv(witnesses));
    }
    const cases=table('cases'),witnesses=table('witnesses');
    validate(rows,cases,witnesses);
    const summary=summarize(rows,cases);
    pending.set(key('summary'),csv(summary));
    const proof=k=>readTable(fs.readFileSync(path.join(__dirname,'..','results','recovery_'+k+'.csv'),'utf8'));
    pending.set(path.join(__dirname,'..','results','ambiguity.svg'),figure(rows,witnesses,proof('nodes'),proof('certificate')));
    for(const [name,value] of pending) {
        if(write)fs.writeFileSync(name,value);
        else check(fs.readFileSync(name,'utf8').replace(/\r\n/g,'\n')===value,'stale output '+name);
    }
    console.log('Checked '+witnesses.length+' curves on '+rows.length+' rests and four error budgets.');
    if(!args.length)console.log('Use --solve for the full search, or --source to also rebuild centered observations.');
}
main(process.argv.slice(2));
