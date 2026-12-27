// C14. Fit all available voltages to a free baseline + nonnegative exponentials.
// Floating-point search only. Classifications come from integer checks below.
'use strict';
const {check,readTable,csv}=require('./particles.cjs');
const {prepare}=require('./timing.cjs');
const {choose,hull}=require('./timing_bounds.cjs');
const sum=a=>a.reduce((s,v)=>s+v,0);
const S=1e12,M=1e7,H=1e15;
const budgets=[200,302,400,0]; // 0 denotes unrestricted initial amplitude
const tolerances=[50,100,250,500]; // microvolts
function inspect(r){
    const points=[];
    const scaled=(x,s)=>{
        const v=Math.round(x*s);
        check(Number.isSafeInteger(v) && Math.abs(v-x*s)<.0001,'source precision');
        return v;
    };
    for(let k=1;k<=30;k++)if(r.t[k]!==null){
        const t=scaled(r.t[k],10000),y=scaled(r.y[k],M);
        check(Math.abs(t-1200000*k)<=1000,'timestamp');
        points.push({k,t,y});
    }
    check(points.length>=28 && points[0].k===1 && points[1].k===2 && points.at(-1).k===30,'coverage');
    return points;
}
// Maximize the reduction of a large initial error radius. For conditioning,
// optimize amplitudes at 120 s, converting back to t=0 for the cap.
function fit(points,cap,nodes,ratio=1){
    const y=points.map(r=>r.y/M),low=Math.min(...y),high=Math.max(...y);
    const ref=(low+high)/2,R=(high-low)/2+1;
    const gaps=ratio===1?0:y.length-1;
    check(ratio>=1 && !(cap && gaps),'model options');
    const m=2*y.length+(cap?1:0)+gaps,n=nodes.length+3+gaps,last=m+n;
    const tab=Array.from({length:m+1},()=>new Float64Array(last+1));
    const basic=Array.from({length:m},(_,i)=>n+i);
    for(let i=0;i<m;i++)tab[i][n+i]=1;
    points.forEach(({t},i)=>{
        const plus=tab[2*i],minus=tab[2*i+1];
        plus[0]=minus[0]=1;
        plus[1]=minus[2]=1;
        plus[2]=minus[1]=-1;
        plus[last]=R+y[i]-ref;
        minus[last]=R-y[i]+ref;
        nodes.forEach((x,j)=>{
            plus[3+j]=x**(t/1200000-1);
            minus[3+j]=-plus[3+j];
        });
    });
    if(cap){
        nodes.forEach((x,j)=>tab[m-1][3+j]=1/x);
        tab[m-1][last]=cap;
    }
    // C20. A nonnegative extra drop e[i] is allowed between neighbors.
    // Bound it by (ratio-1) times the corresponding latent drop.
    for(let i=0;i<gaps;i++){
        const col=3+nodes.length+i,row=tab[2*y.length+i];
        row[col]=1;
        for(let j=0;j<=i;j++){
            tab[2*j][col]=1;
            tab[2*j+1][col]=-1;
        }
        for(let j=3;j<n-gaps;j++)row[j]=(1-ratio)*(tab[2*i][j]-tab[2*i+2][j]);
    }
    const obj=tab[m];
    obj[0]=-1;
    for(let iter=0;iter<500;iter++){
        let enter=-1,best=-1e-10;
        for(let j=0;j<last;j++)if(obj[j]<best){
            enter=j;best=obj[j];
            if(iter>150)break;
        }
        if(enter<0){
            const co=new Float64Array(last);
            basic.forEach((v,i)=>co[v]=Math.max(0,tab[i][last]));
            const terms=nodes.map((x,j)=>[x,co[j+3]/x]).filter(([x,w])=>w>1e-10);
            const c=points.map((p,i)=>obj[n+2*i]-obj[n+2*i+1]);
            for(let i=0;i<gaps;i++){
                const dual=(ratio-1)*obj[n+2*y.length+i];
                c[i]-=dual;c[i+1]+=dual;
            }
            return {base:ref+co[1]-co[2],terms,c,error:R-obj[last]};
        }
        let leave=-1,pivotRatio=Infinity;
        for(let i=0;i<m;i++)if(tab[i][enter]>1e-11){
            const v=Math.max(0,tab[i][last])/tab[i][enter];
            if(v<pivotRatio || v===pivotRatio && basic[i]<basic[leave]){pivotRatio=v;leave=i;}
        }
        check(leave>=0,'unbounded pivot');
        const u=tab[leave],p=u[enter];
        for(let j=0;j<=last;j++)u[j]/=p;
        for(let i=0;i<=m;i++)if(i!==leave){
            const row=tab[i],f=row[enter];
            if(f===0)continue;
            for(let j=0;j<=last;j++)row[j]-=f*u[j];
            row[enter]=0;
        }
        basic[leave]=enter;
    }
    throw Error('iteration limit');
}
function search(points,cap,steps=6,ratio=1){
    let nodes=[.0001,.001,.005,...Array.from({length:63},(_,i)=>(i+1)/64),.995,.999,.9999,.99999];
    let r;
    for(let pass=0;pass<=steps;pass++){
        const f=fit(points,cap,nodes,ratio);
        r=f;
        const delta=1/(128*2**pass);
        const next=f.terms.flatMap(([x])=>[x-delta,x+delta]).filter(x=>x>0 && x<1);
        nodes=[...new Set([...nodes,...next])].sort((a,b)=>a-b);
    }
    const weights=r.c.map(v=>Math.round(S*v));
    weights[0]-=sum(weights);
    const terms=r.terms.map(([x,w])=>[Math.round(H*x**(1/1200000)),Math.round(M*w)]).filter(t=>t[1]);
    if(cap && sum(terms.map(t=>t[1]))>cap*M){
        const largest=terms.reduce((p,t)=>p[1]>t[1]?p:t);
        largest[1]-=sum(terms.map(t=>t[1]))-cap*M;
    }
    return {...(ratio===1?{}:{error:r.error}),cap,b:Math.round(r.base*M),terms,a:weights.flatMap((v,i)=>v?[[points[i].k,v]]:[])};
}

