// C03–C05. Standard-library analysis of published charging histories.
// Inputs are computed from the source archive or read from the local profile summary.
'use strict';
const sets = ['train','test1','test2','validation'];
const scores = ['step','heating','terminal','bin','peak_rate','last_rate','inverse_min'];
const tol = 1e-9;
function check(ok, message) { if (!ok) throw Error(message); }
const sum = a => a.reduce((u,v) => u+v,0);
const mean = a => sum(a)/a.length;
const range = a => [Math.min(...a),Math.max(...a)];
function median(a) {
    const b = a.slice().sort((x,y) => x-y);
    return (b[(b.length-1)>>1]+b[b.length>>1])/2;
}
function lines(s) { return s.trim().split(/\r?\n/).map(l => l.split(',').map(Number)); }
function csv(rows) {
    const keys = Object.keys(rows[0]);
    function field(v) {
        const s = typeof v === 'number' ? String(Number(v.toFixed(10))) : String(v);
        check(!/[",\r\n]/.test(s) && !['undefined','Infinity','-Infinity','NaN'].includes(s),'CSV value '+s);
        return s;
    }
    return [keys.join(','),...rows.map(r=> keys.map(k=>field(r[k])).join(','))].join('\n')+'\n';
}
function segments(row) {
    check(row.length===80 && row.every(r=>Number.isFinite(r) && r>0),'bad rate row');
    const s = [];
    for (const rate of row) {
        if (s.length && s.at(-1).rate===rate) s.at(-1).bins++;
        else s.push({rate,bins:1});
    }
    return s;
}
function encode(row) {
    return segments(row).map(s=>s.rate+'x'+s.bins).join('/');
}
function decode(profile) {
    return profile.split('/').flatMap(u=>{
        const [r,n] = u.split('x').map(Number);
        check(Number.isInteger(n) && n>0 && n<=80,'bad run length');
        return Array(n).fill(r);
    });
}
function fourth(r) {
    return .2/(1/6-.2/r[0]-.2/r[1]-.2/r[2]);
}
function grid() {
    const all=[];
    for (const a of [3.6,4,4.4,4.8,5.2,5.6,6,7,8])
        for (const b of [3.6,4,4.4,4.8,5.2,5.6,6,7])
            for (const c of [3.6,4,4.4,4.8,5.2,5.6]) {
                const d=fourth([a,b,c]);
                if (d>=.1 && d<=4.81 && !(a===4.8 && b===4.8 && c===4.8))
                    all.push([a,b,c,d]);
            }
    check(all.length===224,'grid count');
    return all;
}

function summarizeSource(get) {
    const raw=lines(get('policies_all.csv'));
    check(raw.length===224,'policy count');
    grid().forEach((r,i)=>check(raw[i].length===4 && r.every((c,k)=>
        Math.abs(c-raw[i][k]) <= (k===3 ? .000500001 : tol)),'published grid mismatch '+i));
    const validation=lines(get('Validation/final_results.csv')).slice(1);
    check(validation.length===9,'validation row count');
    const all=[];
    for (const [j,set] of sets.entries()) {
        const rates=lines(get('domhan_comparison/IvsSOC_'+set+'.csv'));
        const life=lines(get('domhan_comparison/y_'+set+'.csv'));
        check(rates.length===[41,42,43,45][j] && rates.length===life.length,'cohort mismatch');
        const groups=new Map();
        rates.forEach((r,i)=>{
            const p=encode(r);
            check(life[i].length===1 && Number.isInteger(life[i][0]) && life[i][0]>0,'life label');
            if (!groups.has(p)) groups.set(p,[]);
            groups.get(p).push(life[i][0]);
        });
        for (const p of [...groups.keys()].sort()) {
            const y=groups.get(p);
            let group='';
            if (set==='validation') {
                const r=decode(p);
                group=validation.findIndex(row=>row.slice(0,3).every((v,k)=>v===r[20*k]));
                check(group>=0 && y.length===5 && y.every((v,k)=>v===validation[group][3+k]),
                      'validation alignment '+p);
                check(r.every((v,i)=>v===r[20*Math.floor(i/20)]) &&
                    Math.abs(fourth([r[0],r[20],r[40]])-r[60])<=.000500001,'validation schedule');
            }
            all.push({set,profile:p,group,cells:y.length,total_cycles:sum(y),median_cycles:median(y)});
        }
    }
    // Save only within-file ranks. Keep individual labels in the upstream archive.
    return all.map(({set,profile,group,cells,total_cycles,median_cycles})=>{
        const sub=all.filter(r=>r.set===set);
        const mean_rank=1+sub.filter(r=>r.total_cycles*cells<total_cycles*r.cells).length;
        const median_rank=1+sub.filter(r=>r.median_cycles<median_cycles).length;
        return {set,profile,group,cells,mean_rank,median_rank};
    });
}

function readSummary(text) {
    const a=text.trim().split(/\r?\n/);
    check(a.shift()==='set,profile,group,cells,mean_rank,median_rank','wrong header');
    const rows=a.map(line=>{
        const [set,profile,group,n,m,middle]=line.split(',');
        check(sets.includes(set) && [n,m,middle].every(k=>Number.isInteger(+k) && +k>0),'bad counts');
        check(encode(decode(profile))===profile,'invalid profile summary');
        return {set,profile,group,cells:+n,mean_rank:+m,median_rank:+middle};
    });
    sets.forEach((s,i)=>{
        const sub=rows.filter(r=>r.set===s);
        check(sub.length===[40,38,8,9][i] && new Set(sub.map(r=>r.profile)).size===sub.length &&
              sum(sub.map(r=>r.cells))===[41,42,43,45][i],'group summary '+s);
    });
    return rows;
}

// Time is in hours. A constant profile with equal time and charge has all ratios one.
function transport(rates) {
    const steps=segments(rates);
    const T=sum(steps.map(s=>.01*s.bins/s.rate));
    const avg=.8/T;
    let t=0;
    for (const s of steps) {
        s.start=t;
        t+=s.bins*.01/s.rate;
        s.end=t;
        s.p=(s.end-s.start)/T;
        s.u=s.rate/avg;
        s.k=1/(Math.sqrt(1-s.start/T)+Math.sqrt(Math.max(0,1-s.end/T)));
    }
    function response(t) {
        let v=0;
        for (const s of steps) {
            if (s.start>=t) break;
            v+=s.rate*(Math.sqrt(t-s.start)-Math.sqrt(Math.max(0,t-s.end)));
        }
        return v/(avg*Math.sqrt(T));
    }
    const terminal=response(T);
    const heating=sum(steps.map(s=>s.p*s.u*s.u));
    const budget=sum(steps.map(s=>s.p*(s.u-1)**2));
    const bound=Math.sqrt(budget*sum(steps.map(s=>s.p*(s.k-1)**2)));
    const step=Math.max(...steps.map(s=>response(s.end)));
    const bin=Math.max(...steps.flatMap(s=>Array.from({length:s.bins},(_,j)=>
        response(j+1===s.bins?s.end:s.start+.01*(j+1)/s.rate))));
    check(Math.abs(terminal-sum(steps.map(s=>s.k*s.p*s.u)))<tol &&
          Math.abs(heating-1-budget)<tol && Math.abs(terminal-1)<=bound+tol &&
          terminal<=step+tol && Math.abs(step-bin)<=tol,'transport identity failed');
    return {minutes:T*60,step,heating,terminal,bin,peak_rate:Math.max(...rates),
            last_rate:rates.at(-1),inverse_min:1/(60*T),bound};
}

function scorePairs(rows, life, score) {
    let credit=0, pairs=0, ties=0;
    for (let i=0;i<rows.length;i++) for (let j=i+1;j<rows.length;j++) {
        const a=rows[i], b=rows[j];
        const delta=a[score]-b[score], change=a[life]-b[life];
        pairs++;
        if (Math.abs(delta)<=tol || Math.abs(change)<=tol) {
            credit+=.5;
            ties++;
        } else if (delta*change<0) credit++;
    }
    check(pairs>0,'no pairs');
    return {credit,pairs,ties,accuracy:credit/pairs};
}

function comparison(summary) {
    const profiles=summary.map(r=>({...r,...transport(decode(r.profile))}));
    const primary=r=>Math.abs(r.minutes-10)<=.1+tol;
    const ranking=[], dropped=[], gates=[];
    for (const set of sets) {
        const all=profiles.filter(r=>r.set===set);
        const main=all.filter(primary);
        for (const [mode,rows,y] of [['primary',main,'mean_rank'],['median',main,'median_rank'],
                                      ['all_times',all,'mean_rank']]) {
            const base=scorePairs(rows,y,'heating').accuracy;
            for (const model of scores) {
                const result=scorePairs(rows,y,model);
                ranking.push({set,mode,profiles:rows.length,cells:sum(rows.map(r=>r.cells)),model,
                              ...result,vs_heating_pp:100*(result.accuracy-base)});
            }
        }
        const loo=main.map(omit=>{
            const sub=main.filter(r=>r!==omit);
            const step=scorePairs(sub,'mean_rank','step').accuracy;
            const heating=scorePairs(sub,'mean_rank','heating').accuracy;
            dropped.push({set,omit:omit.profile,profiles:sub.length,step,heating,delta_pp:100*(step-heating)});
            return 100*(step-heating);
        });
        const a=scorePairs(main,'mean_rank','step').accuracy;
        const h=scorePairs(main,'mean_rank','heating').accuracy;
        gates.push({set,required:set==='validation'||set==='test2',step:a,heating:h,delta_pp:100*(a-h),
                    omit_low_pp:Math.min(...loo),omit_high_pp:Math.max(...loo),accuracy_pass:a>=.65,
                    gain_pass:a-h>=.05-tol,deletion_pass:Math.min(...loo)>tol});
    }
    return {profiles,ranking,dropped,gates};
}

function auditGrid() {
    const rows=grid().map(([a,b,c,d],i)=>{
        const rates=[a,b,c,d];
        const t=transport(rates.flatMap(r=>Array(20).fill(r)));
        check(Math.abs(t.minutes-10)<tol && Math.abs(t.heating-mean(rates)/4.8)<tol,'fixed time');
        const multiset=rates.slice().sort((m,n)=>m-n).map(x=>x.toFixed(9)).join('/');
        return {index:i,multiset,...t};
    });
    const families=[];
    for (const key of [...new Set(rows.map(r=>r.multiset))].sort()) {
        const group=rows.filter(r=>r.multiset===key);
        if(group.length<2) continue;
        const [lo,hi]=range(group.map(r=>r.terminal));
        check(group.every(r=>Math.abs(r.heating-group[0].heating)<tol),'permutation changed resistive integral');
        families.push({multiset:key,members:group.length,indices:group.map(r=>r.index).join('/'),
                       heating:group[0].heating,low:lo,high:hi,width:hi-lo});
    }
    const count = f=>rows.filter(f).length;
    const [small,large]=range(families.map(r=>r.width));
    const summary=[{policies:rows.length,above_heat:count(r=>r.heating>1+tol),
        lower_terminal:count(r=>r.terminal<1-tol),higher_step:count(r=>r.step>1+tol),
        lower_terminal_higher_step:count(r=>r.terminal<1-tol && r.step>1+tol),
        step_above_terminal:count(r=>r.step>r.terminal+tol),
        unordered_pairs:sum(families.map(r=>r.members*(r.members-1)/2)),
        min_step:Math.min(...rows.map(r=>r.step)),min_terminal:Math.min(...rows.map(r=>r.terminal)),
        lower_step:count(r=>r.step<1-tol),max_step_bin_delta:Math.max(...rows.map(r=>r.bin-r.step)),
        repeated_families:families.length,permuted_rows:sum(families.map(r=>r.members)),
        min_width:small,median_width:median(families.map(r=>r.width)),max_width:large,
        min_slack:Math.min(...rows.map(r=>r.bound-Math.abs(r.terminal-1)))}];
    return {rows,families,summary};
}

// Choose the five labels for group 3. Each remaining label goes to group 2.
function orderContrast(labels) {
    check(labels.length===10,'two groups of five required');
    const observed=mean(labels.slice(5))-mean(labels.slice(0,5));
    const delta=[];
    function choose(start,count,total) {
        if (!count) {
            delta.push((2*total-sum(labels))/5);
            return;
        }
        for(let i=start;i<=labels.length-count;i++) choose(i+1,count-1,total+labels[i]);
    }
    choose(0,5,0);
    check(delta.length===252 && Math.abs(mean(delta))<tol,'allocation count');
    const extreme=delta.filter(x=>Math.abs(x)>=Math.abs(observed)-tol).length;
    const omit=[];
    for (let i=0;i<5;i++) for (let j=5;j<10;j++)
        omit.push(mean(labels.filter((_,k)=>k>=5 && k!==j))-mean(labels.filter((_,k)=>k<5 && k!==i)));
    return {mean2:mean(labels.slice(0,5)),mean3:mean(labels.slice(5)),delta_cycles:observed,allocations:delta.length,extreme,two_sided:extreme/delta.length,
            drop_one_each_min:Math.min(...omit),drop_one_each_max:Math.max(...omit)};
}

// C05. Necessary heating for a specified reduction in the ideal peak.
// The search only selects witness windows. The integer proof checks each separately.
function moment(h) {
    const mu=(Math.sqrt(1-h)+Math.asin(Math.sqrt(h))/Math.sqrt(h))/2;
    const variance=(-Math.log(h)-1+h)/4;
    return {mu,variance};
}
function searchWindow(drop) {
    let best=-1, index;
    for(let i=1;i<10000;i++) {
        const {mu,variance}=moment(i/10000);
        const b=Math.max(0,mu-(1-drop/100))**2/variance;
        if(b>best) { best=b; index=i; }
    }
    return index;
}
// The second nonnegative test changes the weight within and before the tail.
function correction(h) {
    return (2/3)*(Math.sqrt(h)/(1+Math.sqrt(1-h)))**3;
}
function searchTilt(drop) {
    let best=-1, choice;
    const m=1-drop/100, w=Math.PI**2/12;
    for(let i=1;i<10000;i++) {
        const h=i/10000, {mu,variance}=moment(h), d=mu-m;
        const r=correction(h);
        const t=d>0 ? Math.min(1/6,m*r*variance/(d*w)) : 1/6;
        const b=Math.max(0,d+m*r*t)**2/(variance+w*t*t);
        if (b>best) {
            best=b;
            choice=[i,Math.floor(t*1e9)];
        }
    }
    return choice;
}
function floorRoot(n) {
    let lo=0n, hi=n+1n;
    while (hi-lo>1n) {
        const mid=(lo+hi)/2n;
        if (mid*mid<=n) lo=mid;
        else hi=mid;
    }
    return lo;
}
function certify(index,drop,tilt=0) {
    // h = a/d, fixed point scale P. Truncate positive arcsine series down.
    const a=BigInt(index), d=10000n, P=10n**18n;
    const ceil=(x,y)=>(x+y-1n)/y;
    check(a>0n && a<d && Number.isInteger(drop) && drop>0 && drop<100,'witness domain');
    let term=P, arc=0n;
    for(let k=0n;k<512n;k++){
        arc+=term/(2n*k+1n);
        term=term*(2n*k+1n)*a/((2n*k+2n)*d);
    }
    const root=floorRoot((d-a)*P*P/d);
    const meanLow=(root+arc)/2n;
    // -log(h) = 2 atanh((1-h)/(1+h)). Round up and bound the positive tail.
    const u=d-a, v=d+a;
    let power=ceil(P*u,v), logHigh=0n;
    const N=2048n;
    for(let k=0n;k<N;k++){
        logHigh+=2n*ceil(power,2n*k+1n);
        power=ceil(power*u*u,v*v);
    }
    logHigh+=ceil(2n*power*v*v,(2n*N+1n)*(v*v-u*u));
    const varianceHigh=ceil(logHigh-P+a*P/d,4n);
    check(varianceHigh>0n && P%d===0n,'variance');
    const T=BigInt(tilt)*1000000000n;
    check(T>=0n && 6n*T<=P,'tilt range');
    const m=P*(100n-BigInt(drop))/100n;
    const rLo=2n*P*floorRoot(a*P*P/d)**3n/(3n*(P+root+1n)**3n);
    // pi < 3.141592653589793240. Bound the numerator down and denominator up.
    const piHi=3141592653589793240n;
    const gap=meanLow-m+(m*T*rLo)/(P*P);
    const denom=varianceHigh+ceil(piHi**2n*T**2n,12n*P**3n);
    const lower=gap>0n ? gap*gap*1000000000n/(P*denom) : 0n;
    const vFloat=moment(index/10000);
    check(Math.abs(vFloat.mu-Number(meanLow)/Number(P))<1e-12 &&
          Math.abs(vFloat.variance-Number(varianceHigh)/Number(P))<1e-12,'moment cross-check');
    return {drop_pct:drop,h:index/10000,tilt:tilt/1e9,mu_lo_times_1e18:String(meanLow),
            variance_hi_times_1e18:String(varianceHigh),excess_H_floor:Number(lower)/1e9};
}

function certifyGrid(rows) {
    const witnesses=[1,2,5,10,15,20,21].map(drop=>{
        const basic=certify(searchWindow(drop),drop);
        const [i,t]=searchTilt(drop), record=certify(i,drop,t);
        check(record.excess_H_floor>basic.excess_H_floor,'tilt did not improve result');
        const selected=rows.filter(r=>r.step<=1-drop/100+tol);
        const min=selected.length?Math.min(...selected.map(r=>r.heating-1)):'';
        check(!selected.length || min+tol>=record.excess_H_floor,'grid below certificate');
        return {...record,basic_h:basic.h,basic_floor:basic.excess_H_floor,grid_count:selected.length,grid_min_excess_H:min};
    });
    const envelope=makeEnvelope(witnesses);
    for (const r of rows) {
        const m=envelope(r.heating-1);
        r.peak_floor=m;
        r.peak_slack=r.step-m;
        check(r.peak_slack>=-tol,'envelope violation '+r.index);
    }
    return witnesses;
}

function makeEnvelope(witnesses) {
    const base=Array.from({length:9999},(_,i)=>moment((i+1)/10000));
    return excess=>{
        let m=Math.PI/4;
        for(const {mu,variance} of base)
            m=Math.max(m,mu-Math.sqrt(excess*variance));
        for(const {h,tilt} of witnesses) {
            const {mu,variance}=moment(h);
            m=Math.max(m,(mu-Math.sqrt(excess*(variance+(Math.PI*tilt)**2/12)))/(1-tilt*correction(h)));
        }
        return m;
    };
}

// Substitute x = 1-s = h+(1-h)u^2 to smooth the transition from the plateau.
// Composite Simpson check uses the kernel directly, without closed-form moments.
function quadrature(h) {
    const N=4096, flat=Math.PI/(4*Math.sqrt(h));
    let first=0, second=0;
    for(let j=0;j<=N;j++) {
        const u=j/N, x=h+(1-h)*u*u;
        const weight=(j===0 || j===N ? 1 : j%2 ? 4 : 2)*2*(1-h)*u/(3*N);
        const k=Math.asin(Math.sqrt(h/x))/(2*Math.sqrt(h));
        first+=weight*k;
        second+=weight*k*k;
    }
    first+=h*flat;
    second+=h*flat*flat;
    return {mu:first,variance:second-first*first};
}
function selfTest(witnesses) {
    for (const rate of [1,4.8,7]) {
        const t=transport(Array(80).fill(rate));
        for(const k of ['heating','step','terminal','bin']) check(Math.abs(t[k]-1)<tol,'flat input');
    }
    const ramp=decode('3x40/9x40');
    const a=transport(ramp), b=transport(ramp.reverse());
    check(Math.abs(a.heating-4/3)<tol && Math.abs(a.heating-b.heating)<tol &&
          a.terminal>b.terminal && b.step>b.terminal,'order and heating');
    check(scorePairs([{x:1,y:2},{x:1,y:1},{x:2,y:0}],'y','x').credit===2.5,'score ties');
    check(scorePairs([{x:1,y:2},{x:2,y:2}],'y','x').credit===.5,'life ties');
    check(orderContrast([1,1,1,1,1,2,2,2,2,2]).extreme===2,'exact randomization');
    check(orderContrast(Array(10).fill(8)).two_sided===1,'exchangeability ties');
    for(const w of witnesses) {
        const a=quadrature(w.h), b=moment(w.h);
        check(Math.abs(a.mu-b.mu)<1e-10 && Math.abs(a.variance-b.variance)<1e-10,'quadrature');
        const m=1-w.drop_pct/100;
        const z=Math.max(0,b.mu-m+w.tilt*m*correction(w.h))**2/(b.variance+(w.tilt*Math.PI)**2/12);
        check(z>=w.excess_H_floor && z-w.excess_H_floor<1.001e-9,'certificate rounding');
    }
}

// Plot the necessary inequality, with no assumption that the boundary can be reached.
function figure(rows, witnesses, profiles) {
    const validation=profiles.filter(r=>r.set==='validation').map(r=>decode(r.profile));
    const marks=grid().map(r=>validation.some(v=>r.slice(0,3).every((x,k)=>v[20*k]===x)));
    check(marks.filter(Boolean).length===9,'validation grid overlay');
    const X=x=>(92+38*x).toFixed(2), Y=y=>(510-19*y).toFixed(2);
    const out=[
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 635" width="980" height="635" role="img" aria-labelledby="title desc">',
        '<title id="title">Reducing the ideal diffusion peak has a resistive cost</title>',
        '<desc id="desc">224 published schedules, including nine with validation data. Both axes are relative to constant current. The analytic inequality excludes points above the curve. A ten percent reduction requires over two percent extra resistive loss.</desc>',
        '<rect width="980" height="635" fill="white"/>',
        '<g font-family="sans-serif" font-size="15" fill="#163347">',
        '<text x="30" y="36" font-size="24" font-weight="bold">Peak reduction and resistive cost at fixed charge and time</text>',
        '<text x="30" y="63" font-size="16">Ideal diffusion model  /  224 published schedules  /  reference is constant current</text>'
    ];
    const envelope=makeEnvelope(witnesses);
    const curve=[];
    for(let i=0;i<=440;i++){
        const x=i/20;
        const m=envelope(x/100);
        curve.push(X(x)+','+Y(i?100*(1-m):0));
    }
    out.push('<polygon points="92,92 928,92 '+curve.slice().reverse().join(' ')+'" fill="#f8e8d8"/>');
    for(let i=0;i<=22;i+=2) {
        out.push('<path d="M'+X(i)+' 92V548" stroke="#cfd9dc"/>',
                 '<text x="'+X(i)+'" y="574" text-anchor="middle">'+i+'</text>');
    }
    for (let j=-2;j<=22;j+=2) {
        out.push('<path d="M92 '+Y(j)+'H928" stroke="'+(j?'#cfd9dc':'#657b85')+'"/>',
                 '<text x="76" y="'+(+Y(j)+5)+'" text-anchor="end">'+j+'</text>');
    }
    out.push('<text x="510" y="610" text-anchor="middle" font-size="17">Extra resistive loss (%)</text>',
             '<text transform="translate(26,320) rotate(-90)" text-anchor="middle" font-size="17">Reduction in peak response (%)</text>',
             '<polyline points="'+curve.join(' ')+'" stroke="#a34112" stroke-width="2.5" fill="none"/>',
             '<text x="124" y="141" fill="#823409" font-size="17" font-weight="bold">Excluded by the model</text>',
             '<path d="M92 320H928" stroke="#556674" stroke-dasharray="6 5"/>');
    for (const v of [false,true]) rows.forEach((r,i)=>{
        if(marks[i]!==v) return;
        const style=v?'r="6.5" stroke="#562385" fill="none" stroke-width="2.5"':'r="3.6" fill="#006a76" fill-opacity=".68"';
        out.push('<circle cx="'+X(100*(r.heating-1))+'" cy="'+Y(100*(1-r.step))+'" '+style+'/>');
    });
    const target=witnesses.find(w=>w.drop_pct===10);
    out.push('<rect x="494" y="435" width="420" height="101" rx="6" fill="white" stroke="#b1c6ca"/>',
             '<circle cx="513" cy="456" r="4" fill="#006a76"/><text x="528" y="461">Grid</text>',
             '<circle cx="614" cy="456" r="6" stroke="#562385" fill="none" stroke-width="2.5"/><text x="631" y="461">Validation subset</text>',
             '<text x="508" y="493">For a 10% reduction  /  '+target.grid_count+' schedules qualify</text>',
             '<text x="508" y="521">Required &gt; '+(Math.floor(target.excess_H_floor*10000)/100).toFixed(2)+'%  /  grid minimum '+(100*target.grid_min_excess_H).toFixed(2)+'%</text>',
             '</g></svg>');
    return out.join('\n')+'\n';
}

// Git object IDs for the exact bytes in petermattia/battery-parameter-spaces
// at ec9508f9d2d6098f6e9a46dfaf79a222e65d7491.
const blobs={
    "domhan_comparison/IvsSOC_train.csv": "13b5b9be1f4b24c1ef781f5eae5416a8bf6cc93d",
    "domhan_comparison/y_train.csv": "43ba2daae588c58f833c41ffe04c2cb8de3eddcb",
    "domhan_comparison/IvsSOC_test1.csv": "208780b78cdda414febbd8181bd1403b5aa2fd07",
    "domhan_comparison/y_test1.csv": "20293a1f67474088add2504c985d8e966a36307b",
    "domhan_comparison/IvsSOC_test2.csv": "06107d9f64dc07d0edb361056e87db557e2bd546",
    "domhan_comparison/y_test2.csv": "e678635080aaf6235bf218e192c2b48da31a863b",
    "domhan_comparison/IvsSOC_validation.csv": "fb23293dd569a35185859c1e6dd26e667cf8561e",
    "domhan_comparison/y_validation.csv": "3b2d7ce02b6967b6be94eef9f3a9aa423d7b239e",
    "Validation/final_results.csv": "a7127ecb00dd6359cf126cf7a0bbe766ce435789",
    "policies_all.csv": "d382c6c366d6e1f8859eea6d15071686a6685577"
};
function main(args) {
    const fs=require('node:fs'), path=require('node:path');
    const write=args.includes('--write');
    args=args.filter(a=>a!=='--write');
    check(!args.length || (args.length===2 && args[0]==='--source'),
          'usage: node transport.cjs [--source ARCHIVE] [--write]');
    const output=name=>path.join(__dirname,'..','results','transport_'+name+'.csv');
    const files=new Map();
    let ranks;
    if(args.length) {
        const {createHash}=require('node:crypto');
        const cache={};
        for(const [name,id] of Object.entries(blobs)) {
            const data=fs.readFileSync(path.join(args[1],name));
            const hash=createHash('sha1').update('blob '+data.length+'\0').update(data).digest('hex');
            check(hash===id,'archive mismatch '+name);
            cache[name]=data.toString('utf8');
        }
        ranks=csv(summarizeSource(name=>cache[name]));
        files.set(output('ranks'),ranks);
        const labels=lines(cache['Validation/final_results.csv']).slice(3,5).flatMap(r=>r.slice(3));
        files.set(output('order'),csv([orderContrast(labels)]));
    } else {
        ranks=fs.readFileSync(output('ranks'),'utf8');
    }
    const c=comparison(readSummary(ranks));
    const g=auditGrid(), witnesses=certifyGrid(g.rows);
    selfTest(witnesses);
    check(c.gates.filter(r=>r.required).every(r=>!r.accuracy_pass && !r.gain_pass && !r.deletion_pass),
        'ranking decision changed');
    for(const [name,rows] of Object.entries({profiles:c.profiles,rankings:c.ranking,deletions:c.dropped,
            gates:c.gates,grid:g.rows,families:g.families,counts:g.summary,bounds:witnesses}))
        files.set(output(name),csv(rows));
    files.set(path.join(__dirname,'..','results','transport.svg'),figure(g.rows,witnesses,c.profiles));
    for(const [name,content] of files) {
        if(write) fs.writeFileSync(name,content);
        else check(fs.readFileSync(name,'utf8').replace(/\r\n/g,'\n')===content,'stale result '+name);
    }
    console.log((write?'Wrote ':'Verified ')+files.size+' files. 95 profile groups, 224 policies, 7 lower bounds.');
    if(!args.length) console.log('Use --source to check the raw inputs, lifetime ranks and group 3 minus 2 contrast.');
}
module.exports = {grid};
if (require.main === module) main(process.argv.slice(2));
