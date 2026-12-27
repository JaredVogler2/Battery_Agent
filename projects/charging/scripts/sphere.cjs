// C25–C27. Peak surface rise for a homogeneous spherical particle.
'use strict';
const {check, result, artifact} = require('../../../tools/evidence.cjs')(__dirname);

const {grid} = require('./transport.cjs');
const times = [.0001,.001,.01,.03,.1,.3,1,3,10];
const ceilings = [5/3,2,3,5,10,Infinity];
const pi2 = Math.PI**2, cutoff=48;
const eigen = [0];
function a(n) {
    if (n===eigen.length) {
        // Fixed point for tan(lambda)=lambda avoids tangent near its poles.
        const hi=(n+.5)*Math.PI;
        let x=hi;
        for (let j=0;j<14;j++) x=hi-Math.atan(1/x);
        check(Math.abs(x+Math.atan(1/x)-hi)<1e-10,'spectrum');
        eigen.push(x*x);
    }
    return eigen[n];
}
// u=theta*t. Include the mean rise 3u.
function step(u) {
    if (u===0) return 0;
    let tail=0;
    for (let n=1;pi2*n*n*u<cutoff;n++) {
        const v=a(n);
        tail+=Math.exp(-v*u)/v;
    }
    return 3*u+.2-2*tail;
}
function inverse(theta,t) {
    if (t===0) return {W:Infinity,B:0};
    let sum=0, tail=0;
    for (let n=1;pi2*n*n*t*theta<cutoff;n++) {
        const v=pi2*n*n, e=Math.exp(-v*t*theta);
        sum+=e;
        tail+=e/v;
    }
    return {W:2*sum,B:(1/3-2*tail)/theta};
}
function envelope(theta,N) {
    const S=step(theta), B=inverse(theta,1).B;
    const nodes=Array.from({length:N+1},(_,i)=>({
        ...inverse(theta,1-i/N),y:step(theta*i/N)/S
    }));
    const bins=[];
    for(let j=0;j<N;j++) {
        const x=nodes[j],y=nodes[j+1];
        const mass=S*Math.max(0,x.B-y.B);
        check(x.B+1e-12>=y.B && x.W<=y.W+1e-12 && x.y<y.y,'kernel order');
        bins.push({l:x.y,r:y.y,mid:step(theta*(j+.5)/N)/S,mass,
            shift:S*(y.W-x.W)/(4*N)});
    }
    function charge(L,m) {
        if (!Number.isFinite(L)) return [m*S*B,m*S*B];
        let lo=0,hi=0;
        for(const b of bins) {
            const l=Math.min(m,L*b.l), r=Math.min(m,L*b.r);
            lo+=b.mass*(l+r)/2;
            hi+=l===r ? b.mass*r : Math.min(b.mass*r,b.mass*Math.min(m,L*b.mid)+(r-l)*b.shift);
        }
        check(lo<=hi+1e-11,'quadrature order');
        return [lo,hi];
    }
    function optimal(L) {
        if(L===Infinity) return [1/(S*B),1/(S*B)];
        function root(i) {
            let low=0,high=1;
            for(let j=0;j<36;j++){
                const m=(high+low)/2;
                if(charge(L,m)[i]<1)low=m;
                else high=m;
            }
            return i?low:high;
        }
        return [root(1),root(0)];
    }
    const [lo,hi]=charge(1,1);
    check(lo<1+1e-10 && hi>1-1e-10,'unit-current closure');
    return {charge,optimal,S,B,lo,hi};
}

function moment(theta,M) {
    const S=step(theta), P=M*S;
    const {W,B}=inverse(theta,1), delta=P*B-1;
    if (delta<=0) return {slack:delta,offset:'',H_floor:'',J_floor_1_2:''};
    const A=1/Math.sqrt(Math.PI*theta), b=Math.min(1,A*A);
    let H=1,offset='';
    for(let n=-220;n<=20;n++) {
        const h=10**(n/20);
        const mu=2/(Math.sqrt(1+h)+Math.sqrt(h));
        const V=Math.log1p(1/h)-mu*mu;
        const lower=2*A*Math.asinh(Math.sqrt(b/h))-2*(Math.sqrt(b+h)-Math.sqrt(h));
        const m=P*lower-delta/Math.sqrt(1+h)-delta*A/(h*W);
        const bound=1+Math.max(0,m-mu)**2/V;
        if(bound>H) {H=bound;offset=h;}
    }
    const k=1.2;
    const J=H>=1+k?1+(H-1)/k:H/(1+(k-1)*Math.sqrt(H-1)/(2*Math.sqrt(k)));
    return {slack:delta,offset,H_floor:H,J_floor_1_2:Math.max(H/k,H>1+(k-1)**2/(4*k)?J:0)};
}

