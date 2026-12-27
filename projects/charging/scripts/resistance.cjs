// C23. Compare state-dependent resistances on the published C05 grid.
'use strict';
const {check, result, table} = require('../../../tools/evidence.cjs')(__dirname);
const {grid} = require('./transport.cjs');
const sum = x => x.reduce((a,b) => a+b,0);
const rows = table('transport_grid.csv',['index','multiset','step','heating']);
const rates = grid();
check(rows.length===rates.length, 'grid length');
const profiles = rates.map((r,i) => {
    // Exact q-1 numerators on the common denominator L. The fourth rate
    // follows from fixed time, using integer tenths for the first three.
    const [a,b,c] = r.map(x => Math.round(10*x));
    const D = 5*a*b*c - 60*(a*b + a*c + b*c), L = 48*D;
    const d = [a*D,b*D,c*D,60*a*b*c].map(x => x-L);
    const trend = sum(d.map((v,j) => v*(2*j+1)));
    const H = 1 + sum(d)/(4*L);
    const family = [...r].sort((a,b)=>a-b).map(x=>x.toFixed(9)).join('/');
    check(L>0 && d.every((x,j)=>Math.abs(1+x/L-r[j]/4.8)<1e-12), 'exact rates');
    const row = rows[i];
    check(i===+row.index && row.multiset===family && Math.abs(H-row.heating)<1e-9
        && Math.abs(row.step-.9)>1e-8 && sum(d)>0, 'C05 mismatch '+i);
    const threshold = sum(d.filter(x=>x>0)) / -sum(d.filter(x=>x<0));
    return {i,family,H,L,d,trend,threshold,peak:+row.step};
});
let pairs=0, ties=0;
for (const x of profiles) for (const y of profiles.slice(0,x.i)) {
    if (x.family!==y.family) continue;
    check(BigInt(sum(x.d))*BigInt(y.L)===BigInt(sum(y.d))*BigInt(x.L), 'unequal H');
    pairs++;
    if (BigInt(x.trend)*BigInt(y.L)===BigInt(y.trend)*BigInt(x.L)) ties++;
}
check(pairs===256 && ties===4, 'order comparisons');

function losses({d,L,trend},k) {
    // k = 10 kappa. Compare signs before rounding or division.
    const up = 80*sum(d)+(k-10)*trend;
    const down = 8*k*sum(d)-(k-10)*trend;
    const den = 16*(k+10)*L;
    check([up,down,den].every(Number.isSafeInteger), 'linear trend overflow');
    let num=0, div=0;
    for (let mask=0; mask<16; mask++) {
        const w = d.map((_,j)=>mask & (1<<j) ? k : 10);
        const a = sum(d.map((v,j)=>v*w[j])), b = L*sum(w);
        check(Number.isSafeInteger(a) && Number.isSafeInteger(b), 'corner overflow');
        if (!div || BigInt(a)*BigInt(div)<BigInt(num)*BigInt(b)) {
            num=a;
            div=b;
        }
    }
    check(Math.sign(num)===Math.sign(sum(d.map(x=>x*(x<0?k:10)))), 'corner sign');
    check(num/div<=Math.min(up,down)/den+1e-12, 'minimum envelope');
    return {up:up/den, down:down/den, min:num/div};
}
const summaries=[], examples=[];
const subset = profiles.filter(x=>x.peak<=.9);
check(subset.length===33, 'peak subset');
for (const group of [profiles,subset]) for (const k of [10,12,15,20,30]) {
    const values = group.map(x=>losses(x,k));
    const count = key => values.filter(v=>v[key]<0).length;
    summaries.push({profiles:group.length,kappa:k/10,rising_below:count('up'),
        falling_below:count('down'),corner_below:count('min'),
        min_excess:Math.min(...values.map(v=>v.min)),
        first_zero_kappa:Math.min(...group.map(x=>x.threshold))});
}
const validation = table('transport_profiles.csv',['set','group','profile']);
for (const g of ['2','3']) {
    const row = validation.find(t=>t.set==='validation' && t.group===g);
    const bins = row.profile.split('/').flatMap(s=>{
        const [x,n] = s.split('x').map(Number);
        return Array(n).fill(x);
    });
    const ix = rates.findIndex(r=>bins.length===80 && bins.every((v,i)=>Math.abs(v-r[Math.floor(i/20)])<1e-9));
    check(ix>=0, 'validation lookup');
    const x = profiles[ix], v = losses(x,15);
    examples.push({group:g,index:ix,H:x.H,kappa:1.5,rising_J:1+v.up,falling_J:1+v.down});
}
const floors = table('transport_bounds.csv',['drop_pct','excess_H_floor']).map(row=>{
    const B = +row.excess_H_floor;
    const threshold = (Math.sqrt(1+B)+Math.sqrt(B))**2;
    const guarantee = threshold>1.2 ? (1+B)/(1+.2*Math.sqrt(B)/(2*Math.sqrt(1.2)))-1 : '';
    return {drop_pct:+row.drop_pct,B,kappa_threshold:threshold,excess_floor_if_kappa_1_2:guarantee};
});
result('resistance_grid.csv',summaries);
result('resistance_order.csv',examples);
result('resistance_bounds.csv',floors);
console.log('Checked 224 profiles and '+pairs+' equal-multiset pairs with '+ties+' exact ties.');
