// C11. Numerical search for bounds. The separate certificate uses only integers.
'use strict';
const check=(ok,s)=>{if(!ok)throw Error(s);};
const S=1e12;
const times=j=>j?[1,2,3,4,5,j]:[1,2,3,4,5];
const sum=a=>a.reduce((s,x)=>s+x,0);

// Primal LP maximizes a gap between two curves in units of A. Positive and
// negative masses each have budget 1. The baseline difference is free.
function simplex(xs,powers,noise){
    const m=powers.length*2+2, n=2*xs.length+2, size=n+m+1;
    const tab=Array.from({length:m+1},()=>new Float64Array(size));
    const ids=Array.from({length:m},(_,i)=>n+i);
    for(let i=0;i<m;i++) {
        tab[i][n+i]=1;
        tab[i][size-1]=i<2?1:noise;
    }
    for(let col=0;col<n;col++){
        const sign=col%2?-1:1;
        const x=col<2?1:xs[(col>>1)-1];
        if(col>=2)tab[col%2][col]=1;
        powers.forEach((k,i)=>{
            const z=sign*x**k;
            tab[2+2*i][col]=z;
            tab[3+2*i][col]=-z;
        });
        tab[m][col]=-sign*x**30;
    }
    for(let iter=0;iter<1000;iter++) {
        let enter=-1,low=-1e-11;
        for(let c=0;c<size-1;c++)if(tab[m][c]<low){
            low=tab[m][c];enter=c;
            if(iter>160)break;
        }
        if(enter===-1){
            const solution=new Float64Array(n+m);
            for(let i=0;i<m;i++)solution[ids[i]]=Math.max(0,tab[i][size-1]);
            const b=solution[0]-solution[1];
            const mass=xs.map((x,i)=>({x,w:solution[2+2*i]-solution[3+2*i]}))
                         .filter(r=>Math.abs(r.w)>1e-12);
            const c=powers.map((k,i)=>tab[m][n+2+2*i]-tab[m][n+3+2*i]);
            return {b,mass,c,value:tab[m][size-1]};
        }
        let leave=-1,ratio=Infinity;
        for(let i=0;i<m;i++)if(tab[i][enter]>1e-11) {
            const r=Math.max(0,tab[i][size-1])/tab[i][enter];
            if(r<ratio || (r===ratio && ids[i]<ids[leave])){ratio=r;leave=i;}
        }
        check(leave>=0,'LP pivot');
        const u=tab[leave],p=u[enter];
        for(let c=0;c<size;c++)u[c]/=p;
        for(let i=0;i<=m;i++)if(i!==leave) {
            const f=tab[i][enter];
            if(f===0)continue;
            for(let c=0;c<size;c++)tab[i][c]-=f*u[c];
            tab[i][enter]=0;
        }
        ids[leave]=enter;
    }
    throw Error('LP iteration limit');
}
function extrema(k,c) {
    function derivative(x) {
        let v=-30*x**29;
        for(let i=0;i<k.length;i++)v+=c[i]*k[i]*x**(k[i]-1);
        return v;
    }
    const points=[];
    let start=derivative(0);
    for(let i=1;i<=400;i++) {
        const end=derivative(i/400);
        if(start*end<0) {
            let a=(i-1)/400,b=i/400;
            for(let j=0;j<27;j++) {
                const mid=(a+b)/2;
                if(derivative(mid)*start>0)a=mid;else b=mid;
            }
            points.push((a+b)/2);
        }
        start=end;
    }
    return points;
}
function candidate(j,uv,amplitude=200) {
    const k=times(j);
    let xs=Array.from({length:63},(_,i)=>(i+1)/64), fit;
    for(let step=0;step<=12;step++){
        fit=simplex(xs,k,uv/(500*amplitude));
        const d=1/(128*2**step);
        const add=fit.mass.flatMap(({x})=>[x-d,x+d]).filter(x=>x>0 && x<1);
        if(step===0 || step===3 || step===7)add.push(...extrema(k,fit.c));
        xs=[...new Set([...xs,...add])].sort((a,b)=>a-b);
    }
    const coeff=fit.c.map(x=>Math.round(x*S));
    coeff[coeff.length-1]+=S-sum(coeff);
    const support=fit.mass.map(({x,w})=>[Math.round(x*S),Math.round(w*S)]);
    return {...(amplitude===200?{}:{amplitude}),uv,minute:2*j,b:Math.round(fit.b*S),coeff,support};
}