function peak(theta,rates) {
    const q=rates.map(x=>x/4.8);
    const start=[0];
    for(const x of q) start.push(start.at(-1)+.25/x);
    check(Math.abs(start[4]-1)<1e-12, 'fixed time');
    const rise = u=>theta===0?Math.sqrt(u):step(theta*u)/step(theta);
    return Math.max(...q.map((_,j)=>{
        let y=0;
        for(let i=0;i<=j;i++) y+=(q[i]-(q[i-1]||0))*rise(start[j+1]-start[i]);
        return y;
    }));
}
module.exports={times,step,inverse,envelope};
if (require.main===module) run();
function run() {
    const policies=grid(), limits=[], losses=[], summary=[];
    const simulated=policies.map((r,index)=>({index,planar:peak(0,r)}));
    check(simulated.filter(x=>x.planar<=.9).length===33,'C05 comparison');
    for(const theta of times) {
        const e=envelope(theta,4096), coarse=envelope(theta,1024);
        const best=e.optimal(Infinity)[0], ratio=e.optimal(5/3)[0];
        let previous=1;
        for(const L of ceilings) {
            const [low,high]=e.optimal(L), [l,h]=coarse.optimal(L);
            check(low<=high && high-low<.00001 && low>=l-1e-10 && high<=h+1e-10,'refinement');
            check(low<=previous+1e-10 && high>=best-1e-10,'rate nesting');
            previous=high;
            const response=m=>{
                const [a,b]=e.charge(L,m);
                if (a>1 && high<m) return 'yes';
                if (b<1 && low>m) return 'no';
                throw Error('classification unresolved');
            };
            limits.push({theta,rate_ratio:L===Infinity?'unbounded':L,peak_lo:low,peak_hi:high,
                coarse_width:h-l,drop_10pct:response(.9),drop_20pct:response(.8)});
        }
        for(const m of [.9,.8]) losses.push({theta,cap:m,...moment(theta,m)});
        const values=policies.map((r,i)=>{
            const M=peak(theta,r);
            simulated[i]['theta_'+theta]=M;
            check(M>=ratio-1e-9 && Math.min(Math.abs(M-.9),Math.abs(M-.8))>1e-8,'grid check');
            return M;
        });
        summary.push({theta,S:e.S,B:e.B,inventory_floor:3*theta/e.S,infimum:best,
            log_coefficient:1/(Math.PI*theta*e.B**2),unit_charge_lo:e.lo,unit_charge_hi:e.hi,
            best_grid_peak:Math.min(...values),grid_10pct:values.filter(x=>x<=.9).length,
            grid_20pct:values.filter(x=>x<=.8).length});
    }
    result('sphere_limits.csv',limits);
    result('sphere_losses.csv',losses);
    result('sphere_grid.csv',simulated);
    result('sphere_summary.csv',summary);
    console.log('Verified '+limits.length+' ceiling comparisons and '+policies.length*times.length+' finite-sphere peaks.');

    // Only the nine evaluated times are shown. Lines guide the eye.
    function figure() {
        const X=t=>(92+154*(4+Math.log10(t))).toFixed(2);
        const Y=M=>(423-1300*(1-M)).toFixed(2);
        const series=[
            ['Unrestricted infimum','#00676b',92,summary.map(r=>r.infimum)],
            ['Ceiling of 5/3 times mean','#80549a',372,limits.filter(x=>x.rate_ratio===5/3).map(x=>(x.peak_lo+x.peak_hi)/2)],
            ['Best of 224','#b54817',677,summary.map(r=>r.best_grid_peak)]
        ];
        const lines=[
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 956 508" width="956" height="508" role="img" aria-labelledby="title desc">',
            '<title id="title">Reduction in peak surface rise under three current constraints</title>',
            '<desc id="desc">At dimensionless time 0.1 the unrestricted reduction approaches 20.01 percent, a finite ceiling permits 16.55 percent, and the grid achieves 12.62 percent.</desc>',
            '<rect width="956" height="508" fill="white"/>',
            '<g font-family="Arial, sans-serif" font-size="15" fill="#23354b">',
            '<text x="32" y="34" font-size="22" font-weight="bold">How much can the peak surface rise fall?</text>',
            '<text x="32" y="61">Reduction relative to constant current at equal total charge and time (%)</text>'
        ];
        for(const p of [0,5,10,15,20]){
            const y=423-13*p;
            lines.push('<path d="M92 '+y+'H862" stroke="'+(p%10===0?'#a7b5bf':'#d7dfe6')+'"/>',
                '<text x="71" y="'+(y+5)+'" text-anchor="end">'+p+'</text>');
        }
        for(const t of [.0001,.001,.01,.1,1,10])lines.push('<text x="'+X(t)+'" y="450" text-anchor="middle">'+t+'</text>');
        lines.push('<text x="477" y="485" text-anchor="middle">Dimensionless diffusion time DT/a² (log scale)</text>');
        for(const [j,[title,color,x,values]] of series.entries()) {
            const pts=times.map((t,i)=>X(t)+','+Y(values[i])).join(' ');
            const dash=['',' stroke-dasharray="8 4"',' stroke-dasharray="3 4"'][j];
            lines.push('<path d="M'+x+' 96h36" stroke="'+color+'" stroke-width="3"'+dash+'/>',
                '<text x="'+(x+46)+'" y="101">'+title+'</text>',
                '<polyline points="'+pts+'" fill="none" stroke="'+color+'" stroke-width="2.5"'+dash+'/>');
            times.forEach((t,i)=>lines.push('<circle cx="'+X(t)+'" cy="'+Y(values[i])+'" r="'+(5-j)+'" fill="'+color+'"/>'));
        }
        lines.push('</g>','</svg>');
        return lines.join('\n')+'\n';
    }
    artifact('sphere.svg',figure());
}
