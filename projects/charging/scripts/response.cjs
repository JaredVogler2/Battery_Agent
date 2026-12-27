// C20. The unknown voltage function has all secant slopes in [1,R].
// Coordinates, unknown offset and the scale of the latent signal are free.
'use strict';
const {check,csv,readTable}=require('./particles.cjs');
const {inspect,search,functional,curve,powers,P,files,loadRows}=require('./compatibility.cjs');
const {special}=require('./history_sign.cjs');
const scale=1000000000n,abs=x=>x<0n?-x:x;
const max=(a,b)=>a>b?a:b,min=(a,b)=>a<b?a:b;
const integer=x=>{check(Number.isSafeInteger(x),'unsafe integer');return BigInt(x);};
const up=(a,b)=>{check(a>=0n && b>0n,'positive quotient');return (a+b-1n)/b;};
function necessary(points,a,error){
    const {d}=functional(points,{cap:0,a});
    let partial=0n,prevP=0n,prevN=0n,high=0n,low=0n;
    for(const {k,y} of points){
        partial+=d[k];
        const p=max(partial,0n),n=max(-partial,0n);
        high+=(p-prevP)*integer(y)+error*abs(p-prevP);
        low+=(n-prevN)*integer(y)-error*abs(n-prevN);
        prevP=p;prevN=n;
    }
    check(partial===0n && high>=0n && (high>0n || low<=0n),'monotone model excluded');
    return high===0n?scale:max(scale,low*scale/high);
}
// Latent values in 10^-7 mV times P. An arbitrary common offset cancels.
function latent(points,terms){
    const t=points.map(p=>p.t),u=t.map(()=>[0n,0n]);
    for(const [x,w] of terms){
        const a=integer(w);
        check(a>0n,'latent mass');
        powers(x,t).forEach(([l,h],i)=>{u[i][0]+=a*l;u[i][1]+=a*h;});
    }
    return u;
}
function sufficient(points,terms,error){
    const u=latent(points,terms);
    let factor=null,maxSlope=0n,lo=0n,hi=0n;
    const gaps=[];
    // Bound each adjacent drop, then retain all pairwise constraints.
    for(let i=1;i<u.length;i++){
        const a=u[i-1][0]-u[i][1],b=u[i-1][1]-u[i][0];
        check(b>=a && a>0n,'strict latent decrease');
        gaps.push([a,b]);
        lo=max(lo,up(b*scale,a)); // ensure each allowed drop interval is nonempty
    }
    for(let i=0;i<points.length-1;i++){
        let a=0n,b=0n;
        for(let j=i+1;j<points.length;j++){
            a+=gaps[j-1][0];b+=gaps[j-1][1];
            const drop=integer(points[i].y)-integer(points[j].y);
            check(drop+2n*error>0n,'measured rise');
            const top=(drop+2n*error)*P*scale/b;
            factor=factor===null?top:min(factor,top);
            maxSlope=max(maxSlope,up(max(0n,drop-2n*error)*P*scale,a));
        }
    }
    check(factor>0n,'latent scaling');
    hi=max(lo,up(maxSlope*scale,factor));
    // Reachability and backtracking construct one voltage at every knot.
    const unit=P*scale*scale;
    const values=points.map(p=>[(integer(p.y)-error)*unit,(integer(p.y)+error)*unit]);
    const bounds=gaps.map(([a,b])=>[factor*b*scale,factor*hi*a]);
    for(let i=1;i<values.length;i++){
        const [a,b]=bounds[i-1],prev=values[i-1];
        values[i][0]=max(values[i][0],prev[0]-b);
        values[i][1]=min(values[i][1],prev[1]-a);
        check(values[i][0]<=values[i][1],'empty voltage interval');
    }
    const knots=[];
    let next;
    for(let i=values.length-1;i>=0;i--){
        let [l,h]=values[i];
        if(next!==undefined){
            l=max(l,next+bounds[i][0]);h=min(h,next+bounds[i][1]);
        }
        check(l<=h,'invalid path');
        next=(l+h)/2n;
        knots.unshift(next);
    }
    return {hi,factor,knots,unit,u};
}

// Refine between already certified bounds. The floating-point search
// chooses candidates only, including multipliers for the lower bound.
function propose(points,uv,baseline){
    const error=integer(uv)*10000n;
    let a=baseline.a,terms=baseline.terms;
    let lower=necessary(points,a,error),upper=sufficient(points,terms,error).hi;
    for(let k=0;k<10 && upper-lower>250000n;k++){
        const fraction=[.5,.35,.65][k%3];
        const ratio=(Number(lower)+Number(upper-lower)*fraction)/1e9;
        let r;
        for(let depth=4;depth>=0;depth--){
            try{r=search(points,0,depth,ratio);break;}
            catch(e){if(!depth || !['iteration limit','unbounded pivot'].includes(e.message))throw e;}
        }
        const l=necessary(points,r.a,error),u=sufficient(points,r.terms,error).hi;
        if(l>lower){lower=l;a=r.a;}
        if(u<upper){upper=u;terms=r.terms;}
        check(lower<=upper,'contradictory bounds');
    }
    return {uv,a,terms};
}