const scale=1000000000000n,P=10n**24n,mv=10000000n;
const integer=x=>{check(Number.isSafeInteger(x),'unsafe integer');return BigInt(x);};
const abs=x=>x<0n?-x:x,max=(a,b)=>a>b?a:b;
function ceil(x,y){
    check(x>=0n && y>0n,'positive ratio');
    return (x+y-1n)/y;
}
// Each term stores the decay factor for one 0.0001 s clock tick.
// A finite integer interval encloses each power at the observed time.
function powers(root,times){
    const x=integer(root)*(P/BigInt(H));
    check(x>0n && x<P,'decay factor');
    const squaring=[[x,x]];
    for(let n=times.at(-1);n>1;n=Math.floor(n/2)){
        const [a,b]=squaring.at(-1);
        squaring.push([a*a/P,ceil(b*b,P)]);
    }
    return times.map(t=>{
        let l=P,h=P;
        for(let j=0;t>0;j++,t=Math.floor(t/2))if(t%2===1){
            const [a,b]=squaring[j];
            l=l*a/P;h=ceil(h*b,P);
        }
        return [l,h];
    });
}
function curve(points,{b,terms,cap}){
    const base=integer(b);
    const rows=points.map(p=>Array(2).fill((base-integer(p.y))*P));
    const times=points.map(p=>p.t);
    let total=0n;
    for(const [x,mass] of terms){
        const w=integer(mass);
        check(w>=0n,'negative amplitude');
        total+=w;
        powers(x,times).forEach(([a,b],i)=>{
            rows[i][0]+=w*a;rows[i][1]+=w*b;
        });
    }
    if(cap)check(total<=integer(cap)*mv,'amplitude cap');
    const error=rows.reduce((s,[a,b])=>max(s,max(abs(a),abs(b))),0n);
    return {upper:ceil(error,P),total};
}
// Lower bound by a signed contrast on nominal observations. All weights
// have denominator 10^12. A free baseline requires their sum to vanish.
function polynomialLower(coeff){
    const n=coeff.length-1;
    const factor=coeff.reduce((f,v,j)=>j?f*BigInt(j):f,1n);
    const active=coeff.map((v,j)=>[v,j]).filter(([v])=>v!==0n);
    const row=coeff.map((_,k)=>active.reduce((s,[v,j])=>
        s+v*choose(k,j)*(factor/choose(n,j)),0n));
    return hull(row,factor*scale,13).lo;
}
function functional(points,{a,cap}){
    const c=Array(31).fill(0n);
    for(const [k,v] of a){
        check(points.some(p=>p.k===k),'weight at missing sample');
        c[k]+=integer(v);
    }
    check(c.reduce((s,w)=>s+w,0n)===0n,'contrast sum');
    let limit=0n;
    if(cap){
        limit=integer(cap)*mv*polynomialLower(c);
    } else {
        // Sum c_k x^(k-1) = (1-x) Q(x). Add a multiple of 1-x
        // to make the rounded contrast nonnegative for every decay.
        let partial=0n;
        const q=c.slice(1,-1).map(v=>partial+=v);
        const correction=-polynomialLower(q);
        c[1]+=correction;c[2]-=correction;
    }
    return secant(points,c,limit,cap);
}
// The preceding secant bounds the change in the unfavorable direction.
// Rounding gamma up can only enlarge the bound, since the signal decreases.
function secant(points,c,limit,cap) {
    const d=c.slice(),origin=cap?0:points[0].t-1200000;
    points.forEach(({k,t},i)=>{
        const nominal=1200000*k+origin;
        const unfavorable=c[k]*integer(t-nominal);
        if(unfavorable<=0n)return;
        if(i===0){
            // Finite cap only. Supremum derivative per unit amplitude
            // at a positive time s is 1/(e*s), bounded by 0.37/s.
            check(cap>0,'anchor');
            limit-=ceil(37n*integer(cap)*mv*unfavorable,100n*integer(Math.min(t,nominal)));
        } else {
            const prev=points[i-1];
            check(prev.t<nominal && prev.t<t,'ordered samples');
            const gamma=ceil(unfavorable,integer(t-prev.t));
            d[prev.k]+=gamma;d[k]-=gamma;
        }
    });
    const value=points.reduce((v,p)=>v+d[p.k]*integer(p.y),0n);
    const norm=d.reduce((s,w)=>s+abs(w),0n);
    return {d,norm,deficit:limit-value};
}
function bound({norm,deficit}){
    return norm===0n?0n:max(0n,deficit)/norm;
}
function adjusted(points,c,limit,cap){
    return bound(secant(points,c,limit,cap));
}
function contrast(points,r){
    return bound(functional(points,r));
}
function certifyFit(points,r){
    const {upper,total}=curve(points,r),lower=contrast(points,r);
    check(lower<=upper,'crossed bounds');
    return {lower:Number(lower)/M,upper:Number(upper)/M,total:Number(total)/M};
}

