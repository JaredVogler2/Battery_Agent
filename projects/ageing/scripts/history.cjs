// A07 calibration audit and A11 exploratory bias comparison. No external packages.
'use strict';

function check(ok, message) {
    if (!ok) throw new Error(message);
}

function parse(text) {
    // Only unquoted fields occur in the four versioned input tables.
    check(!text.includes('"'), 'inspect changed CSV quoting');
    const [header, ...lines] = text.trimEnd().split(/\r?\n/);
    const keys = header.split(',');
    return lines.map(line => {
        const fields = line.split(',');
        check(fields.length === keys.length, 'wrong field count');
        return Object.fromEntries(keys.map((key,i) => [key,fields[i]]));
    });
}

function csv(rows) {
    const keys = Object.keys(rows[0]);
    function field(v) {
        const s = typeof v === 'number' ? String(Number(v.toFixed(10))) : String(v);
        check(!/[\r\n,"]/.test(s) && !['undefined','NaN','Infinity','-Infinity'].includes(s), s);
        return s;
    }
    return [keys.join(','), ...rows.map(r => keys.map(k => field(r[k])).join(','))].join('\n') + '\n';
}

const mean = a => a.reduce((x,y) => x+y,0) / a.length;
const distinct = a => [...new Set(a)].sort();
const key = r => r.storage + '_' + r.suffix;
const focus = new Set(['MJBRe038','MJBRe039','MJBRe044','MJBRe047']);
const id = r => r.cell + '_' + r.visit;

function makeTable(rows) {
    const x = [...new Set(rows.map(r => r.v))].sort((a,b) => a-b);
    check(x.length > 1, 'too few voltages');
    const y = x.map(v => mean(rows.filter(r => r.v === v).map(r => r.y)));
    return v => {
        if (v <= x[0]) return y[0];
        const i = x.findIndex(t => t >= v);
        if (i < 0) return y.at(-1);
        return y[i-1] + (v-x[i-1])*(y[i]-y[i-1])/(x[i]-x[i-1]);
    };
}

function loadInputs(get) {
    const read = name => parse(get(name + '.csv'));
    const inputs = read('voltage_inputs');
    const pairs = read('calendar_pairs').filter(r => r.baseline === '00_Init_CUs');
    const old = read('voltage_predictions');
    function measurement(r) {
        check(r.last_V && r.arrival_Wh && Number.isFinite(+r.last_V) && Number.isFinite(+r.arrival_Wh),r.cell);
        check(Math.abs(+r.pause_h - 4) < 1/3600 && !r.excluded && +r.visit > 0, id(r));
        return {...r,v:+r.last_V,y:+r.arrival_Wh};
    }
    const first = inputs.filter(r => r.visit === '1').map(measurement);
    const ninth = inputs.filter(r => r.visit === '9').map(measurement);
    const final = read('arrival_cells').filter(r => +r.pause_h >= 1.9).map(r => {
        const pair = pairs.find(t => t.cell === r.cell);
        check(pair && pair.history === r.history && key(pair) === key(r) && r.flagged_steps === '0', r.cell);
        return measurement({...r,visit:'10',start:pair.end});
    });
    for (const [rows,n] of [[first,24],[ninth,22],[final,33]]) {
        check(rows.length === n && distinct(rows.map(r => r.cell)).length === n, 'cohort mismatch');
    }
    check(first.every(a => ninth.every(b => a.start < b.start)) &&
          ninth.every(a => final.every(b => a.start < b.start)), 'visit order');
    for (const t of [...ninth,...final]) {
        const r = old.find(o => o.cell === t.cell && o.cohort === (t.visit === '9' ? 'visit9' : 'final'));
        const fit = makeTable(first.filter(x => x.cell !== t.cell));
        check(r && Math.abs(+r.lookup - fit(t.v)) < 1e-8 && +r.actual === t.y, 'A07 mismatch ' + id(t));
    }
    return {first,ninth,final};
}

function deletionAudit({first,ninth}) {
    return ['none',...first.map(r => r.cell)].map(omit => {
        const errors = ninth.map(r => {
            const train = first.filter(t => t.cell !== r.cell && t.cell !== omit);
            const f = makeTable(train);
            return {cell:r.cell, error:f(r.v)-r.y};
        });
        const worst = errors.reduce((a,b) => a.error > b.error ? a : b);
        return {omit,tests:errors.length,mae_Wh:mean(errors.map(r => Math.abs(r.error))),
                max_over_Wh:Math.max(0,worst.error),worst_cell:worst.cell,
                above_025:errors.filter(r => r.error > .25).length};
    });
}

// Integer nanovolts avoid boundary ambiguity in closed intervals.
const nv = r => Math.round(r.v*1e9);
function limit(rows, radius_mV, monotone) {
    const width = 2*radius_mV*1e6;
    let gap = 0, high = rows[0], low = rows[0];
    for (const a of rows) for (const b of rows) {
        const d = nv(a)-nv(b);
        if ((monotone ? d : Math.abs(d)) <= width && a.y-b.y > gap) {
            high = a;
            low = b;
            gap = a.y-b.y;
        }
    }
    // Independently construct the minimizing curve at every interval endpoint.
    const radius = width/2;
    const endpoints = rows.flatMap(r => [nv(r)-radius,nv(r)+radius]);
    for (const x of endpoints) {
        const covers = r => Math.abs(nv(r)-x) <= radius;
        const active = rows.filter(r => monotone ? nv(r)-radius <= x : covers(r));
        const value = Math.max(...active.map(r => r.y)) - gap/2;
        for (const r of rows.filter(covers)) {
            check(Math.abs(value-r.y) <= gap/2+1e-10,'infeasible witness');
        }
    }
    return {curve:monotone?'nondecreasing':'unrestricted',radius_mV,
            min_max_abs_Wh:gap/2,min_under_if_over_025_Wh:Math.max(0,gap-.25),
            gap_Wh:gap,high_id:gap?id(high):'',low_id:gap?id(low):'',
            high_V:gap?high.v:'',low_V:gap?low.v:'',high_Wh:gap?high.y:'',low_Wh:gap?low.y:''};
}

function bounds({first,ninth,final}) {
    const out = [];
    for (const [name,rows] of Object.entries({first,ninth,final,later:[...ninth,...final],all:[...first,...ninth,...final]})) {
        for (const mV of [0,1,5,10,20]) for (const mono of [false,true]) {
            out.push({subset:name,records:rows.length,...limit(rows,mV,mono)});
        }
    }
    return out;
}

function history({first,ninth,final}) {
    return ninth.map(a => {
        const b = final.find(r => r.cell === a.cell);
        check(b && b.history === 'CU10' && key(a) === key(b),'changed condition');
        const train = first.filter(r => r.cell !== a.cell);
        const f = makeTable(train);
        const donors = ninth.filter(r => r.cell !== a.cell);
        const peer = mean(donors.map(r => r.y-makeTable(train.filter(t => t.cell !== r.cell))(r.v)));
        check(train.length === 23 && donors.length === 21,'unexpected donor count');
        return {cell:a.cell,storage:a.storage,suffix:a.suffix,focus:focus.has(a.cell),
                prior_start:a.start,final_start:b.start,prior_V:a.v,final_V:b.v,
                prior_Wh:a.y,prior_lookup:f(a.v),prior_residual:a.y-f(a.v),donor_residual:peer,
                actual:b.y,lookup:f(b.v),carry:a.y,personal:a.y+(f(b.v)-f(a.v)),population:f(b.v)+peer};
    }).sort((a,b) => a.cell < b.cell ? -1 : 1);
}

const models = ['lookup','carry','personal','population'];
function metrics(rows) {
    const out = [];
    function group(name, data) {
        check(data.length > 0,name);
        const err = (r,model) => Math.abs(r[model]-r.actual);
        for (const model of models) {
            const e = data.map(r => r[model]-r.actual);
            out.push({group:name,model,cells:data.length,mae_Wh:mean(e.map(Math.abs)),
                bias_Wh:mean(e),max_over_Wh:Math.max(0,...e),max_abs_Wh:Math.max(...e.map(Math.abs)),
                above_025:e.filter(v => v > .25).length,
                personal_better:model==='personal'?'':data.filter(r => err(r,'personal')+1e-10<err(r,model)).length,
                equal:model==='personal'?'':data.filter(r => Math.abs(err(r,'personal')-err(r,model))<=1e-10).length});
        }
    }
    group('all',rows);
    group('focus',rows.filter(r => r.focus));
    group('others',rows.filter(r => !r.focus));
    for (const temp of distinct(rows.map(r => r.storage))) group('storage_'+temp,rows.filter(r => r.storage === temp));
    for (const level of distinct(rows.map(r => r.suffix))) group('target_'+level,rows.filter(r => r.suffix === level));
    for (const stratum of distinct(rows.map(key))) {
        group(stratum,rows.filter(r => key(r) === stratum));
        group('omit_'+stratum,rows.filter(r => key(r) !== stratum));
    }
    for (const a of rows) group('omit_'+a.cell,rows.filter(r => r.cell !== a.cell));
    return out;
}

function decision(stats) {
    const all = Object.fromEntries(stats.filter(r => r.group === 'all').map(r => [r.model,r]));
    const p = all.personal;
    return [{below_010:p.mae_Wh < .1,vs_lookup:p.mae_Wh <= .8*all.lookup.mae_Wh,
             vs_carry:p.mae_Wh <= .8*all.carry.mae_Wh,over_limit_met:p.max_over_Wh <= .25}];
}

function compute(get) {
    const data = loadInputs(get);
    const rows = history(data);
    const stats = metrics(rows);
    const deletions = deletionAudit(data);
    const ranges = bounds(data);
    // Tests use a tied calibration, clamped endpoints and exactly touching intervals.
    const f = makeTable([{v:2,y:1},{v:2,y:3},{v:3,y:4}]);
    check(f(1)===2 && f(2.5)===3 && f(4)===4,'interpolation');
    const points = [{cell:'a',v:2,y:1},{cell:'b',v:2.002,y:.6}];
    check(limit(points,0,false).gap_Wh===0 && limit(points,1,false).gap_Wh===.4 &&
          limit(points,0,true).gap_Wh===.4,'interval test');
    // A final label is used only in scoring. Perturbing all of them must leave fits intact.
    const changed = history({...data,final:data.final.map(r => ({...r,y:r.y+1}))});
    check(rows.every((r,i) => models.every(k => changed[i][k]===r[k])),'outcome leakage');
    check(rows.length===22 && rows.filter(r => r.focus).length===4 && stats.length===192,'coverage');
    const rank = rows.filter(r => r.focus);
    for (const field of ['prior','final']) {
        const error = r => field==='prior' ? -r.prior_residual : r.lookup-r.actual;
        check(Math.min(...rank.map(error)) > Math.max(...rows.filter(r=>!r.focus).map(error)),
              'motivating subgroup not reproduced');
    }
    return {'history_predictions.csv':csv(rows),'history_summary.csv':csv(stats),
            'history_gate.csv':csv(decision(stats)),'history.svg':figure(stats),'voltage_deletions.csv':csv(deletions),
            'voltage_bounds.csv':csv(ranges)};
}

function figure(stats) {
    const ink = '#162f46';
    const svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 534" role="img" aria-labelledby="title desc">',
        '<title id="title">Error in estimated energy before recharge</title>',
        '<desc id="desc">The cell-specific correction beats carrying forward the last energy on average. Omitting cell 009 reverses this result. Voltage alone has higher error in both comparisons.</desc>',
        '<rect width="1080" height="534" fill="white"/>',
        '<g font-family="DejaVu Sans, sans-serif" fill="'+ink+'">'
    ];
    function label(x,y,s,size=17,weight=400,color=ink,anchor='start') {
        svg.push('<text x="'+x+'" y="'+y+'" font-size="'+size+'" font-weight="'+weight+
                 '" fill="'+color+'" text-anchor="'+anchor+'">'+s+'</text>');
    }
    label(32,44,'How much does the previous measurement help?',29,700);
    label(32,80,'Mean absolute error in watt-hours at the final visit. Shorter bars indicate smaller errors.',19);
    const labels = ['Voltage alone','Previous energy','Cell-specific correction','Other-cell correction'];
    const colors = ['#557288','#a34b1d','#00685d','#557288'];
    for (let i=0;i<labels.length;i++) label(32,201+i*63,labels[i],17,600);
    for (const [x,group,title] of [[278,'all','All 22 cells'],[686,'omit_MJBRe009','Without cell 009  ·  21 cells']]) {
        label(x,137,title,20,700);
        for (let tick=0;tick<=4;tick++) {
            const p=x+70*tick;
            svg.push('<path d="M'+p+' 162V415" stroke="#cddae2"/>');
            label(p,440,(tick*.02).toFixed(2),15,400,ink,'middle');
        }
        models.forEach((model,i) => {
            const value = stats.find(r => r.group===group && r.model===model).mae_Wh;
            const w = Number((value*3500).toFixed(3)), top = 182+i*63;
            check(value>=0 && value<.08,'plot requires a larger scale');
            svg.push('<rect x="'+x+'" y="'+top+'" width="'+w+'" height="26" fill="'+colors[i]+'"/>');
            label(x+w+8,top+19,value.toFixed(4),16,600,colors[i]);
        });
    }
    svg.push('<path d="M32 464H1048" stroke="#cddae2"/>');
    label(32,491,'The right panel removes one cell from scoring. Predictions are unchanged.',17,600);
    label(32,517,'Bahrke et al.  ·  TUM data 10.14459/2026mp1840745  ·  Battery Agent A11',15);
    svg.push('</g></svg>');
    return svg.join('\n')+'\n';
}

const fs = require('node:fs');
const path = require('node:path');
const folder = path.join(__dirname,'..','results');
const read = name => fs.readFileSync(path.join(folder,name),'utf8');
const outputs = compute(read);
for (const [name,content] of Object.entries(outputs)) {
    if (process.argv.includes('--write')) fs.writeFileSync(path.join(folder,name),content);
    else check(read(name)===content,'stale output ' + name);
}
console.log('Verified A07 calibration sensitivity and A11, including ' + Object.keys(outputs).length + ' outputs.');
