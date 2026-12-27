// S05–S06. External auxiliary demand at equal useful output.
'use strict';
const {check, result, table, artifact} = require('../../../tools/evidence.cjs')(__dirname);
const mean = xs => xs.reduce((s,x)=>s+x,0)/xs.length;
function sample(file) {
    const rows = table(file, ['model','cell','mode','rate','repeat','discharge_h','input_Wh','output_Wh']);
    check(rows.length===240, 'pair count');
    return (model,mode,repeat) => {
        const sub = rows.filter(r=>r.model===model && r.mode===mode && +r.repeat===repeat);
        const ids = [...new Set(sub.map(r=>r.cell))].sort();
        check(ids.length===4 && sub.length===20, 'sample size');
        return ids.map(id=>{
            const r = sub.filter(x=>x.cell===id).sort((a,b)=>a.discharge_h-b.discharge_h);
            check(r.length===5 && new Set(r.map(x=>x.rate)).size===5, 'rate coverage');
            const points = r.map(x=>({t:+x.discharge_h, I:+x.input_Wh, O:+x.output_Wh, D:x.input_Wh-x.output_Wh}));
            check(points[0].t<2 && points.at(-1).t>8 && points.every(({t,I,O},i)=>
                [t,I,O].every(v=>v>0 && Number.isFinite(v)) && (!i || points[i-1].t<t)), 'bad duty');
            return {id,points};
        });
    };
}
function pool(group,t,axis) {
    const x = v => axis==='hours' ? v : 1/v;
    const cells = group.map(({points})=>{
        const j = points.findIndex(p=>p.t>=t);
        const a = points[j-1], b = points[j];
        const f = (x(t)-x(a.t))/(x(b.t)-x(a.t));
        check(0<=f && f<=1,'extrapolation');
        return {I:a.I+f*(b.I-a.I),O:a.O+f*(b.O-a.O)};
    });
    return {I:mean(cells.map(a=>a.I)), O:mean(cells.map(a=>a.O)), eta:mean(cells.map(a=>a.O/a.I))};
}
function crossover(S,L,axis) {
    const times = [...S,...L].flatMap(g=>g.points.map(x=>x.t)).filter(t=>2<t && t<8);
    const knots = [...new Set([2,...times,8])].sort((a,b)=>a-b);
    const data = knots.map(t=>{
        const {I:i,O:s} = pool(S,t,axis), {I:j,O:l} = pool(L,t,axis);
        check(l>s,'output order');
        return {t,i,s,j,l,p:(j*s-i*l)/(.024*(l-s))};
    });
    const best = data.reduce((a,b)=>b.p>a.p?b:a);
    // Check the three quadratic Bernstein coefficients on every interval.
    const F = (a,b)=>(a.i+.024*best.p)*b.l-(a.j+.024*best.p)*b.s;
    const coefficients = data.map(a=>F(a,a));
    for (let j=1; j<data.length; j++) {
        const a=data[j-1], b=data[j];
        coefficients.push((F(a,b)+F(b,a))/2);
    }
    check(Math.min(...coefficients)>=-1e-10, 'interior maximum unresolved');
    return {break_even_mW:best.p, at_h:best.t, intervals:data.length-1};
}
const omissions = (S,L) => [['',''],...S.flatMap(x=>L.map(y=>[x.id,y.id]))];
function compareDuties() {
    const scans=[], margins=[];
    for (const temp_C of [25,10]) {
        const group = sample(temp_C===25?'cycles.csv':'cold_cycles.csv');
        for (const mode of ['CP','CC']) for (const model of ['Na_HP','Na_HE'])
        for (const repeat of [1,2]) for (const axis of ['hours','inverse_hours']) {
            const key = {temp_C,mode,model,repeat,axis};
            const S=group(model,mode,repeat), L=group('LFP',mode,repeat);
            for (const [omit_Na,omit_LFP] of omissions(S,L)) {
                const sn = S.filter(x=>x.id!==omit_Na), lf = L.filter(x=>x.id!==omit_LFP);
                scans.push({...key,omit_Na,omit_LFP,...crossover(sn,lf,axis)});
            }
            for (const hours of [2,4,8]) {
                const a=pool(S,hours,axis), b=pool(L,hours,axis);
                margins.push({...key,hours,input_Na_Wh:a.I,output_Na_Wh:a.O,input_LFP_Wh:b.I,output_LFP_Wh:b.O,
                    delta_Wh_per_kWh:1000*(a.I/a.O-b.I/b.O),slope_per_mW:24*(1/a.O-1/b.O),
                    mean_efficiency_delta_Wh_per_kWh:1000*(1/a.eta-1/b.eta)});
            }
        }
    }
    const summary = scans.filter(x=>!x.omit_Na).map(x=>{
        const {temp_C,mode,model,repeat,axis} = x;
        const subset = scans.filter(y=>y.omit_Na && y.temp_C===temp_C && y.mode===mode &&
            y.model===model && y.repeat===repeat && y.axis===axis).map(y=>y.break_even_mW);
        check(subset.length===16, 'omission count');
        return {temp_C,mode,model,repeat,axis,pooled_mW:x.break_even_mW, at_h:x.at_h,
            omission_low_mW:Math.min(...subset),omission_high_mW:Math.max(...subset),
            omissions_above_1mW:subset.filter(p=>p>1).length};
    });
    const cp = scans.filter(r=>r.mode==='CP');
    check(cp.length===272 && cp.every(x=>x.break_even_mW<1.71),'CP boundary');
    check(cp.every(x=>x.break_even_mW<0 || (x.model==='Na_HP' && (x.repeat===2 || x.omit_Na))), 'CP sign');
    check(scans.some(x=>x.mode==='CC' && !x.omit_Na && x.break_even_mW>1.71),'CC counterexample');
    result('auxiliary.csv',scans);
    result('auxiliary_summary.csv',summary);
    result('auxiliary_margins.csv',margins);
    console.log('Checked '+scans.length+' continuous comparisons and '+margins.length+' fixed durations.');
}