function assessments(rows,records){
    check(rows.length===248 && records.length===rows.length,'row count');
    const cases=[],groups=[],labels=['all',...new Set(rows.map(r=>r.file))];
    for(const row of rows){
        const p=inspect(row);
        const list=records[row.id];
        check(list.length===4 && list.every((v,j)=>v.cap===budgets[j]),'cap order');
        const cert=list.map(r=>certifyFit(p,r));
        for(let j=0;j<4;j++){
            const cap=budgets[j];
            // A larger model cannot have a higher minimum fitting error.
            const lower=Math.max(...cert.slice(j).map(r=>r.lower));
            const upper=Math.min(...cert.filter(r=>!cap || r.total<=cap).map(r=>r.upper));
            check(lower<=upper && Number.isFinite(upper),'nested models');
            const item={id:row.id,file:row.file,bin:row.bin,first:+row.first,n:p.length,cap:cap||'free',
                direct_lower:cert[j].lower,direct_upper:cert[j].upper,amplitude:cert[j].total,
                lower,upper};
            for(const u of tolerances){
                item['u'+u]=upper<=u/1000?'fit':lower>u/1000?'excluded':'open';
            }
            cases.push(item);
        }
    }
    for(const file of labels)for(const cap of [200,302,400,'free'])for(const uv of tolerances){
        const selected=cases.filter(r=>r.cap===cap && (file==='all'||file===r.file));
        const worst=selected.reduce((a,b)=>a.lower>=b.lower?a:b);
        const count=name=>selected.filter(r=>r['u'+uv]===name).length;
        groups.push({file,cap,uv,n:selected.length,fit:count('fit'),excluded:count('excluded'),
            open:count('open'),worst_id:worst.id,largest_lower:worst.lower});
    }
    return {cases,groups};
}
function nominate(rows){
    return rows.map(row=>{
        const points=inspect(row);
        return budgets.map(cap=>{
            for(let depth=6;depth>=0;depth--){
                try{return search(points,cap,depth);}
                catch(e){
                    if(!depth || !['iteration limit','unbounded pivot'].includes(e.message))throw e;
                }
            }
        });
    });
}