function compute(rows,proof,base,cases){
    const summary=[],knots=[];
    check(cases.length===992,'C14 coverage');
    const free=cases.filter(c=>c.cap==='free');
    check(free.map(c=>c.id).every((id,i)=>id===i) && free.length===248,'rest order');
    check(free.filter(c=>c.u100==='excluded').map(c=>c.id).join(',')===special.join(','),'exceptions');
    // Reuse the previously certified linear witnesses for the controls.
    let controls=0;
    for(const r of free)if(!special.includes(r.id)){
        const points=inspect(rows[r.id]);
        check(base[r.id].some(m=>curve(points,m).upper<=1000000n),'linear control');
        controls++;
    }
    check(controls===244 && proof.length===special.length*3,'study size');
    for(const [index,r] of proof.entries()){
        const {id,uv}=r;
        check(id===special[Math.floor(index/3)] && uv===[100,50,200][index%3],'design order');
        const points=inspect(rows[id]),error=integer(uv)*10000n;
        const lower=necessary(points,r.a,error);
        const {hi,factor,knots:path,unit,u}=sufficient(points,r.terms,error);
        const linear=base[id].some(m=>curve(points,m).upper<=error);
        const upper=linear?scale:hi;
        check(lower<=upper && upper-lower<=20000000n,'gain bracket');
        const fmt=x=>(Number(x)/1e9).toFixed(9);
        summary.push({id,uv,lower:fmt(lower),upper:fmt(upper),width:fmt(upper-lower),
            linear:+linear,factor:linear?'':fmt(factor),modes:linear?'':r.terms.length});
        if(uv!==100)continue;
        for(let j=0;j<points.length;j++){
            const p=points[j],y=Number(path[j])/Number(unit)/1e7;
            const mid=u[j][0]+u[j][1],drop=j?u[j-1][0]+u[j-1][1]-mid:null;
            const slope=j?Number((path[j-1]-path[j])*2n)/Number(factor*scale*drop):'';
            const latent=Number(factor*mid)/Number(2n*scale*P)/1e7;
            check(Math.abs(y-p.y/1e7)<=.10000001,'display residual');
            knots.push({id,k:p.k,seconds:p.t/10000,measured:p.y/1e7,example:y,
                residual:y-p.y/1e7,latent,slope});
        }
    }
    return {summary,knots};
}
function tests(){
    const points=[0,1,2].map(i=>({k:i+1,t:1200000*(i+1),y:[10000000,5000000,2500000][i]}));
    const x=Math.round(1e15*.5**(1/1200000));
    const a=sufficient(points,[[x,20000000]],100n);
    check(a.hi<=scale+2n,'linear decay');
    const curved=points.map((p,i)=>({...p,y:[12000000,5000000,2500000][i]}));
    const b=sufficient(curved,[[x,20000000]],100n);
    check(b.hi>1399700000n && b.hi<1400100000n,'nonlinear interpolation');
    // The zero-sum contrast here encodes (1-x)(1-2x)^2.
    const v=[18,9,3,0].map((y,i)=>({k:i+1,t:(i+1)*1200000,y:y*1e7}));
    const d=[1,-5,8,-4].map((w,i)=>[i+1,w*1e12]);
    const lower=necessary(v,d,1000000n);
    check(lower===232n*scale/220n,'four-point bound');
}
function main(args){
    const write=args.at(-1)==='--write';
    if(write)args.pop();
    check(!args.length || (args.length===1 && args[0]==='--search'),
        'usage: node response.cjs [--search] [--write]');
    tests();
    const {read,save}=files(),rows=loadRows(read),pending={};
    const base=JSON.parse(read('compatibility_evidence.json'));
    const name='response_evidence.json';
    const proof=args.length?special.flatMap(id=>[100,50,200].map(uv=>({
        id,...propose(inspect(rows[id]),uv,base[id].find(r=>r.cap===0))
    }))):JSON.parse(read(name));
    if(args.length)pending[name]=JSON.stringify(proof)+'\n';
    const {summary,knots}=compute(rows,proof,base,readTable(read('compatibility_cases.csv')));
    pending['response_summary.csv']=csv(summary);
    pending['response_knots.csv']=csv(knots);
    save(pending,write);
    console.log('Checked 12 slope-ratio brackets and 244 linear controls.');
}
module.exports={sufficient};
if(require.main===module)main(process.argv.slice(2));