// S06. Identify what the CP data allow without choosing an interpolant.
// A line is stored as a pair of intercept and slope.
const value = ([u,v],t)=>u+v*t;
function line(a,b,key) {
    const slope = (b[key]-a[key])/(b.t-a.t);
    return [a[key]-slope*a.t,slope];
}
function checkShape(points) {
    const tol=1e-9;
    for (let i=1;i<points.length;i++) {
        const a=points[i-1], b=points[i];
        check(b.t>a.t && b.I>=a.I-tol && b.O>=a.O-tol && a.D>=b.D-tol &&
            b.D>0 && b.O/b.t<=a.O/a.t+tol, 'shape order');
        if (i>=2) for (const key of ['O','D']) {
            const factor = key==='O'?1:-1;
            check(factor*(line(points[i-2],a,key)[1]-line(a,b,key)[1])>=-tol, 'curvature');
        }
    }
}
function bounds({id,points}) {
    checkShape(points);
    const knots = points.map(a=>a.t);
    const pieces = points.slice(1).map((b,i)=>{
        const a=points[i], left=points[i-1], right=points[i+2];
        const O=[[b.O,0],[0,a.O/a.t]], D=[[b.D,0]];
        for (const [p,q] of [[left,a],[b,right]]) if (p && q) {
            O.push(line(p,q,'O'));
            D.push(line(p,q,'D'));
        }
        const cap = [...O,...D.map(([u,v])=>[b.I-u,-v])];
        const floor = [...D,...O.map(([u,v])=>[a.I-u,-v])];
        // Include every possible switch of the upper and lower envelopes.
        for (const lines of [cap,floor]) for (let j=0;j<lines.length;j++) {
            const [u,v]=lines[j];
            for (const [x,y] of lines.slice(0,j)) {
                if (v===y) continue;
                const t=(x-u)/(v-y);
                if (a.t<t && t<b.t) knots.push(t);
            }
        }
        return {a,b,cap,floor,out:line(a,b,'O'),loss:line(a,b,'D')};
    });
    function at(t,low) {
        const {cap,floor,out,loss}=pieces.find(x=>t<=x.b.t);
        const O = low? Math.min(...cap.map(r=>value(r,t))) : value(out,t);
        const D = low? Math.max(...floor.map(r=>value(r,t))) : value(loss,t);
        return {t,I:O+D,O,D};
    }
    return {id,knots,at,points};
}
function combined(cells,t,low) {
    const rows = cells.map(x=>x.at(t,low));
    return {O:mean(rows.map(x=>x.O)),D:mean(rows.map(x=>x.D))};
}
function shapeScan(S,L) {
    const knots = [...new Set([2,8,...[...S,...L].flatMap(x=>x.knots)
        .filter(t=>2<t && t<8)])].sort((a,b)=>a-b);
    const data = knots.map(t=>{
        const {O:s,D:d}=combined(S,t,true), {O:l,D:e}=combined(L,t,false);
        check(l>s,'shape output order');
        return {t,d,s,e,l,p:(e*s-d*l)/(.024*(l-s))};
    });
    const best = data.reduce((a,b)=>b.p>a.p?b:a);
    const p = Math.max(0,best.p);
    const F = (a,b)=>(a.d+.024*p)*b.l-(a.e+.024*p)*b.s;
    for (let j=1;j<data.length;j++) {
        const a=data[j-1], b=data[j];
        check(Math.min(F(a,a),F(b,b),(F(a,b)+F(b,a))/2)>=-1e-10, 'shape interior '+p);
    }
    if (p>0) for (const cell of [...S,...L]) {
        const row = cell.at(best.t,S.includes(cell));
        const near = cell.points.find(x=>Math.abs(x.t-best.t)<1e-9);
        if (near) check(Math.abs(near.O-row.O)+Math.abs(near.D-row.D)<1e-8, 'knot mismatch');
        else checkShape([...cell.points,row].sort((a,b)=>a.t-b.t));
    }
    return {max_nonnegative_mW:p, at_h:p?best.t:'', intervals:data.length-1};
}
function compareShapes() {
    // Verify the observed reason for excluding HAKADI from this shape model.
    let decreases=0;
    for (const repeat of [1,2]) for (const {points} of sample('cold_cycles.csv')('Na_HE','CP',repeat))
        for (let i=1;i<points.length;i++) if (points[i].I<points[i-1].I) decreases++;
    check(decreases===15, 'HAKADI input order');
    const shapes=[], points=[];
    for (const temp_C of [25,10]) for (const repeat of [1,2]) {
        const group = sample(temp_C===25?'cycles.csv':'cold_cycles.csv');
        const S=group('Na_HP','CP',repeat).map(bounds), L=group('LFP','CP',repeat).map(bounds);
        for (const [omit_Na,omit_LFP] of omissions(S,L)) {
            const sn = S.filter(x=>x.id!==omit_Na), lf = L.filter(x=>x.id!==omit_LFP);
            shapes.push({temp_C,repeat,omit_Na,omit_LFP,...shapeScan(sn,lf)});
        }
        if (temp_C===10 && repeat===2) for (const low of [true,false]) {
            for (const cell of [...S,...L]) {
                const row = cell.at(6,S.includes(cell)?low:!low);
                checkShape([...cell.points,row].sort((a,b)=>a.t-b.t));
                points.push({temp_C,repeat,case:low?'lower_delta':'upper_delta',
                    model:S.includes(cell)?'Na_HP':'LFP',cell:cell.id,hours:6,
                    input_Wh:row.I,output_Wh:row.O,loss_Wh:row.D});
            }
            const a=combined(S,6,low), b=combined(L,6,!low);
            const delta=1000*((a.D+.024*1.71)/a.O-(b.D+.024*1.71)/b.O);
            check(low?delta<0:delta>0,'six-hour sign');
        }
    }
    result('auxiliary_shapes.csv',shapes);
    result('auxiliary_witnesses.csv',points);
    console.log('Checked '+shapes.length+' shape envelopes and '+points.length+' inserted points.');

    const curve = [];
    {
        const group = sample('cold_cycles.csv');
        const S=group('Na_HP','CP',2), L=group('LFP','CP',2);
        const sn=S.map(bounds), lf=L.map(bounds);
        const cost = ({D,O})=>1000*(D+.024*1.71)/O;
        for (let i=0;i<=120;i++) {
            const t=2+i/20;
            const low=cost(combined(sn,t,true))-cost(combined(lf,t,false));
            const high=cost(combined(sn,t,false))-cost(combined(lf,t,true));
            const a=pool(S,t,'hours'), b=pool(L,t,'hours');
            const chord=1000*((a.I+.024*1.71)/a.O-(b.I+.024*1.71)/b.O);
            check(low<chord+1e-8 && chord<high+1e-8 && chord>0,'linear comparison');
            curve.push({hours:t,low,chord,high});
        }
    }
    result('auxiliary_curve.csv',curve);
    artifact('auxiliary.svg',chart(curve));
}

