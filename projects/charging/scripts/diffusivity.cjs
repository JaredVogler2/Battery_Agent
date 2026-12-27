// C30. Prescribed diffusivity, identical average, physical current cap of 2.
'use strict';
const {check, result} = require('../../../tools/evidence.cjs')(__dirname);

const {times,step,inverse,envelope}=require('./sphere.cjs');

// Constant physical current is 1/d on the integrated diffusivity clock.
function physicalCC(theta,phases) {
    let x=0,last=0;
    const history=[], peaks=[];
    for (const [d,duration] of phases) {
        history.push([x,1/d-last]);
        x+=d*duration;
        last=1/d;
        let value=0;
        for(const [s,jump] of history) value+=jump*step(theta*(x-s));
        peaks.push(value/(3*theta));
    }
    check(Math.abs(x-1)<1e-12,'clock');
    return peaks;
}

function ceiling(theta,e,d) {
    const first=2/d, second=2/(2-d), b=d/2;
    // Contact occurs before b since S is concave and first*b=1.
    const [lower,upper]=e.optimal(first);
    const P=upper*e.S;
    check(P<first*step(theta*b),'late contact');
    let l=0,h=b;
    for(let j=0;j<45;j++){
        const t=(l+h)/2;
        if (first*step(theta*t)<P) l=t;
        else h=t;
    }
    // Inverse flux decreases after contact. Opposite ordering of G(s)
    // and W(b-s) bounds its switch value by the product of means.
    const after=P*(inverse(theta,b).B-inverse(theta,b-h).B)/h;
    const test=first<=second || after<second-1e-8;
    // When inconclusive use the smaller ceiling throughout as a witness.
    const hi=test ? upper : e.optimal(second)[1];
    const scale=e.S/(3*theta);
    return {lower:lower*scale,upper:hi*scale,contact_hi:h,
        switch_bound:after,second_ceiling:second,method:test?'matched':'bracket'};
}
const rows=[];
const verdict=(lo,hi,cap)=>lo>cap?'no':hi<cap?'yes':'open';
for(const theta of times) {
    const e=envelope(theta,4096);
    const absolute=1/(3*theta*e.B);
    for (const d of [.5,1,1.5]) {
        const [mid,end]=physicalCC(theta,[[d,.5],[2-d,.5]]);
        const CC=Math.max(mid,end);
        const f=ceiling(theta,e,d);
        const lo=f.lower/CC, hi=f.upper/CC;
        check(f.lower>=absolute-1e-9 && f.lower<=f.upper && hi<=1+1e-9,'ordering');
        if (d===1) check(Math.abs(CC-e.S/(3*theta))<1e-12,'constant case');
        rows.push({theta,d_first:d,d_second:2-d,mid,end,CC,absolute,relative:absolute/CC,
            log_coefficient:d/(Math.PI*theta*e.B**2),...f,ratio_lo:lo,ratio_hi:hi,
            drop_10pct:verdict(lo,hi,.9),drop_20pct:verdict(lo,hi,.8)});
    }
}
const contrast=rows.filter(x=>x.theta===.3);
check(contrast[0].upper<contrast[2].lower && contrast[0].ratio_lo>.9 &&
    contrast[2].ratio_hi<.8,'reference reversal');
const up=physicalCC(.1,[[.25,.5],[1.75,.5]]);
const split=physicalCC(.1,[[.25,.45],[1.75,.5],[.25,.05]]);
check(Math.max(...up)>Math.max(...split) && up[1]<split[2],'terminal vs peak');
result('diffusivity.csv',rows);
result('diffusivity_order.csv',[{order:'ascending',first:up[0],second:'',last:up[1],peak:Math.max(...up)},
    {order:'split',first:split[0],second:split[1],last:split[2],peak:Math.max(...split)}]);
console.log('Checked '+rows.length+' diffusivity cases, '+rows.filter(r=>r.method==='bracket').length+
    ' with wider bounds, and a terminal-value counterexample.');
