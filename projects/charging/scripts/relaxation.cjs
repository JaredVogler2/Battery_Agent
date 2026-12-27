// C06. Fit the early portion of a rest and evaluate the prediction at one hour.
// Node.js standard library only. Times in seconds and voltage errors in mV.
'use strict';
const check=(ok,why)=>{if(!ok) throw Error(why);};
const sum=a=>a.reduce((x,y)=>x+y,0);
const mean=a=>sum(a)/a.length;
function median(a) {
    const s=a.slice().sort((x,y)=>x-y);
    check(s.length>0,'empty reference');
    return (s[(s.length-1)>>1]+s[s.length>>1])/2;
}
const rates=[3.6,4,4.4,4.8,5.2,5.6,6,7,8];
const channels=[15,16], windows=[6,10,20], states=[20,40,60,80];
const models=['diffusion','last','inverse','log','exponential','state','state_other_rates'];
function csv(rows) {
    const keys=Object.keys(rows[0]);
    const field=x=>{
        const s=typeof x==='number' ? String(Number(x.toFixed(7))) : String(x);
        check(!/[",\r\n]/.test(s) && !['undefined','NaN','Infinity','-Infinity'].includes(s),'invalid field');
        return s;
    };
    return [keys.join(','),...rows.map(r=>keys.map(k=>field(r[k])).join(','))].join('\n')+'\n';
}

function parse(raw,channel) {
    const lines=raw.trim().split(/\r?\n/);
    check(lines.shift().startsWith('Data_Point,Test_Time,DateTime,Step_Time,Step_Index,Cycle_Index,Current,Voltage,'),'header');
    const parts=[];
    for (const line of lines) {
        const fields=line.split(',');
        check(fields.slice(0,8).length===8 && fields.slice(0,8).every(k=>k.trim()!=='' && Number.isFinite(+k)),'missing metadata');
        const [id,time,,t,step,cycle,current,v]=fields.map(Number);
        let p=parts.at(-1);
        if(!p || p.step!==step || p.cycle!==cycle) {
            p={step,cycle,readings:[]};
            parts.push(p);
        }
        p.readings.push({id,time,t,current,v});
    }
    const audit=[], eligible=[];
    for(const [i,rest] of parts.entries()){
        const {cycle,step,readings}=rest;
        if(cycle<0 || cycle>=4 || step<4 || step>36 || step%4) continue;
        const pulse=parts[i-1], last=pulse.readings.at(-1), rate=rates[step/4-1];
        check(pulse.step===step-1 && pulse.cycle===cycle && last.id+1===readings[0].id &&
              Math.abs(last.current/1.1-rate)<.02 && Math.abs(last.t*last.current/3600-.22)<.001,'pulse check');
        let charge=0, offRate=0, previous=0;
        for (const p of pulse.readings) {
            const interval=p.t-previous;
            check(interval>=0 && p.current>0,'pulse monotonicity');
            charge+=interval*p.current/3600;
            if(Math.abs(p.current/1.1-rate)>.1)offRate+=interval;
            previous=p.t;
        }
        check(Math.abs(charge-.22)<.001,'integrated charge');
        const prior=parts[i-2].readings.at(-1);
        const valid=readings.filter(r=>r.t>0);
        check(readings.every(r=>r.current===0) && valid.every((r,j)=>!j || r.t>=valid[j-1].t),'rest check');
        const near=t=>valid.reduce((p,r)=>Math.abs(r.t-t)<Math.abs(p.t-t)?r:p);
        const want=[120,240,360,480,600,3600];
        const missing=want.filter(t=>Math.abs(near(t).t-t)>.1);
        const key={channel,soc:states[cycle],rate};
        audit.push({...key,step,pulse_s:last.t,charge_Ah:charge,off_rate_s:offRate,previous_A:prior.current,first_s:readings[0].t,last_s:readings.at(-1).t,
                    samples:readings.length,invalid_time_ids:readings.filter(r=>r.t<=0).map(r=>r.id).join("/"),missing_s:missing.join('/'),eligible:!missing.length});
        if(missing.length) continue;
        const early=Array.from({length:10},(_,j)=>near(120*(j+1)));
        check(early.every((r,j)=>Math.abs(r.t-120*(j+1))<=.1),'additional time missing');
        eligible.push({...key,pulse:last.t,early,target:near(3600).v});
    }
    check(audit.length===36 && new Set(audit.map(r=>r.soc+'/'+r.rate)).size===36,'rest count');
    return {audit,eligible};
}

function forecast(points,x) {
    const xs=points.map(p=>x(p.t)), u=mean(xs), v=mean(points.map(p=>p.v));
    const ss=sum(xs.map(a=>(a-u)**2));
    check(ss>0,'constant covariate');
    return v+(x(3600)-u)*sum(points.map((p,i)=>(p.v-v)*(xs[i]-u)))/ss;
}
function chooseTime(ref) {
    let lowest=Infinity, chosen;
    for(let tau=60;tau<=3600;tau+=30) {
        const mae=mean(ref.map(r=>Math.abs(forecast(r.start,t=>Math.exp(-t/tau))-r.target)));
        if(mae<lowest) { lowest=mae; chosen=tau; }
    }
    return chosen;
}

function fit(rests) {
    const rows=[];
    for(const minutes of windows) {
        const cases=rests.map(r=>({...r,start:r.early.slice(0,minutes/2)}));
        for(const channel of channels) {
            const ref=cases.filter(r=>r.channel!==channel);
            const tau=chooseTime(ref);
            for(const r of cases.filter(r=>r.channel===channel)) {
                const {start,soc,rate,pulse}=r, last=start.at(-1).v;
                const vshift=omitRate=>median(ref.filter(p=>p.soc===soc && (!omitRate || p.rate!==rate))
                    .map(p=>p.target-p.start.at(-1).v));
                const predictions={
                    diffusion:forecast(start,t=>Math.sqrt(t+pulse)-Math.sqrt(t)),
                    last,
                    inverse:forecast(start,t=>1/Math.sqrt(t)),
                    log:forecast(start,t=>Math.log(t)),
                    exponential:forecast(start,t=>Math.exp(-t/tau)),
                    state:last+vshift(false),
                    state_other_rates:last+vshift(true)
                };
                const out={minutes,channel,soc,rate,tau_s:tau};
                for(const k of models)out[k]=1000*(predictions[k]-r.target);
                rows.push(out);
            }
        }
    }
    return rows;
}

function readErrors(content) {
    const lines=content.trim().split(/\r?\n/);
    const keys=['minutes','channel','soc','rate','tau_s',...models];
    check(lines.shift()===keys.join(','),'errors header');
    const rows=lines.map(line=>{
        const a=line.split(',');
        check(a.length===keys.length && a.every(x=>x!=='' && Number.isFinite(+x)),'invalid error row');
        return Object.fromEntries(keys.map((k,i)=>[k,+a[i]]));
    });
    check(rows.length===207 && new Set(rows.map(r=>[r.minutes,r.channel,r.soc,r.rate].join('/'))).size===207,'errors count');
    return rows;
}

function metrics(rows,model) {
    const y=rows.map(r=>r[model]), a=y.map(Math.abs);
    const within=a.filter(x=>x<=1).length;
    return {model,n:y.length,bias:mean(y),mae:mean(a),max:Math.max(...a),within,share:within/y.length};
}
function summarize(rows) {
    const overall=[], byState=[], omitted=[], decision=[];
    const best=table=>table.filter(x=>x.model!=='diffusion').sort((a,b)=>a.mae-b.mae)[0];
    for(const minutes of windows) for(const channel of channels) {
        const sub=rows.filter(r=>r.minutes===minutes && r.channel===channel);
        const other=rows.filter(r=>r.minutes===minutes && r.channel!==channel);
        const common=sub.filter(r=>other.some(t=>t.soc===r.soc && t.rate===r.rate));
        check(sub.length===(channel===15?34:35) && common.length===34 && sub.every(r=>r.tau_s===sub[0].tau_s),
              'case counts');
        for(const [sample,s] of [['all',sub],['matched',common]]) {
            for(const model of models)overall.push({minutes,channel,sample,tau_s:s[0].tau_s,...metrics(s,model)});
        }
        if(minutes!==10)continue;
        for(const soc of states)for(const model of models)
            byState.push({channel,soc,...metrics(sub.filter(r=>r.soc===soc),model)});
        for(const rate of rates) {
            const left=sub.filter(r=>r.rate!==rate);
            const table=models.map(m=>metrics(left,m));
            const control=best(table);
            omitted.push({channel,omit_rate:rate,n:left.length,primary_mae:table[0].mae,
                          best_control:control.model,control_mae:control.mae,relative_gain:1-table[0].mae/control.mae});
        }
        const all=models.map(m=>metrics(sub,m)), primary=all[0], control=best(all);
        decision.push({channel,primary_mae:primary.mae,primary_max:primary.max,best_control:control.model,
                       control_mae:control.mae,relative_gain:1-primary.mae/control.mae,
                       mean_pass:primary.mae<=1,max_pass:primary.max<=3,gain_pass:primary.mae<=.8*control.mae});
    }
    return {overall,byState,omitted,decision};
}

// Post-analysis agreement of the voltage changes on the two channels.
// Count a shared condition only once. Exhaustively reassign rates within state.
function pairing(rows) {
    const agreements=[], allocations=[], position=[];
    for (const minutes of windows) {
        const cases=rows.filter(r=>r.minutes===minutes);
        const shared=[];
        for(const r of cases.filter(r=>r.channel===15)) {
            const second=cases.find(p=>p.channel===16 && p.soc===r.soc && p.rate===r.rate);
            check(second,'expected overlap');
            shared.push({soc:r.soc,rate:r.rate,a:r.last,b:second.last});
        }
        for(const firstIncluded of [true,false]) {
            const subset=shared.filter(r=>firstIncluded || r.rate!==3.6);
            const paired=subset.map(r=>Math.abs(r.a-r.b));
            const byState=states.map(soc=>subset.filter(r=>r.soc===soc));
            let unmatched=0;
            for (const block of byState) {
                const a=block.map(r=>r.a), b=block.map(r=>r.b);
                const n=block.length, cost=a.map(x=>b.map(y=>Math.abs(x-y)));
                const total=sum(cost.map((row,i)=>row[i]));
                const wrong=(sum(cost.map(row=>sum(row)))-total)/(n-1);
                unmatched+=wrong;
                if(minutes!==10)continue;
                let draws=0,asClose=0;
                function visit(i,used,loss) {
                    if(i===n) {
                        draws++;
                        if(loss<=total+1e-8)asClose++;
                        return;
                    }
                    for(let j=0;j<n;j++) if(!(used & (1<<j)))
                        visit(i+1,used | (1<<j),loss+cost[i][j]);
                }
                visit(0,0,0);
                check(draws===a.reduce((p,_,i)=>p*(i+1),1),'permutation count');
                allocations.push({minutes,firstIncluded,soc:block[0].soc,n,matched_mae:total/n,
                                  other_rate_mae:wrong/n,draws,asClose,fraction:asClose/draws});
            }
            agreements.push({minutes,firstIncluded,n:subset.length,mae:mean(paired),max:Math.max(...paired),
                             within_1mV:paired.filter(x=>x<=1).length,other_rate_mae:unmatched/subset.length});
        }
        for (const channel of channels) for(const first of [true,false]) {
            const sub=cases.filter(r=>r.channel===channel && (r.rate===3.6)===first);
            for(const k of ['diffusion','state','state_other_rates'])
                position.push({minutes,channel,first,...metrics(sub,k)});
        }
    }
    return {agreements,allocations,position};
}

function figure(stats,rows) {
    const out=[
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 574" width="1040" height="574" role="img" aria-labelledby="t d">',
        '<title id="t">Predicting the one-hour voltage from ten minutes of rest</title>',
        '<desc id="d">The diffusion forecast has more mean absolute error than carrying forward the last value. Voltage changes on the two channels are similar at matched conditions. First pulses differ from later pulses.</desc>',
        '<rect width="1040" height="574" fill="white"/>',
        '<g font-family="sans-serif" fill="#163347" font-size="15">',
        '<text x="24" y="34" font-weight="bold" font-size="23">One-hour voltage after a charge pulse</text>',
        '<text x="24" y="61" font-size="16">Ten minutes observed  /  69 rests on two channels  /  historical LFP cell tests</text>',
        '<text x="24" y="104" font-size="18" font-weight="bold">A   Mean absolute forecast error (mV)</text>',
        '<text x="598" y="104" font-size="18" font-weight="bold">B   Voltage drop from 10 to 60 min (mV)</text>'
    ];
    const colors=['#006b72','#683ba2'];
    const label={state:'State median',state_other_rates:'Other rates',exponential:'Exponential',
        inverse:'Inverse root',last:'Last reading',diffusion:'Diffusion',log:'Log time'};
    for (const [i,c] of channels.entries()) {
        const x=25+i*183;
        out.push('<rect x="'+x+'" y="127" width="17" height="11" fill="'+colors[i]+'"/>',
                 '<text x="'+(x+24)+'" y="138">CH'+c+' ('+(i?35:34)+' rests)</text>');
    }
    for(const [i,k] of Object.keys(label).entries()) {
        const y=171+50*i;
        out.push('<text x="24" y="'+(y+8)+'">'+label[k]+'</text>');
        for(const [j,c] of channels.entries()) {
            const v=stats.overall.find(r=>r.channel===c && r.sample==='all' && r.minutes===10 && r.model===k).mae;
            const width=(45*v).toFixed(2), top=y+j*17-11;
            out.push('<rect x="157" y="'+top+'" width="'+width+'" height="12" fill="'+colors[j]+'"/>',
                     '<text x="'+(165+Number(width))+'" y="'+(top+11)+'" font-size="14">'+v.toFixed(2)+'</text>');
        }
    }
    const X=t=>(625+54*t).toFixed(2), Y=t=>(509-54*t).toFixed(2);
    for(let i=0;i<=7;i++) {
        out.push('<path d="M625 '+Y(i)+'H1003M'+X(i)+' 131V509" stroke="#d6dfe2"/>',
                 '<text x="610" y="'+(+Y(i)+5)+'" text-anchor="end">'+i+'</text>',
                 '<text x="'+X(i)+'" y="530" text-anchor="middle">'+i+'</text>');
    }
    out.push('<path d="M625 509L1003 131" stroke="#758796" stroke-width="2" stroke-dasharray="6 4"/>',
             '<text x="814" y="555" text-anchor="middle">CH15</text>',
             '<text transform="translate(573 320) rotate(-90)" text-anchor="middle">CH16</text>',
             '<rect x="643" y="150" width="11" height="11" fill="#ab4512"/><text x="665" y="161">First pulse in block</text>',
             '<circle cx="648" cy="183" r="5" fill="#006b72"/><text x="665" y="188">Later pulse</text>');
    const selected=rows.filter(r=>r.minutes===10);
    for(const r of selected.filter(r=>r.channel===15)) {
        const s=selected.find(t=>t.channel===16 && t.soc===r.soc && t.rate===r.rate);
        const x=X(r.last), y=Y(s.last);
        if(r.rate===3.6)
            out.push('<rect x="'+(+x-5.5).toFixed(2)+'" y="'+(+y-5.5).toFixed(2)+'" width="11" height="11" fill="#ab4512"/>');
        else
            out.push('<circle cx="'+x+'" cy="'+y+'" r="5" fill="#006b72" fill-opacity=".65" stroke="white" stroke-width=".6"/>');
    }
    out.push('<text x="24" y="537">Calibration uses the other channel’s complete records.</text>',
             '</g></svg>');
    return out.join('\n')+'\n';
}

function selfTest() {
    const x=t=>Math.sqrt(t+100)-Math.sqrt(t);
    const points=[120,240,360,480,600].map(t=>({t,v:3+.01*x(t)}));
    check(Math.abs(forecast(points,x)-(3+.01*x(3600)))<1e-12,'diffusion test');
    const f=t=>3.3+.04*Math.exp(-t/630);
    check(chooseTime([{start:points.map(p=>({t:p.t,v:f(p.t)})),target:f(3600)}])===630,'exponential test');
    check(median([2,5,4,1])===3 && median([1,2,4])===2,'median test');
}

// Source revision ec9508f9d2d6098f6e9a46dfaf79a222e65d7491 in petermattia/battery-parameter-spaces.
const inputs={
    "Validation/Overpotential analysis/2019-01-14-GITT_CH15.csv": "d557d146dce0682c0ad0721c9d271ca49d522ef8",
    "Validation/Overpotential analysis/2019-01-14-GITT_CH16.csv": "a988016b7118c056b5659e0806103d108a8ca68e"
};
function main(args) {
    const fs=require('node:fs'), path=require('node:path');
    const write=args.includes('--write');
    args=args.filter(s=>s!=='--write');
    check(!args.length || (args.length===2 && args[0]==='--source'),
          'usage: node relaxation.cjs [--source ARCHIVE] [--write]');
    selfTest();
    const out=(name,suffix='.csv')=>path.join(__dirname,'..','results','relaxation_'+name+suffix);
    const files=new Map();
    let errors;
    if(args.length) {
        const {createHash}=require('node:crypto');
        const all=[], audit=[];
        for(const [name,id] of Object.entries(inputs)) {
            const bytes=fs.readFileSync(path.join(args[1],name));
            const digest=createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex');
            check(digest===id,'archive mismatch '+name);
            const data=parse(bytes.toString('utf8'),Number(name.match(/CH(\d+)\.csv/)[1]));
            audit.push(...data.audit);
            all.push(...data.eligible);
        }
        check(all.length===69 && audit.filter(r=>r.invalid_time_ids).length===2,'rest accounting');
        errors=csv(fit(all));
        const clean=all.filter(r=>!audit.some(a=>a.channel===r.channel && a.soc===r.soc &&
                                                     a.rate===r.rate && a.invalid_time_ids));
        check(clean.length===67,'time sensitivity');
        const refit=fit(clean).filter(r=>r.minutes===10);
        const sensitivity=channels.flatMap(channel=>{
            const sub=refit.filter(r=>r.channel===channel);
            return models.map(m=>({channel,tau_s:sub[0].tau_s,...metrics(sub,m)}));
        });
        files.set(out('audit'),csv(audit));
        files.set(out('errors'),errors);
        files.set(out('time_check'),csv(sensitivity));
    } else errors=fs.readFileSync(out('errors'),'utf8');
    const rows=readErrors(errors), stats=summarize(rows), post=pairing(rows);
    check(stats.decision.every(r=>!r.mean_pass && !r.max_pass && !r.gain_pass),'primary result');
    for(const [name,data] of Object.entries({...stats,...post}))files.set(out(name),csv(data));
    files.set(out('comparison','.svg'),figure(stats,rows));
    for(const [name,content] of files) {
        if(write)fs.writeFileSync(name,content);
        else check(fs.readFileSync(name,'utf8').replace(/\r\n/g,'\n')===content,'stale output '+name);
    }
    console.log((write?'Wrote ':'Verified ')+files.size+' outputs for 69 rests, 34 shared conditions.');
    if(!args.length)console.log('Use --source to fit the models and check timing against the original records.');
}
main(process.argv.slice(2));