// The shaded region is a pointwise range. Its edges connect samples for display.
function chart(data) {
    const x = t=>86+132*(t-2), y = d=>324-14*d;
    const line = key=>data.map(r=>x(r.hours).toFixed(2)+','+y(r[key]).toFixed(2));
    const svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1020 526" width="1020" height="526" role="img" aria-labelledby="title desc">',
        '<title id="title">Input energy difference between CY and LFP</title>',
        '<desc id="desc">At six hours the range spans minus 7.97 to plus 9.56 Wh per delivered kWh. Linear interpolation gives plus 4.28.</desc>',
        '<rect width="1020" height="526" fill="white"/>',
        '<g font-family="Arial, sans-serif" font-size="15" fill="#173349">',
        '<text x="34" y="36" font-weight="bold" font-size="23">At six hours, either cell model could use less energy</text>',
        '<text x="34" y="63">CY minus LFP input (Wh per delivered kWh)  ·  10 °C  ·  constant power  ·  second pair  ·  1.71 mW per cell</text>',
        '<rect x="86" y="83" width="23" height="13" fill="#c1e2ee"/>',
        '<text x="120" y="96">Range allowed by curve shape</text>',
        '<path d="M390 90h30" stroke="#9f4015" stroke-width="3"/>',
        '<text x="431" y="96">Linear in hours</text>'
    ];
    for (const d of [-8,-4,0,4,8,12]) {
        svg.push('<path d="M86 '+y(d)+'H878" stroke="#ced9de"/>',
            '<text text-anchor="end" x="70" y="'+(y(d)+5)+'">'+d+'</text>');
    }
    svg.push('<polygon points="'+line('low').concat(line('high').reverse()).join(' ')+'" fill="#c1e2ee" fill-opacity=".83" stroke="#267193"/>',
        '<path d="M86 324H878" stroke="#153e53" stroke-width="1.5"/>',
        '<polyline points="'+line('chord').join(' ')+'" fill="none" stroke="#9f4015" stroke-width="3"/>',
        '<text x="893" y="287">LFP lower</text>',
        '<text x="893" y="360">CY lower</text>',
        '<path d="M614 116V444" stroke="#425b6a" stroke-dasharray="4 4"/>');
    for (const key of ['high','chord','low']) {
        const v=data[80][key], pos=y(v).toFixed(2);
        svg.push('<circle cx="614" cy="'+pos+'" r="4.5" fill="#173349"/>',
            '<text x="625" y="'+(y(v)-9).toFixed(2)+'" font-weight="bold" stroke="white" stroke-width="3" paint-order="stroke">'+(v>0?'+':'')+v.toFixed(2)+'</text>');
    }
    for (let t=2;t<=8;t++) svg.push('<text x="'+x(t)+'" y="470" text-anchor="middle">'+t+'</text>');
    svg.push('<text x="482" y="500" text-anchor="middle">Discharge duration (hours)</text>','</g>','</svg>');
    return svg.join('\n')+'\n';
}
module.exports={sample,bounds,combined,checkShape};
if (require.main===module) {
    compareDuties();
    compareShapes();
}
