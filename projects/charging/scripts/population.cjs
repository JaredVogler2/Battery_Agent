// C28–C29. Total particle volume and exposed area held fixed.
'use strict';
const {check, result} = require('../../../tools/evidence.cjs')(__dirname);

const {times,step,inverse}=require('./sphere.cjs');
const sum=xs=>xs.reduce((a,b)=>a+b,0);
const pairs=[
    ['mono',[[1,1]]],
    ...[.1,.25,.5,.75].map(d=>['spread_'+d,[[.5,1-d],[.5,1+d]]]),
    ['minority',[[.01,.25],[.99,.9975/.99]]]
];
function model(spec,theta) {
    const g=spec.map(([area,r])=>{
        const x2=theta/(r*r);
        const uptake=3*x2*inverse(x2,1).B;
        return {area,r,w:area*r,x2,uptake,CC:r*step(x2)/(3*theta)};
    });
    check(Math.abs(sum(g.map(j=>j.w))-1)<1e-12 && Math.abs(sum(g.map(j=>j.area))-1)<1e-12,'control');
    return g;
}
function limits(g,theta) {
    const B=sum(g.map(j=>j.w*j.uptake)), floor=1/B;
    const xMin2=Math.min(...g.map(j=>j.x2));
    const moment=sum(g.map(j=>j.w/j.x2))/15;
    const high=1+moment, low=1+moment*(1-Math.exp(-(Math.PI**2)*xMin2));
    const small=g[0];
    const equalFlux=1/(small.r*small.uptake);
    return {B,floor,log_coefficient:9*theta/(Math.PI*B**2),
        cc_lo:low,cc_hi:high,relative_lo:floor/high,relative_hi:Math.min(1,floor/low),
        uniform_flux_floor:equalFlux,uniform_flux_CC:small.CC,
        uniform_flux_relative:equalFlux/small.CC};
}

// Radial finite volumes. Eliminate the common surface value at each
// backward-Euler step using the total flux balance, never prescribing a
// flux split between classes. Return both inventory and peak diagnostics.
function solve(g,N,steps,kappa=0) {
    const h=1/N;
    const vol=Array.from({length:N},(_,j)=>((j+1)**3-j**3)*h**3/3);
    function setup({w,x2,area}) {
        const l=[],d=[],u=[];
        for(let j=0;j<N;j++){
            const f=x2/(steps*vol[j]);
            l.push(-f*(j*h)**2/h);
            const right=j<N-1?((j+1)*h)**2/h:2/h;
            d.push(1-l[j]+f*right);
            u.push(j<N-1?-f*right:0);
        }
        for(let j=1;j<N;j++){
            l[j]/=d[j-1];
            d[j]-=l[j]*u[j-1];
        }
        function advance(v) {
            for(let j=1;j<N;j++) v[j]-=l[j]*v[j-1];
            v[N-1]/=d[N-1];
            for(let j=N-2;j>=0;j--) v[j]=(v[j]-u[j]*v[j+1])/d[j];
        }
        const gain=new Float64Array(N), state=new Float64Array(N);
        gain[N-1]=2*x2/(h*steps*vol[N-1]);
        advance(gain);
        const k=6*w*x2/h;
        const beta=kappa*k/area, divisor=1+beta*(1-gain[N-1]);
        return {w,state,gain,advance,k,beta,divisor,keff:k/divisor,area,charge:0};
    }
    const modes=g.map(setup);
    const denom=sum(modes.map(m=>m.keff*(1-m.gain[N-1])));
    check(denom>0,'Schur complement');
    let surface=0, minShare=1, peak=0;
    for(let i=0;i<steps;i++) {
        let rhs=1;
        for(const m of modes) {
            m.advance(m.state);
            rhs+=m.keff*m.state[N-1];
        }
        const s=rhs/denom;
        check(s>=surface-1e-10,'constant-current monotonicity');
        surface=s;
        for (const m of modes) {
            const {gain,state,k,divisor,beta,area}=m;
            const local=(surface+beta*state[N-1])/divisor;
            for(let j=0;j<N;j++) state[j]+=local*gain[j];
            const share=k*(local-state[N-1]);
            check(Math.abs(local+kappa*share/area-surface)<1e-7,'coupling');
            m.charge+=share/steps;
            minShare=Math.min(minShare,share);
            peak=Math.max(peak,local);
        }
    }
    const total=sum(modes.map(m=>3*m.w*sum(vol.map((v,i)=>m.state[i]*v))));
    check(Math.abs(total-1)<1e-7 && minShare>=-1e-10,'mass or sign');
    for(const m of modes)
        check(Math.abs(m.charge-3*m.w*sum(vol.map((v,i)=>m.state[i]*v)))<1e-7,'class charge');
    return {surface,total,minShare,peak,smallShare:modes[0].charge};
}
const outputs=[], comparisons=[], refinement=[];
for (const theta of times) {
    const mono=limits(model(pairs[0][1],theta),theta);
    for (const [name,spec] of pairs) {
        const g=model(spec,theta), values=limits(g,theta);
        const factor=values.floor/mono.floor;
        check(factor>=1-1e-11 && values.uniform_flux_floor>=values.floor-1e-11,'peak order');
        check(Math.abs(values.log_coefficient/mono.log_coefficient-factor**2)<1e-11,'cost ratio');
        outputs.push({theta,name,...values,absolute_ratio:factor});
        if(theta===1 && name==='spread_0.75')
            check(factor>1.02 && values.relative_hi<.88 && mono.relative_lo>.93,'ranking reversal');
        if (![.01,.1,.3,1].includes(theta) || !['mono','spread_0.5','spread_0.75','minority'].includes(name)) continue;
        let prev=0, delta;
        for(const N of [32,64,128]) {
            const steps=N*N/4;
            const {surface,total,minShare}=solve(g,N,steps);
            delta=surface-prev;
            refinement.push({theta,name,N,steps,surface,change:prev?delta:'',inventory_error:total-1,minShare});
            prev=surface;
        }
        const ref=name==='mono'?g[0].CC:'';
        if (ref) check(Math.abs(prev/ref-1)<.0005,'single-size CC');
        const error=Math.abs(delta);
        check(prev+error>=values.cc_lo && prev-error<=values.cc_hi,'bounds vs refinement');
        comparisons.push({theta,name,surface:prev,change:delta,relative_floor:values.floor/prev,mono_check:ref});
    }
}
result('population.csv',outputs);
result('population_cc.csv',comparisons);
result('population_refinement.csv',refinement);
console.log('Checked '+outputs.length+' size cases and '+refinement.length+' common-surface solves.');

