// C24. Verify weighted diffusion windows with exact rational inequalities.
'use strict';
const {check, result} = require('../../../tools/evidence.cjs')(__dirname);

// All coefficients below are integers. Units for m, kappa, c, v and weights
// are 1/10000. Radii (square roots of window lengths) are in thousandths.
const witnesses = [
    [9000,12000,10100,15181, [[160,270],[280,530],[380,2929],[420,1141]]],
    [9000,14000,10000,14894, [[170,301],[240,323],[330,2420],[400,704]]],
    [8000,12000,12800,127993,[[400,2045],[600,5151],[750,14166],[850,24079],[900,22702],[925,73846]]],
    [8000,32000,10000,120265,[[300,2867],[550,12974],[900,15862],[925,92480]]]
];
const U = 10000n, P = 10n**12n, N = 20000n;
const positive = n => n > 0n ? n : 0n;
const max = (a,b) => a > b ? a : b;

// sin(j/N) <= x - x^3/3! + ... + x^13/13! for x=j/N <= 1.57079.
// Use the common denominator 13! N^13 and Horner evaluation.
const den = 6227020800n * N**13n;
function sineUpper(j) {
    const x = j*j;
    let y = 1n;
    for (const [p,a] of [[2n,-156n],[4n,17160n],[6n,-1235520n],
            [8n,51891840n],[10n,-1037836800n],[12n,6227020800n]])
        y = y*x + a*N**p;
    return j*y;
}
const angles = [];
for (let j=1n; j*100000n<=157079n*N; j++) {
    const num = sineUpper(j);
    check(num > 0n, 'sine upper bound');
    angles.push(num*num);
}
// At left endpoint i/N, sin(j/N)^2 (1-i/N) <= r^2 proves
// K_r(i/N) >= j/(2 N r). K is nondecreasing on each time bin.
const cache = new Map();
function lowerAngles(radius) {
    if (cache.has(radius)) return cache.get(radius);
    const limit = BigInt(radius)**2n * den**2n * N;
    let j = 0;
    const counts = [];
    for (let i=0n; i<N; i++) {
        const factor = (N-i)*1000000n;
        while (j<angles.length && angles[j]*factor <= limit) j++;
        counts.push(BigInt(j));
    }
    cache.set(radius,counts);
    return counts;
}
function certificate([mt,kt,ct,vt,windows]) {
    const [m,k,c,v] = [mt,kt,ct,vt].map(BigInt);
    check(0n<m && m<U && k>=U && c>=U, 'parameter range');
    let linear = v*P/U;
    const z = Array(Number(N)).fill(linear);
    for (const [radius,weight] of windows) {
        check(radius>0 && radius<1000 && weight>0, 'invalid window');
        const w = BigInt(weight), j = lowerAngles(radius);
        linear -= m*w*P/(U*U);
        for (let i=0; i<z.length; i++)
            z[i] -= (P*w*1000n*j[i]) / (U*2n*N*BigInt(radius));
    }
    // z/P is rounded upward. The supremum over nonnegative q increases
    // with z. Evaluate both endpoint resistances without rounding.
    let gap = linear*4n*k*P*N;
    for (const a of z) {
        const low = positive(c*P/U + a);
        const high = positive(k*c*P/(U*U) + a);
        gap -= max(k*low**2n, U*high**2n);
    }
    const divisor = 4n*k*P**2n*N;
    check(gap>0n, 'inconclusive certificate for '+[mt,kt,ct]);
    return {peak_cap:mt/1e4, kappa:kt/1e4, target_c:ct/1e4, intercept:vt/1e4,
        radii:windows.map(([r])=>r/1000).join('/'),
        weights:windows.map(([,w])=>w/1e4).join('/'), intervals:Number(N),
        residual_floor_1e12:String(gap*P/divisor),
        joule_floor_1e9:String((c*1000000000n)/U + (gap*U*1000000000n)/(k*divisor))};
}
const proofs = witnesses.map(certificate);
result('resistance_proofs.csv',proofs);
console.log('Checked '+proofs.length+' diffusion and resistance certificates.');

// Optional cross-check of the proof table, independent of integer kernel
// rounding. Split at the plateaus and use s = b - (b-a)t^2 on [a,b].
function quadrature(witness,panels) {
    const [m,k,c,v] = witness.slice(0,4).map(x=>x/10000);
    const windows = witness[4].map(([r,w])=>[r/1000,w/10000]);
    const edges = [0,...windows.map(([r])=>1-r*r),1].sort((a,b)=>a-b);
    let residual = v-m*windows.reduce((a,[,w])=>a+w,0);
    for (let i=1;i<edges.length;i++) {
        const b=edges[i], span=b-edges[i-1];
        let total=0;
        for (let n=0;n<panels;n++) {
            const t=(n+.5)/panels, s=b-span*t*t;
            let z=v;
            for (const [r,w] of windows)
                z -= w*Math.asin(Math.min(1,r/Math.sqrt(1-s)))/(2*r);
            total+=2*t*span*Math.max(Math.max(0,c+z)**2,Math.max(0,k*c+z)**2/k)/4;
        }
        residual-=total/panels;
    }
    return residual;
}
for (const [i,x] of witnesses.entries()) {
    const a=quadrature(x,8192), b=quadrature(x,32768);
    const floor=Number(proofs[i].residual_floor_1e12)/1e12;
    check(Math.abs(a-b)<1e-7 && floor<=b && b-floor<.001, 'numerical comparison');
    console.log('Numerical residual '+b.toFixed(8));
}
