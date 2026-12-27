// C10. Exact integer checks of a minimax error bracket for positive exponential
// mixtures with unrestricted baseline and total initial amplitude at most one.
'use strict';
function check(ok,s){ if(!ok) throw Error(s); }
const scale=10n**12n;
const nodes=[88089951054n,318743143763n,604068364951n,838129020380n,963550664180n];
const add=(a,b)=>a+b, mul=(a,b)=>a*b;
const digits=(x,d=scale)=>String(x/d)+'.'+String(x%d).padStart(String(d).length-1,'0');
const abs=x=>x<0n?-x:x;
function witness(){
    // Common-denominator weights, proportional to 1/(x(1-x) product of differences).
    const denominators=nodes.map((x,i)=>x*(scale-x)*nodes.reduce((v,y,j)=>v*(i===j?1n:x-y),1n));
    const all=denominators.reduce(mul,1n), w=denominators.map(d=>all/d);
    const pos=w.filter(v=>v>0n).reduce(add,0n), neg=-w.filter(v=>v<0n).reduce(add,0n);
    check(pos>=neg && neg>0n && nodes.every(x=>x>0n && x<scale),'mass or node');
    const moment=k=>w.reduce((s,v,i)=>s+v*nodes[i]**BigInt(k),0n);
    const first=moment(1);
    for(let k=2;k<=5;k++)check(moment(k)===first*scale**BigInt(k-1),'early equality');
    const distance=abs(moment(30)-first*scale**29n);
    const lower=distance*scale/(2n*pos*scale**30n);
    return {lower,nodes:nodes.map((x,i)=>({x:digits(x),mass:Number(w[i])/Number(pos)})),
            baseline:-Number(first)/Number(scale*pos)};
}

function choose(n,k) {
    if(k>n)return 0n;
    let r=1n;
    for(let j=1;j<=k;j++)r=r*BigInt(n-j+1)/BigInt(j);
    return r;
}
const c=[5452669718065234n,-47288873567626844n,143553951165504500n,-177900446282702550n];
const unit=10n**15n;
c.push(unit-c.reduce(add,0n));
const L=-1n,U=201196745491n;
function enclosure(){
    // q(x)-x^30 in Bernstein form. Every subdivision maintains an exact,
    // common integer denominator. Each leaf is bounded by its coefficient range.
    const n=30, factor=c.map((_,i)=>choose(n,i+1)).reduce(mul,1n);
    const D=unit*factor;
    const b=Array.from({length:n+1},(_,j)=>c.reduce((s,v,i)=>
        s+v*choose(j,i+1)*(factor/choose(n,i+1)),0n)-(j===n?D:0n));
    check(b[0]===0n && b[n]===0n,'endpoint');
    let leaves=0,depth=0;
    function visit(row,d,h) {
        if(row.every(v=>v*scale>=L*d && v*scale<=U*d)) {
            leaves++;
            depth=Math.max(depth,h);
            return;
        }
        check(h<30,'enclosure failed');
        const left=[],right=[];
        for(let j=0;j<=n;j++) {
            left.push(row[0]<<BigInt(n-j));
            right.push(row.at(-1)<<BigInt(n-j));
            row=row.slice(1).map((v,i)=>v+row[i]);
        }
        const next=d<<BigInt(n);
        visit(left,next,h+1);
        visit(right.reverse(),next,h+1);
    }
    visit(b,D,0);
    return {upper:(U-L+1n)/2n,leaves,depth};
}

function report(){
    const a=witness(),b=enclosure();
    check(a.lower===100598372745n && b.upper===100598372746n,'certified interval');
    const lines=['quantity,value',
        'lower_per_unit,'+digits(a.lower),'upper_per_unit,'+digits(b.upper),
        'lower_at_200_mV,'+digits(200n*a.lower),'upper_at_200_mV,'+digits(200n*b.upper),
        'leaves,'+b.leaves,'max_depth,'+b.depth,
        'q_lo_times_1e12,'+L,'q_hi_times_1e12,'+U,
        ...c.map((v,i)=>'q'+(i+1)+'_times_1e15,'+String(v))];
    const curves=['index,lower_curve_mV,upper_curve_mV'];
    // Plotting samples relative to the second curve's unconstrained constant.
    // The rational test above proves the bracket independently of these floats.
    const at=(k,first)=>200*((first?a.baseline:0)+a.nodes.reduce((s,n)=>
        s+Math.max(first?n.mass:-n.mass,0)*(+n.x)**k,0));
    for(let k=0;k<=30;k++)curves.push([k,at(k,true).toFixed(8),at(k,false).toFixed(8)].join(','));
    const supports=['x,lower_amplitude_mV,upper_amplitude_mV,tau_s',...a.nodes.map(v=>
        [v.x,(200*Math.max(v.mass,0)).toFixed(9),(200*Math.max(-v.mass,0)).toFixed(9),
          (-120/Math.log(+v.x)).toFixed(6)].join(','))];
    lines.push('lower_baseline_mV,'+(200*a.baseline).toFixed(9),'upper_baseline_mV,0');
    return {certificate:lines.join('\n')+'\n',example:curves.join('\n')+'\n',nodes:supports.join('\n')+'\n'};
}
function main(args) {
    const fs=require('node:fs'), path=require('node:path');
    const write=args.includes('--write');
    const files=report();
    for(const [k,v] of Object.entries(files)){
        const file=path.join(__dirname,'..','results','recovery_'+k+'.csv');
        if(write)fs.writeFileSync(file,v);
        else check(fs.readFileSync(file,'utf8').replace(/\r\n/g,'\n')===v,'stale certificate '+k);
    }
    console.log('Proved minimax error ratio between 0.100598372745 and 0.100598372746.');
}
module.exports={report};
if(require.main===module)main(process.argv.slice(2));