// Exploratory four-point check. At 2,6,10,14 minutes relative to a
// common offset, the polynomial is (1-x^2)(1-2*x^2)^2.
function fourPoints(row){
    const p=inspect(row).filter(r=>[1,3,5,7].includes(r.k));
    check(p.length===4,'early subset');
    const c=Array(8).fill(0n);
    p.forEach((r,i)=>c[r.k]=[1n,-5n,8n,-4n][i]*scale);
    const lower=Number(adjusted(p,c,0n,0))/M;
    return {id:row.id,file:row.file,bin:row.bin,first:+row.first,
        y1:p[0].y/M,y3:p[1].y/M,y5:p[2].y/M,y7:p[3].y/M,lower,excluded:+(lower>.1)};
}
function loadRows(read){
    const early=readTable(read('ambiguity_samples.csv')),late=readTable(read('timing_samples.csv'));
    check(early.length===248 && late.length===248 && late.every((r,i)=>r.id===i),'source alignment');
    return early.map((r,i)=>prepare(r,late[i]));
}

function figure(cases,groups){
    const ink='#142d42',muted='#48606e',rust='#ab432a',blue='#296c89',gray='#ccdade';
    const svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="464" viewBox="0 0 1060 464" role="img" aria-labelledby="title desc">',
        '<title id="title">Where the relaxation model fails</title>',
        '<desc id="desc">Four of 248 measured rests remain inconsistent at 0.1 mV even with no amplitude limit. Two are first rests in matching January blocks.</desc>',
        '<rect width="1060" height="464" fill="#fafbf9"/>','<g font-family="sans-serif">'];
    function text(x,y,s,size=15,color=ink,anchor='start',weight=400){
        svg.push('<text x="'+x+'" y="'+y+'" font-size="'+size+'" fill="'+color+
            '" text-anchor="'+anchor+'" font-weight="'+weight+'">'+s+'</text>');
    }
    function rule(x,y,u,v,color=gray,dash=''){
        svg.push('<line x1="'+x+'" y1="'+y+'" x2="'+u+'" y2="'+v+'" stroke="'+color+
            '" stroke-width="1.2"'+(dash?' stroke-dasharray="'+dash+'"':'')+'/>');
    }
    function bar(x,y,w,fill){
        svg.push('<rect x="'+x+'" y="'+y+'" width="'+w.toFixed(2)+'" height="26" fill="'+fill+'"/>');
    }
    text(30,40,'Four rests remain incompatible at any amplitude',26,ink,'start',700);
    text(30,70,'Seven historical files, 248 rests. Each reading is allowed to differ from the model by up to 0.1 mV.',16,muted);
    rule(30,90,1030,90);rule(514,111,514,435);
    text(30,130,'A   Excluded rests by amplitude cap',19,ink,'start',700);
    text(539,130,'B   Minimum required tolerance',19,ink,'start',700);
    text(30,158,'Counts at the same assumed measurement error',14,muted);
    text(539,158,'Lower bounds in mV without an amplitude cap',14,muted);
    const selected=groups.filter(r=>r.file==='all' && r.uv===100);
    const free=cases.filter(r=>r.cap==='free' && r.u100==='excluded');
    for(const t of [0,5,10,15]){
        rule(140+21*t,184,140+21*t,388);
        text(140+21*t,409,t,14,muted,'middle');
    }
    for(const t of [0,.1,.2,.3]){
        const x=701+900*t;
        rule(x,176,x,388,t===.1?ink:gray,t===.1?'4 3':'');
        text(x,409,t,14,muted,'middle');
    }
    selected.forEach((r,i)=>{
        const y=191+i*54;
        text(30,y+19,r.cap==='free'?'Unlimited':r.cap+' mV');
        bar(140,y,21*r.excluded,blue);
        bar(140,y,21*free.length,rust);
        text(149+21*r.excluded,y+19,r.excluded,16,ink,'start',700);
    });
    free.forEach((r,i)=>{
        const y=191+i*54;
        text(539,y+19,r.file+'  /  ID '+r.id,14);
        bar(701,y,900*r.lower,rust);
        text(711+900*r.lower,y+19,r.lower.toFixed(3),15,rust,'start',700);
    });
    text(30,442,'■  Remain excluded',15,rust);
    text(226,442,'■  Additional exclusions',15,blue);
    text(539,442,'The dashed line marks the assumed 0.1 mV limit.',14,muted);
    return svg.concat('</g>','</svg>','').join('\n');
}