// C31. Exploratory extension, linear interfacial polarization.
// h is a lower estimate since the exponential sum omits a positive tail.
function kineticFloor(g,kappa) {
    const uMin=Math.min(...g.map(p=>p.r*p.uptake));
    return 1/sum(g.map(({area,r,uptake,x2})=>{
        const h=3*r*x2*inverse(x2,1).W;
        return area*(uMin+(r*uptake-uMin)/(1+kappa*h));
    }));
}
// Extra assumption for the sharper bound: nonnegative surface rise.
function rearranged(g,kappa) {
    const min=Math.min(...g.map(p=>p.r*p.uptake));
    let capacity=0;
    for(const {area,r,x2} of g) {
        const saved=t=>3*r*x2*inverse(x2,1-t).B;
        let lo=0, hi=1;
        for(let j=0;j<45;j++){
            const t=(lo+hi)/2;
            if(t<kappa*(saved(t)-min)) lo=t;
            else hi=t;
        }
        // saved is decreasing, so use the left endpoint for an upper estimate.
        capacity+=area*saved(lo);
    }
    return 1/capacity;
}
const kinetic=[];
for(const theta of [.1,.3,1]) for(const [name,spec] of pairs.slice(-2)) {
    const g=model(spec,theta), refs=limits(g,theta);
    let prev=refs.floor;
    for (const kappa of [0,.1,1,10,100]) {
        const simple=kineticFloor(g,kappa), lower=rearranged(g,kappa);
        check(lower>=simple-1e-9,'deficit bound');
        const coarse=solve(g,64,1024,kappa), fine=solve(g,128,4096,kappa);
        const diff=Math.abs(coarse.peak-fine.peak);
        check(lower>=prev-1e-10 && lower<=refs.uniform_flux_floor+1e-10,'floor nesting');
        check(fine.peak+diff>=lower && diff<.005,'kinetic refinement');
        prev=lower;
        kinetic.push({theta,name,kappa,simple,lower,cc_peak:fine.peak,change:diff,
            min_current_share:fine.minShare,small_charge_share:fine.smallShare,
            inventory_error:fine.total-1});
    }
}
result('population_kinetics.csv',kinetic);
console.log('Checked '+kinetic.length+' linear interface cases at two resolutions.');
