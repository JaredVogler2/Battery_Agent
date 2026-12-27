// S07. Worst-case information from a common duration measurement.
'use strict';
const {check, result} = require('../../../tools/evidence.cjs')(__dirname);

const {sample,bounds,combined,checkShape}=require('./auxiliary.cjs');
const group=sample('cold_cycles.csv');
const groups=['Na_HP','LFP'].map(m=>group(m,'CP',2).map(bounds));
const cells=groups.flat();
const mean=rows=>rows.reduce((s,x)=>s+x,0)/rows.length;
const cost=({D,O},p)=>1000*(D+.024*p)/O;
const tol=1e-7;
for(const {points} of cells)
    check(points.at(-2).t>4 && points.at(-2).t<5 && points.at(-1).t>8,'last gap');

// An interval upper bound uses decreasing consumption within every possible
// completion. At equal endpoints this evaluates the exact pointwise width.
function prior(a,b,p) {
    return groups.reduce((s,g)=>s+cost(combined(g,a,false),p)-cost(combined(g,b,true),p),0);
}
function maximize(start,stop,p) {
    const knots=[...new Set([start,stop,...cells.flatMap(c=>c.knots)
        .filter(t=>start<t && t<stop)])].sort((a,b)=>a-b);
    let best=-Infinity, t=0, count=0;
    function visit(x) {
        const w=prior(x,x,p);
        if (w>best) { best=w; t=x; }
    }
    function split(x,y) {
        count++;
        if (prior(x,y,p)<=best+tol) return;
        const mid=(x+y)/2;
        check(x<mid && mid<y && count<100000,'refinement');
        visit(mid);
        split(x,mid);
        split(mid,y);
    }
    knots.forEach(visit);
    for(let j=1;j<knots.length;j++) split(knots[j-1],knots[j]);
    return {best,t,count};
}

// Two completions that are identical through 5 h. At seven hours the
// companion lies on the chord from the shared five-hour point to the end.
const witnesses=[];
function lateWidth(p) {
    return groups.reduce((w,g)=>{
        const companion=g.map(cell=>{
            const {id,points}=cell, a=points.at(-2), b=points.at(-1);
            const seven=cell.at(7,true);
            const blend=(x,y,t)=>{
                const f=(t-x.t)/(y.t-x.t);
                const O=x.O+f*(y.O-x.O), D=x.D+f*(y.D-x.D);
                return {t,O,D,I:O+D};
            };
            const five=blend(a,seven,5), other=blend(five,b,7);
            for(const point of [seven,other]) checkShape([...points.slice(0,-1),five,point,b]);
            if(p===0) witnesses.push({cell:id,input5:five.I,output5:five.O,
                input7_a:seven.I,output7_a:seven.O,input7_b:other.I,output7_b:other.O});
            return other;
        });
        return w+cost({D:mean(companion.map(x=>x.D)),O:mean(companion.map(x=>x.O))},p)
            -cost(combined(g,7,true),p);
    },0);
}
function fraction(a,b,t,z) {
    const ratio=(t-a)*(b-z)/((z-a)*(b-t));
    return Math.min(ratio,1/ratio);
}
// For every z in [6,7] the range of each concave chord deficit contracts
// by at least lambda times its original width in the last gap.
function lateUpper(x,y,p,errorWh=0) {
    return groups.reduce((sum,g)=>{
        const ends=g.map(c=>{
            const a=c.points.at(-2).t,b=c.points.at(-1).t;
            const lambda=Math.min(fraction(a,b,x,7),fraction(a,b,y,6));
            const u=c.at(x,false), v=c.at(y,true);
            check(lambda>=0 && lambda<=1 && u.D>=v.D-1e-10 && v.O>=u.O-1e-10,'span');
            // At z, two completions within one error interval can differ by
            // 2e in O and by 4e in D. Propagation coefficients are <= 1.
            return {D:u.D,O:u.O,r:Math.min(u.D-v.D,(u.D-v.D)*(1-lambda)+4*errorWh),
                s:Math.min(v.O-u.O,(v.O-u.O)*(1-lambda)+2*errorWh)};
        });
        const [D,O,r,s]=['D','O','r','s'].map(k=>mean(ends.map(c=>c[k])));
        const d=D+.024*p;
        check(d>=r && r>=-1e-10 && s>=-1e-10,'cost range');
        return sum+1000*(d/O-(d-r)/(O+s));
    },0);
}

const results=[], late=[];
for(const p of [0,1.71,4.42]) {
    const full=maximize(2,8,p), floor=maximize(2,4,p), mid=maximize(4,5,p);
    const companion=lateWidth(p);
    let max=0, noisy=0;
    for(let i=0;i<300;i++){
        const x=5+i/100,y=5+(i+1)/100;
        const bound=lateUpper(x,y,p);
        const robust=lateUpper(x,y,p,.0004);
        max=Math.max(max,bound);
        noisy=Math.max(noisy,robust);
        late.push({load_mW:p,from_h:x,to_h:y,width_upper:bound,width_upper_0p4mWh:robust});
    }
    // For any intermediate load use this same attainable duration as a
    // lower bound. The pointwise differences are affine in the load.
    const witness=prior(3.2842363938,3.2842363938,p);
    check(witness<=floor.best+tol && noisy>=max && noisy<witness &&
        mid.best+tol<witness && companion>floor.best+tol,'minimax separation');
    results.push({load_mW:p,fixed_early_width:witness,before:full.best,before_at_h:full.t,after:floor.best,after_at_h:floor.t,
        reduction_pct:100*(1-floor.best/full.best),early_design_lower:companion,
        middle_upper:mid.best+tol,late_upper:max,late_upper_0p4mWh:noisy,search_tolerance:tol});
}
result('measurement_design.csv',results);
result('measurement_witnesses.csv',witnesses);
result('measurement_bounds.csv',late);
console.log('Checked three loads, eight pairs of completions and '+late.length+' interval bounds.');