// C11. Exact verification of each candidate, independent of LP convergence.
const scale=1000000000000n;
const safe=x=>{check(Number.isSafeInteger(x),'non-integer certificate');return BigInt(x);};
const abs=n=>n<0n?-n:n;
const ceil=(x,y)=>(x+y-1n)/y; // nonnegative arguments only
const floorSigned=(x,y)=>x<0n?-ceil(-x,y):x/y;
const max=(a,b)=>a>b?a:b;
const min=(a,b)=>a<b?a:b;
function lowerBound(record) {
    const {b,uv,support,minute}=record;
    const grid=times(minute/2),den=scale**31n;
    const pairs=support.map(([x,w])=>[safe(x),safe(w)]);
    let positive=0n,negative=0n;
    for(const [x,w] of pairs) {
        check(x>0n && x<scale,'node outside open interval');
        if(w>0n)positive+=w;else negative-=w;
    }
    function gap(k) {
        const v=pairs.reduce((s,[x,w])=>s+w*x**BigInt(k),safe(b)*scale**BigInt(k));
        return v*scale**BigInt(30-k);
    }
    // All masses and baseline shrink by the same factor den/divisor.
    const h=safe(uv),A=safe(record.amplitude??200);
    check(A>0n && A%2n===0n,'positive even amplitude');
    let divisor=max(den,max(positive,negative)*scale**30n);
    for(const k of grid)divisor=max(divisor,ceil(abs(gap(k))*500n*A,h));
    check(grid.every(k=>abs(gap(k))*500n*A<=divisor*h),'overlap');
    check(max(positive,negative)*scale**30n<=divisor,'mass cap');
    // The worst-case error is at least the cap times half the indistinguishable gap.
    return abs(gap(30))*A*scale/(2n*divisor);
}

function choose(n,k) {
    if(k>n)return 0n;
    let r=1n;
    for(let j=1;j<=k;j++)r=r*BigInt(n-j+1)/BigInt(j);
    return r;
}


function enclose(powers,c,depth=18) {
    // q(x)-x^30 in the degree-30 Bernstein basis. Both endpoints vanish.
    const n=30, factor=powers.reduce((p,k)=>p*choose(n,k),1n), den=factor*scale;
    const initial=Array.from({length:n+1},(_,j)=>c.reduce((p,v,i)=>
        p+v*choose(j,powers[i])*(factor/choose(n,powers[i])),0n)-(j===n?den:0n));
    check(initial[0]===0n && initial[n]===0n,'endpoint equality');
    return hull(initial,den,depth);
}
// Enclose a polynomial in the Bernstein basis. Including zero is harmless.
function hull(initial,den,depth) {
    const n=initial.length-1;
    let lo=0n,hi=0n,leaves=0;
    function include(v,d){
        lo=min(lo,floorSigned(v*scale,d));
        hi=max(hi,-floorSigned(-v*scale,d));
    }
    function visit(row,d,h){
        const lower=lo*d, upper=hi*d;
        if(row.every(v=>v*scale>=lower && v*scale<=upper)){
            leaves++;
            return;
        }
        if(h===depth){
            for(const v of row)include(v,d);
            leaves++;
            return;
        }
        // Midpoint de Casteljau subdivision. Keep a common denominator.
        const left=[],right=[];
        for(let j=0;j<=n;j++) {
            left.push(row[0]<<BigInt(n-j));
            right.push(row.at(-1)<<BigInt(n-j));
            row=row.slice(1).map((v,i)=>v+row[i]);
        }
        const next=d<<BigInt(n);
        include(left[n],next);
        visit(left,next,h+1);
        visit(right.reverse(),next,h+1);
    }
    visit(initial,den,0);
    return {lo,hi,leaves};
}
function certify(r) {
    const powers=times(r.minute/2),c=r.coeff.map(safe);
    check(c.length===powers.length && r.uv>0 && c.reduce((p,v)=>p+v,0n)===scale,'weights');
    const {lo,hi,leaves}=enclose(powers,c);
    const l1=c.reduce((p,v)=>p+abs(v),0n);
    const lower=lowerBound(r);
    const upper=safe(r.amplitude??200)*(hi-lo)/2n+ceil(l1*safe(r.uv),1000n);
    check(lower<=upper,'inconsistent limits');
    return {uv:r.uv,minute:r.minute,lo:Number(lo),hi:Number(hi),l1:Number(l1)/S,leaves,
        lower_mV:Number(lower)/S,upper_mV:Number(upper)/S,width_mV:Number(upper-lower)/S,
        decision:upper<=scale?'within':lower>scale?'outside':'unresolved'};
}

