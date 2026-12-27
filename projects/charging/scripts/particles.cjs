// C07 and C08. Node.js standard library. All forecasts target 3600 seconds.
'use strict';
const fast=[3.6,4,4.4,4.8,5.2,5.6,6,7,8], slow=[.1,.2,.5,.75,1,1.5,2,2.5,3];
const targets=[120,240,360,480,600,3600];
const check=(ok,why)=>{if(!ok)throw Error(why);};
const sum=a=>a.reduce((s,x)=>s+x,0);
const mean=a=>sum(a)/a.length;
const peak=a=>Math.max(...a.map(Math.abs));
const median=a=>{
    check(a.length>0,'empty group');
    const s=a.slice().sort((x,y)=>x-y);
    return (s[(s.length-1)>>1]+s[s.length>>1])/2;
};
const unique=a=>[...new Set(a)];
function csv(rows) {
    const keys=Object.keys(rows[0]);
    const field=x=>{
        const s=typeof x==='number' ? String(Number(x.toFixed(7))) : String(x);
        check(!/[",\r\n]/.test(s) && !['undefined','NaN','Infinity','-Infinity'].includes(s),'invalid field');
        return s;
    };
    return [keys.join(','),...rows.map(r=>keys.map(k=>field(r[k])).join(','))].join('\n')+'\n';
}

function readTable(s) {
    const lines=s.trim().split(/\r?\n/), keys=lines.shift().split(',');
    return lines.map(l=>{
        const fields=l.split(',');
        check(fields.length===keys.length,'field count');
        return Object.fromEntries(fields.map((a,i)=>[keys[i],a!=='' && Number.isFinite(+a) ? +a : a]));
    });
}

function parse(text,file) {
    const series=file.includes('aged')?'aged':file.includes('slow')?'slow':'fast';
    const rates=series==='slow'?slow:fast, channel=+file.match(/CH(\d+)\.csv/)[1];
    const lines=text.trim().split(/\r?\n/);
    check(lines.shift().startsWith('Data_Point,Test_Time,DateTime,Step_Time,Step_Index,Cycle_Index,Current,Voltage,Charge_Capacity,Discharge_Capacity,'),'header');
    const parts=[];
    for(const [index,line] of lines.entries()) {
        const f=line.split(',').slice(0,10);
        check(f.length===10 && f.every(v=>v.trim()!=='' && Number.isFinite(+v)),'non-numeric data');
        const [id,clock,,t,k,block,I,v,qc,qd]=f.map(Number);
        check(id===index,'record index');
        const prev=parts.at(-1);
        if(!prev || prev.k!==k || prev.block!==block)parts.push({k,block,rows:[]});
        parts.at(-1).rows.push({id,clock,t,I,v,qc,qd});
    }
    const start=parts.findIndex(s=>s.block===0 && s.k===3);
    check(start===(series==='aged'?1:3) && parts[start-1].k===2,'first pulse');
    const history=[], rests=[], exposure=[];
    let right=0,left=0,counter=0,invalid=0,gap=0;
    const stepEnd=i=>parts[i].rows.at(-1);
    let firstReturn;
    for(let i=start;i<parts.length;i++) {
        const {k,block,rows}=parts[i], prev=stepEnd(i-1), last=stepEnd(i);
        const rest=k>=4 && k<=36 && k%4===0;
        const duration=last.t, delay=rows[0].clock-rows[0].t-prev.clock;
        gap=Math.max(gap,Math.abs(delay));
        check(duration>0,'segment order');
        let qr=0,ql=0;
        for (let j=0;j<rows.length;j++) {
            const p=rows[j], before=rows[j-1], dt=p.t-(before?.t??0);
            if (rest) {
                check(p.I===0,'nonzero rest');
                if(dt<0 || p.t<=0)invalid++;
            } else {
                check(dt>=0 && p.I*last.I>0,'sign or clock change under current');
                qr+=dt*p.I/3600;
                ql+=dt*(before?.I??p.I)/3600;
            }
        }
        if (!rest) {
            // Positive steps start a charge count, with possible carry on pulse one.
            // The discharge register increments relative to the preceding rest.
            const dq=last.I>0 ? last.qc-(i===start?prev.qc:0) : prev.qd-last.qd;
            check(Math.abs(qr-dq)<.001,'segment charge disagreement');
            right+=qr; left+=ql; counter+=dq;
            if (block===0 && k===5)firstReturn={
                pre_discharge_mAh:1000*prev.qd,return_s:duration,return_mAh:-1000*qr,
                counter_return_mAh:-1000*dq,between_s:parts[i+1].rows[0].clock-parts[i+1].rows[0].t-prev.clock
            };
        } else {
            const nominal=20*(block+1), pos=k/4, rate=rates[pos-1];
            const near=t=>rows.reduce((a,b)=>Math.abs(b.t-t)<Math.abs(a.t-t)?b:a);
            const missing=targets.filter(t=>Math.abs(near(t).t-t)>.1);
            const r=100*right/1.1, bin=20*Math.round(r/20);
            check(Math.abs(history.at(-1).q-.22)<.001,'charge pulse');
            exposure.push({nominal,pulseMax:Math.max(...parts[i-1].rows.map(p=>p.v)),
                           pulseEnd:prev.v,hour:missing.includes(3600)?null:near(3600).v,net:r});
            const row={series,channel,nominal,pos,rate,net_mAh:1000*right,left_mAh:1000*left,
                       counter_mAh:1000*counter,net_pct:r,bin,offset_pp:r-nominal,
                       counter_offset_pp:100*counter/1.1-nominal,flag:+(Math.abs(r-nominal)>5),
                       missing_s:missing.join('/'),eligible:+!missing.length};
            rests.push({row,restRows:rows,history:history.slice(),early:targets.slice(0,5).map(near),
                        target:missing.includes(3600)?null:near(3600).v});
            if(rests.length===36)break;
        }
        history.push({time:duration,q:qr,current:qr*3600/duration});
    }
    check(rests.length===36 && unique(rests.map(r=>r.row.nominal+'/'+r.row.pos)).length===36,'rest coverage');
    const ranges=levels.map(nominal=>{
        const a=exposure.filter(e=>e.nominal===nominal), hours=a.filter(e=>e.hour!==null);
        const bounds=(rows,k)=>[Math.min(...rows.map(e=>e[k])),Math.max(...rows.map(e=>e[k]))];
        const [lo,hi]=bounds(hours,'hour'), [p,q]=bounds(a,'pulseEnd'), [m,M]=bounds(a,'net');
        return {series,channel,nominal,net_min_pct:m,net_max_pct:M,peak_V:peak(a.map(e=>e.pulseMax)),
                end_min_V:p,end_max_V:q,hours:hours.length,hour_min_V:lo,hour_max_V:hi};
    });
    return {rests,ranges,audit:{series,channel,...firstReturn,bad_rest_rows:invalid,max_transition_error_s:gap}};
}
function chargeCheck(audits,positions) {
    return audits.map(a=>{
        const all=positions.filter(r=>r.channel===a.channel && r.series===a.series);
        const later=all.slice(1), delta=later.map(r=>r.offset_pp);
        const ok=later.filter(r=>[r.offset_pp,r.counter_offset_pp].every(x=>x>=19 && x<=21)
                       && Math.abs(r.offset_pp-r.counter_offset_pp)<=.5);
        return {...a,eligible:sum(all.map(r=>r.eligible)),first_pp:all[0].offset_pp,
            later_min_pp:Math.min(...delta),later_max_pp:Math.max(...delta),
            left_max_mAh:peak(all.map(r=>r.net_mAh-r.left_mAh)),
            counter_max_mAh:peak(all.map(r=>r.net_mAh-r.counter_mAh)),
            flagged:sum(all.map(r=>r.flag)),later_one_step:ok.length};
    });
}

const levels=[20,40,60,80];
function compareVoltages(rests) {
    const refs=[], comparisons=[];
    for(const method of ['median','ninth']) {
        const use=r=>method==='median'?r.row.pos>1:r.row.pos===9;
        for(const level of levels) {
            const source=rests.filter(r=>r.row.series==='fast' && r.row.nominal===level &&
                                  use(r) && r.target!==null);
            const ids=unique(source.map(r=>r.row.channel));
            const reference=mean(ids.map(c=>median(source.filter(r=>r.row.channel===c).map(r=>r.target))));
            refs.push({method,level,channels:ids.length,n:source.length,ref_mV:1000*reference});
        }
        const value=k=>refs.find(x=>x.level===k && x.method===method)?.ref_mV;
        for(const {row:r,target} of rests) {
            if (r.series!=='slow' || (method==='ninth' && r.pos!==9))continue;
            let status='paired';
            if (target===null)status='missing';
            else if(r.bin===r.nominal)status='unchanged';
            else if(value(r.bin)===undefined)status='uncovered';
            comparisons.push({method,channel:r.channel,nominal:r.nominal,pos:r.pos,bin:r.bin,status,
                original_mV:status==='paired'?1000*target-value(r.nominal):'',
                adjusted_mV:status==='paired'?1000*target-value(r.bin):''});
        }
    }
    return {refs,comparisons};
}

function agreement(rows) {
    const out=[];
    for(const method of ['median','ninth']) for (const channel of [14,15,16,'all']) {
        const sub=rows.filter(r=>r.method===method && r.status==='paired' &&
                                   (channel==='all'||r.channel===channel));
        for (const nominal of [20,40,60,'all']) {
            const a=sub.filter(r=>nominal==='all' || nominal===r.nominal);
            const original=mean(a.map(r=>Math.abs(r.original_mV)));
            const adjusted=mean(a.map(r=>Math.abs(r.adjusted_mV)));
            out.push({method,channel,nominal,n:a.length,original,adjusted,drop_pct:100*(1-adjusted/original),
                      improved:a.filter(r=>Math.abs(r.adjusted_mV)<Math.abs(r.original_mV)).length});
        }
    }
    return out;
}

// Sphere eigenvalues solve tan(x)=x. A common scale and the mean lie in the fitted
// slope and intercept. "decay" is the time of the slowest nonconstant mode.
function eigenvalue(n) {
    let a=n*Math.PI, b=a+Math.PI/2;
    for(let i=0;i<55;i++) {
        const x=(a+b)/2;
        if((Math.sin(x)-x*Math.cos(x))*(n%2?-1:1)>0)b=x;
        else a=x;
    }
    return (a+b)/2;
}
const roots=Array.from({length:112},(_,i)=>eigenvalue(i+1));
const alpha=roots.map(x=>(x/roots[0])**2);
const grid=Array.from({length:119},(_,i)=>60+30*i);

function predict(r,xs) {
    const x=mean(xs.slice(0,5)), v=mean(r.early.map(p=>p.v));
    let cov=0, ss=0;
    for(let i=0;i<5;i++) {
        const d=xs[i]-x;
        cov+=d*(r.early[i].v-v);
        ss+=d*d;
    }
    check(ss>1e-30,'unresolved regression');
    return v+(xs[5]-x)*cov/ss;
}
function pulseFits(r,decay,nModes=56) {
    const times=r.early.map(p=>p.t).concat(3600);
    const single=times.map(()=>0), memory=times.map(()=>0);
    for(let i=0;i<nModes;i++) {
        const k=alpha[i]/decay;
        let age=0, accumulated=0, recent=0;
        // A prior rectangular pulse contributes in proportion to its signed current.
        for(let j=r.history.length-1;j>=0;j--) {
            const p=r.history[j];
            if(p.current!==0) {
                const term=p.current*(-Math.expm1(-p.time*k))*Math.exp(-age*k)/alpha[i];
                if(j===r.history.length-1) recent=term;
                accumulated+=term;
            }
            age+=p.time;
            if(age*k>45)break;
        }
        for(let l=0;l<times.length;l++) {
            const f=Math.exp(-times[l]*k);
            single[l]+=recent*f;
            memory[l]+=accumulated*f;
        }
    }
    return {
        sphere:predict(r,single),
        history:predict(r,memory),
        exponential:predict(r,times.map(t=>Math.exp(-t/decay)))
    };
}
function simpleFits(r) {
    const times=r.early.map(p=>p.t).concat(3600);
    const p=r.history.at(-1).time;
    return {last:r.early.at(-1).v,planar:predict(r,times.map(t=>Math.sqrt(t+p)-Math.sqrt(t))),
            inverse:predict(r,times.map(t=>1/Math.sqrt(t))),log:predict(r,times.map(t=>Math.log(t)))};
}
const fitted=['sphere','history','exponential'];
const methods=[...fitted,'last','planar','inverse','log','state'];
function train(rows) {
    check(rows.length===69 && rows.every(r=>r.row.series==='fast' && r.row.eligible),'calibration data');
    const profile=[];
    for(const decay of grid) {
        const errors=rows.map(r=>{
            const estimates=pulseFits(r,decay);
            return {channel:r.row.channel,...Object.fromEntries(fitted.map(k=>
                [k,1000*Math.abs(estimates[k]-r.target)]))};
        });
        for (const donor of ['both',15,16]) {
            const sub=errors.filter(e=>donor==='both'||donor===e.channel);
            const out={donor,decay,n:sub.length};
            for(const model of fitted)out[model]=mean(sub.map(e=>e[model]));
            profile.push(out);
        }
    }
    return profile;
}
function select(profile) {
    const choices=[];
    for(const donor of ['both',15,16])for(const model of fitted) {
        const rows=profile.filter(r=>r.donor===donor);
        const winner=rows.reduce((a,b)=>b[model]<a[model]?b:a);
        choices.push({donor,model,decay:winner.decay,train_mae:winner[model]});
    }
    return choices;
}

function transfer(rests) {
    const source=rests.filter(r=>r.row.eligible && r.row.series==='fast');
    const test=rests.filter(r=>r.row.eligible && r.row.series==='slow');
    const profile=train(source), choices=select(profile);
    check(test.length===107,'test count');
    const shift=level=>median(source.filter(r=>r.row.nominal===level)
        .map(r=>r.target-r.early.at(-1).v));
    const calibration=levels.map(level=>({level,shift_mV:1000*shift(level)}));
    const errors=[];
    let discrepancy=0;
    for(const r of test) {
        const {channel,nominal,pos,rate,bin}=r.row;
        const values=simpleFits(r);
        const predictions={...values,state:values.last+shift(nominal)};
        for (const {donor,model,decay} of choices) {
            const v=pulseFits(r,decay)[model];
            const v2=pulseFits(r,decay,112)[model];
            discrepancy=Math.max(discrepancy,Math.abs(v-v2)*1000);
            predictions[donor==='both'?model:model+donor]=v;
        }
        const row={channel,nominal,pos,rate,bin};
        for(const [name,v] of Object.entries(predictions))row[name]=1000*(v-r.target);
        row.adjusted=levels.includes(bin)?1000*(values.last+shift(bin)-r.target):'';
        errors.push(row);
    }
    check(discrepancy<1e-7,'series convergence');
    return {profile,choices,calibration,errors};
}

function metrics(sub,key) {
    const v=sub.map(r=>r[key]);
    check(v.length>0 && v.every(Number.isFinite),'non-numeric error '+key);
    const a=v.map(Math.abs);
    return {method:key,n:v.length,bias:mean(v),mae:mean(a),worst:peak(a),within_1mV:a.filter(x=>x<=1).length};
}
function score(errors) {
    const results=[], sections=[], gates=[], dropped=[], sensitivity=[];
    for(const channel of [14,15,16,'all']) {
        const rows=errors.filter(r=>channel==='all'||r.channel===channel);
        for(const [sample,sub] of [['all',rows],['covered',rows.filter(r=>r.bin<=80)],['upper',rows.filter(r=>r.bin>80)]]) {
            const keys=sample==='covered'?[...methods,'adjusted']:methods;
            for(const key of keys)results.push({channel,sample,...metrics(sub,key)});
        }
        for(const [group,items] of [['nominal',levels],['bin',[...levels,100]],['first',[1,0]]])
            for(const value of items) {
                const sub=rows.filter(r=>group==='first'?+(r.pos===1)===value:r[group]===value);
                for(const key of methods)sections.push({channel,group,value,...metrics(sub,key)});
            }
        for(const key of fitted)for(const donor of ['both',15,16]) {
            const result=metrics(rows,donor==='both'?key:key+donor);
            sensitivity.push({channel,donor,...result,method:key});
        }
        const assess=sub=>{
            const [s,...other]=methods.map(k=>metrics(sub,k));
            const best=other.sort((x,y)=>x.mae-y.mae)[0];
            return {channel,n:s.n,sphere_mae:s.mae,sphere_max:s.worst,best:best.method,best_mae:best.mae,
                    gain:1-s.mae/best.mae,mean_pass:s.mae<=1,max_pass:s.worst<=3,gain_pass:s.mae<=.8*best.mae};
        };
        gates.push(assess(rows));
        for(const rate of slow)dropped.push({omitted:rate,...assess(rows.filter(r=>r.rate!==rate))});
    }
    return {results,sections,gates,dropped,sensitivity};
}

function testNumerics() {
    check(Math.abs(roots[0]-4.493409457909064)<1e-12 &&
          roots.every(x=>Math.abs(Math.sin(x)-x*Math.cos(x))<3e-11),'sphere roots');
    // A unit flux pulse and a constant step split in two must give the same fit.
    const early=targets.slice(0,5).map(t=>({t,v:3.2+.02*Math.exp(-t/300)}));
    const a=pulseFits({early,history:[{time:200,current:1}]},300);
    const b=pulseFits({early,history:[{time:100,current:1},{time:100,current:1}]},300);
    check(Math.abs(a.sphere-a.history)<1e-12 && Math.abs(a.sphere-b.history)<1e-12,'superposition');
    check(Math.abs(a.exponential-3.2-.02*Math.exp(-12))<1e-12,'exponential control');
    check(Math.abs(a.sphere-pulseFits({early,history:[{time:200,current:3}]},300).sphere)<1e-12,
          'linear scaling');
}

function chart(positions,summary) {
    const ink='#123247', teal='#006970', orange='#ac4414', purple='#62378a';
    const out=[
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 532" width="1100" height="532" role="img" aria-labelledby="title desc">',
        '<title id="title">Net input and one-hour voltage agreement</title>',
        '<desc id="desc">All three slow files track about one extra step after the first return. The voltage disagreement falls in every comparable block when matched by net charge.</desc>',
        '<rect width="1100" height="532" fill="white"/>',
        '<g fill="'+ink+'" font-family="sans-serif" font-size="15">'
    ];
    function label(x,y,s,size=15,anchor='start',bold=false) {
        out.push('<text x="'+x+'" y="'+y+'" text-anchor="'+anchor+'" font-size="'+size+'"'+
                 (bold?' font-weight="bold"':'')+'>'+s+'</text>');
    }
    function bar(x,y,w,color) {
        out.push('<rect x="'+x+'" y="'+y+'" width="'+w.toFixed(2)+'" height="13" fill="'+color+'"/>');
    }
    label(26,36,'The first return changes the charge comparison',25,'start',true);
    label(26,65,'January 2019 pulse tests   /   180 rests across five files   /   percentages use nominal capacity of 1.1 Ah',16);
    label(26,110,'A    Net input from the start of the first pulse',18,'start',true);
    label(577,110,'B    Mean absolute voltage difference (mV)',18,'start',true);
    bar(35,132,19,orange);label(61,144,'Slow');
    bar(141,132,19,teal);label(167,144,'Fast');
    out.push('<path d="M246 139h30" stroke="#364452" stroke-width="2" stroke-dasharray="5 3"/>');
    label(282,144,'Script label');
    bar(581,132,19,purple);label(607,144,'Script label');
    bar(763,132,19,teal);label(790,144,'Net charge bin');
    const x=j=>75+12*j,y=q=>+(424-2.3*q).toFixed(2);
    for(let i=0;i<=100;i+=20) {
        out.push('<path d="M69 '+y(i)+'H501" stroke="#d5dfe2"/>');
        label(58,y(i)+5,i+'%',14,'end');
    }
    for(let j=0;j<4;j++) {
        const a=69+j*108;
        out.push('<path d="M'+a+' 175V424" stroke="#cbd5d9"/>');
        label(a+54,449,'Block '+(j+1),14,'middle');
    }
    for(const [series,color] of [['fast',teal],['slow',orange]]) {
        const points=[];
        for(let j=0;j<36;j++) {
            const a=positions.filter(r=>r.series===series && r.nominal===20*(1+Math.floor(j/9)) && r.pos===1+j%9);
            const q=mean(a.map(r=>r.net_pct));
            points.push(x(j)+','+y(q));
        }
        out.push('<polyline points="'+points.join(' ')+'" stroke="'+color+'" stroke-width="2" fill="none"/>');
        for(const p of points) {
            const [cx,cy]=p.split(',');
            out.push('<circle cx="'+cx+'" cy="'+cy+'" r="3.8" fill="'+color+'"/>');
        }
    }
    for(let j=0;j<4;j++)out.push('<path d="M'+(69+j*108)+' '+y(20*(j+1))+'h108" stroke="#364452" stroke-width="1.8" stroke-dasharray="5 3"/>');
    label(277,478,'Nine successive pulses per block',15,'middle');
    const a=summary.filter(r=>r.method==='median' && r.channel==='all');
    a.forEach((r,i)=>{
        const top=177+68*i;
        label(581,top+12,i===3?'All':r.nominal+'% label',15,'start',true);
        label(581,top+33,'n = '+r.n,14);
        for (const [j,value] of [r.original,r.adjusted].entries()) {
            bar(682,top+21*j,7.4*value,j===0?purple:teal);
            label(690+7.4*value,top+21*j+12,value.toFixed(2),14);
        }
    });
    label(581,465,'The 80% label moves beyond the fast reference range.',15);
    label(26,513,'A shows channel means. B uses 78 slow rests with two distinct reference levels. Both comparisons use the same observed endpoints.',14);
    out.push('</g></svg>');
    return out.join('\n')+'\n';
}

// Exact Git object IDs in petermattia/battery-parameter-spaces at
// ec9508f9d2d6098f6e9a46dfaf79a222e65d7491.
const inputs={
    "Validation/Overpotential analysis/2019-01-14-GITT_CH15.csv": "d557d146dce0682c0ad0721c9d271ca49d522ef8",
    "Validation/Overpotential analysis/2019-01-14-GITT_CH16.csv": "a988016b7118c056b5659e0806103d108a8ca68e",
    "Validation/Overpotential analysis/slow gitt/2019-01-18_gitt_slow_CH14.csv": "7983a132f025096df020b2dbb99494e3d87b7114",
    "Validation/Overpotential analysis/slow gitt/2019-01-18_gitt_slow_CH15.csv": "c7c1c0046cab103d439309cd7112a62876ba5dd2",
    "Validation/Overpotential analysis/slow gitt/2019-01-18_gitt_slow_CH16.csv": "ca84cfb6f9e7d2c0972fcf3a3f10dca5f752cbd9"
};
function main(args) {
    const fs=require('node:fs'), path=require('node:path');
    const write=args.includes('--write');
    args=args.filter(s=>s!=='--write');
    check(!args.length || (args.length===2 && args[0]==='--source'),
          'usage: node particles.cjs [--source ARCHIVE] [--write]');
    testNumerics();
    const out=name=>path.join(__dirname,'..','results','particle_'+name+'.csv');
    const pending=new Map();
    if(args.length) {
        const {createHash}=require('node:crypto');
        const files=Object.entries(inputs).map(([name,id])=>{
            const data=fs.readFileSync(path.join(args[1],name));
            const digest=createHash('sha1').update('blob '+data.length+'\0').update(data).digest('hex');
            check(digest===id,'source mismatch '+name);
            return parse(data.toString('utf8'),name);
        });
        const rests=files.flatMap(f=>f.rests);
        const {errors,calibration,profile,choices}=transfer(rests);
        const data={positions:rests.map(r=>r.row),audit:files.map(f=>f.audit),ranges:files.flatMap(f=>f.ranges),
                    ...compareVoltages(rests),errors,calibration,profile};
        for(const [key,table] of Object.entries(data))pending.set(out(key),csv(table));
        check(csv(choices)===csv(select(readTable(csv(profile)))),'decay selection changed after rounding');
    }
    const table=k=>readTable(pending.get(out(k))??fs.readFileSync(out(k),'utf8'));
    const positions=table('positions'), counts=chargeCheck(table('audit'),positions);
    const comparisons=table('comparisons'), voltage=agreement(comparisons);
    const stats=score(table('errors')), choices=select(table('profile'));
    check(positions.length===180 && counts.length===5 && counts.every(a=>
        a.flagged===(a.series==='slow'?35:0) && a.flagged===a.later_one_step &&
        a.left_max_mAh<.6 && a.counter_max_mAh<.6),'charge audit');
    check(comparisons.length===120 && comparisons.filter(r=>r.method==='median' && r.status==='uncovered').length===27,
          'voltage coverage');
    check(voltage.filter(r=>r.channel==='all' && r.nominal==='all').every(r=>
        r.n===(r.method==='median'?78:9) && r.improved===r.n),'comparison counts');
    check(stats.gates.length===4 && stats.gates.every(r=>!r.mean_pass && !r.max_pass && !r.gain_pass),
          'decision changed');
    for(const [k,v] of Object.entries({counts,voltage,choices,...stats}))pending.set(out(k),csv(v));
    pending.set(path.join(__dirname,'..','results','particle_charge.svg'),chart(positions,voltage));
    for(const [name,content] of pending) {
        if(write)fs.writeFileSync(name,content);
        else check(fs.readFileSync(name,'utf8').replace(/\r\n/g,'\n')===content,'stale result '+name);
    }
    console.log((write?'Wrote ':'Verified ')+pending.size+' outputs. 180 rests, 78 changed labels with references, 107 forecasts.');
    if(!args.length)console.log('Use --source to repeat raw charge integration, voltage extraction and model fitting.');
}
module.exports={parse,chargeCheck,check,mean,median,peak,sum,csv,readTable,metrics,fast,levels,
                pulseFits,simpleFits,inputs};
if(require.main===module)main(process.argv.slice(2));