function tests(){
    const test={id:0,bin:60,file:'synthetic',first:true,t:[0],y:[0]};
    for(let k=1;k<=30;k++){
        test.t.push(k*120);test.y.push(4);
    }
    test.y[1]=22;test.y[3]=13;test.y[5]=7;
    check(fourPoints(test).lower===.1666666,'shape example');
    for(let k=1;k<=30;k++)test.y[k]=4+2**(30-k)/1e7;
    check(fourPoints(test).lower===0,'positive spectrum');
    const flat=inspect({...test,y:test.y.map(()=>4)});
    const r=certifyFit(flat,{cap:200,b:4*M,a:[],terms:[]});
    check(r.lower===0 && r.upper===0,'constant baseline');
    const [[a,b]]=powers(H/2,[3]);
    check(a===P/8n && a===b,'rational power');
    const f=search(flat,200,0);
    check(certifyFit(flat,f).upper<=.000001,'solver sanity');
}
function files(){
    const fs=require('node:fs'),path=require('node:path');
    const file=name=>path.join(__dirname,'..','results',name);
    const read=name=>fs.readFileSync(file(name),'utf8').replace(/\r\n/g,'\n');
    function save(pending,write){
        for(const [name,data] of Object.entries(pending)){
            if(write)fs.writeFileSync(file(name),data);
            else check(data===read(name),'stale output or numerical search difference '+name);
        }
    }
    return {read,save};
}
function main(args){
    const write=args.at(-1)==='--write';
    if(write)args.pop();
    check(!args.length || (args.length===1 && args[0]==='--search'),
        'usage: node compatibility.cjs [--search] [--write]');
    tests();
    const {read,save}=files(),rows=loadRows(read),pending={};
    const name='compatibility_evidence.json';
    const inputs=args.length?nominate(rows):JSON.parse(read(name));
    if(args.length)pending[name]=JSON.stringify(inputs)+'\n';
    const {cases,groups}=assessments(rows,inputs);
    const four=rows.map(fourPoints);
    const ids=(cap,uv)=>cases.filter(r=>r.cap===cap && r['u'+uv]==='excluded').map(r=>r.id);
    check(ids('free',100).join(',')==='18,52,59,230' && ids(200,100).length===14,'primary audit');
    check(groups.every(g=>g.open===0 && g.n===g.fit+g.excluded),'decision coverage');
    check(four.filter(r=>r.excluded).map(r=>r.id).join(',')==='18,52','early contrast');
    pending['compatibility.svg']=figure(cases,groups);
    pending['compatibility_cases.csv']=csv(cases);
    pending['compatibility_groups.csv']=csv(groups);
    pending['compatibility_four.csv']=csv(four);
    save(pending,write);
    console.log('Verified 992 model comparisons across 248 rests. Four exclusions persist at 100 microvolts with no amplitude cap.');
}
module.exports={inspect,search,certifyFit,loadRows,files,functional,curve,powers,P};
if(require.main===module)main(process.argv.slice(2));