// C13. Search on a finite mesh, then prove the obstruction over all times.
function witness(minute) {
    const nodes=Array.from({length:50},(_,i)=>2**(-(i+1)/30));
    const grid=Array.from({length:minute+1},(_,i)=>i/2);
    const r=simplex(nodes,grid,.001);
    return {minute,p:Math.floor(S*2**(-minute/60))-1,b:Math.round(r.b*S),
        terms:r.mass.map(({x,w})=>[nodes.indexOf(x)+1,Math.round(S*w)])};
}
function continuous({minute,p,b,terms}) {
    const P=safe(p);
    check(P>scale/2n && P<scale && (P**60n<<safe(minute))<=scale**60n,'interval coverage');
    check(terms.length && terms.every(([j])=>Number.isInteger(j) && j>=1 && j<=50),'decay index');
    const d=Math.max(...terms.map(t=>t[0]));
    const w=Array(d+1).fill(0n);
    w[0]=safe(b);
    for(const [j,v] of terms)w[j]+=safe(v);
    // Substitute y=1+(p/S-1)z, then convert z powers to Bernstein form.
    const factor=w.reduce((f,v,j)=>j?f*BigInt(j):f,1n);
    const den=factor*scale**BigInt(d+1);
    const powers=w.map((_,i)=>w.reduce((s,v,j)=>s+v*choose(j,i),0n)
        *(P-scale)**BigInt(i)*scale**BigInt(d-i));
    const initial=w.map((_,k)=>powers.slice(0,k+1).reduce((s,v,i)=>
        s+v*choose(k,i)*(factor/choose(d,i)),0n));
    const {lo,hi,leaves}=hull(initial,den,15);
    const positive=w.slice(1).reduce((s,v)=>s+max(0n,v),0n);
    const negative=w.slice(1).reduce((s,v)=>s+max(0n,-v),0n);
    const divisor=max(scale,max(max(positive,negative),1000n*max(-lo,hi)));
    const target=w.reduce((s,v,j)=>s+(v<<BigInt(d-j)),0n);
    const lower=100n*scale*abs(target)/(divisor<<BigInt(d));
    check(divisor>=positive && divisor>=negative && hi*1000n<=divisor && -lo*1000n<=divisor,'witness');
    return {minute,lo:Number(lo),hi:Number(hi),divisor:Number(divisor),leaves,
        lower_mV:Number(lower)/S,decision:lower>scale?'outside':'inconclusive'};
}


// Independent lower bound for the key C13 case. Use a uniform partition in y
// and the interpolation remainder ||h''||*step^2/8 instead of Bernstein form.
function interpolationCheck({p,b,terms,minute}){
    const n=1024n,q=safe(p),den=scale*n;
    check(minute===46 && q>0n && (q**60n<<46n)<=scale**60n,'cross-check domain');
    const d=BigInt(Math.max(...terms.map(([k])=>k)));
    const weights=terms.map(([k,v])=>[BigInt(k),safe(v)]);
    const base=den**d;
    let peak=0n,massPlus=0n,massMinus=0n,curvature=0n;
    for(const [k,v] of weights){
        curvature+=abs(v)*k*(k-1n);
        if(v>0n)massPlus+=v;else massMinus-=v;
    }
    for(let i=0n;i<=n;i++){
        const y=q*n+i*(scale-q);
        const v=weights.reduce((s,[k,w])=>s+w*y**k*den**(d-k),safe(b)*base);
        peak=max(peak,ceil(abs(v),base));
    }
    const remainder=ceil(curvature*(scale-q)**2n,8n*den**2n);
    const divisor=max(max(massPlus,massMinus),1000n*(peak+remainder));
    const endpoint=weights.reduce((s,[k,w])=>s+(w<<(d-k)),safe(b)<<d);
    check(100n*abs(endpoint)>(divisor<<d),'independent continuous check');
    return {peak:Number(peak),remainder:Number(remainder),divisor:Number(divisor),
        lower_mV:Number(100n*scale*abs(endpoint)/(divisor<<d))/S};
}

function verifyCandidates({fixed,dense}){
    const budgets=[50,100,250,500];
    check(fixed.length===100 && dense.length===25,'candidate count');
    fixed.forEach((r,i)=>check((r.amplitude??200)===200 && r.uv===budgets[Math.floor(i/25)] &&
        r.minute===(i%25?10+2*(i%25):0),'fixed design order'));
    dense.forEach((r,i)=>check(r.minute===10+2*i,'continuous design order'));
    const limits=fixed.map(certify),density=dense.map(continuous);
    check(limits.every(r=>r.width_mV>=0 && r.width_mV<1e-7 && r.decision!=='unresolved'),'bracket quality');
    const first=budgets.map(u=>limits.find(r=>r.uv===u && r.decision==='within')?.minute??0);
    check(first.join(',')==='56,58,58,0','crossing changed');
    check(density.filter(r=>r.decision==='outside').at(-1)?.minute===46,'continuous obstruction changed');
    return {limits,density};
}
function table(rows) {
    const fields=Object.keys(rows[0]);
    const format=(r,k)=>k.endsWith('_mV') || k==='l1'?r[k].toFixed(12):String(r[k]);
    return [fields.join(','),...rows.map(r=>fields.map(k=>format(r,k)).join(','))].join('\n')+'\n';
}
function tests() {
    // For a degree-2 polynomial z*(1-z), the true maximum is 1/4.
    const a=hull([0n,1n,0n],2n,8),b=hull([0n,-1n,0n],2n,8);
    check(a.lo===0n && a.hi===scale/4n && b.lo===-scale/4n && b.hi===0n,'Bernstein extrema');
    check(floorSigned(-1n,3n)===-1n && floorSigned(1n,3n)===0n,'outward division');
    const zero=continuous({minute:58,p:501000000000,b:0,terms:[[1,0]]});
    check(zero.lower_mV===0 && zero.decision==='inconclusive','zero gap');
    const constant=continuous({minute:10,p:800000000000,b:2000000000,terms:[[1,0]]});
    check(constant.lower_mV===.1 && constant.divisor===2*S,'constant gap rescaling');
}
function main(args){
    const fs=require('node:fs'),path=require('node:path');
    const write=args.at(-1)==='--write';
    if(write)args.pop();
    check(!args.length || (args.length===1&&args[0]==='--search'),
          'usage: node timing_bounds.cjs [--search] [--write]');
    tests();
    const file=k=>path.join(__dirname,'..','results','timing_'+k);
    const read=k=>fs.readFileSync(file(k),'utf8').replace(/\r\n/g,'\n');
    const pending={};
    let records;
    if(args.length) {
        const grid=Array.from({length:25},(_,i)=>i?5+i:0);
        const fixed=[50,100,250,500].flatMap(u=>grid.map(j=>candidate(j,u)));
        const dense=grid.map((_,i)=>witness(10+2*i));
        records={fixed,dense};
        pending['candidates.json']=JSON.stringify(records)+'\n';
    } else records=JSON.parse(read('candidates.json'));
    const {limits,density}=verifyCandidates(records);
    const independent=interpolationCheck(records.dense[18]);
    pending['limits.csv']=table(limits);
    pending['density.csv']=table(density);
    for(const [name,value] of Object.entries(pending)){
        if(write)fs.writeFileSync(file(name),value);
        else check(read(name)===value,'stale output or different numerical search '+name);
    }
    console.log('Verified 100 fixed-schedule brackets and 25 continuous-time lower bounds.');
    console.log('Minute 46 interpolation cross-check in mV '+independent.lower_mV);
}
module.exports={certify,times,verifyCandidates,choose,hull,candidate};
if(require.main===module)main(process.argv.slice(2));
