// C17–C18. Recover charge, timing and temperature at the C14 records.
'use strict';
const {parse,readTable,check,csv,median,peak}=require('./particles.cjs');
const {sources}=require('./aged.cjs');
const {loadRows,files,inspect,functional}=require('./compatibility.cjs');
const special=[18,52,59,230];
const tick=1e4,amp=1e10;
const min=(a,b)=>a<b?a:b;
function fixed(v,n){
    const x=Math.round(v*n);
    check(Number.isSafeInteger(x) && Math.abs(v*n-x)<.0005,'source resolution');
    return BigInt(x);
}
function split(raw){
    const lines=raw.trim().split(/\r?\n/);
    const header=lines.shift().split(',');
    check(header[14]==='Temperature' && header[6]==='Current','headers');
    const parts=[];
    for(const line of lines){
        const f=line.split(','),[i,time,,t,k,b,I,V]=f.map(Number);
        const temp=f[14].trim()===''?null:+f[14];
        check(Number.isFinite(temp) || (k===0 && i===0),'missing temperature');
        if(!parts.length||k!==parts.at(-1).k||b!==parts.at(-1).b)parts.push({k,b,rows:[]});
        parts.at(-1).rows.push({i,time,t,I,V,temp});
    }
    const end=parts.findIndex(z=>z.b===3&&z.k===36);
    check(end>0,'last rest');
    return parts.slice(0,end+1);
}
function summarize(part,prev){
    const {k,b,rows}=part,first=rows[0];
    const rest=k>=4 && k<=36 && k%4===0;
    const sign=Math.sign(first.I);
    let right=0n,left=0n,lower=0n,r2=0n,l2=0n,w2=0n,priorT=0n,priorI=fixed(first.I,amp),bad=0;
    for(const r of rows){
        const i=fixed(r.I,amp),t=fixed(r.t,tick);
        check(Math.sign(r.I)===sign && (!rest||i===0n),'current direction');
        if(t<priorT || t<=0n){
            check(sign===0,'clock under current');
            bad++;
        }
        const square=t*t-priorT*priorT;
        r2+=i*square;l2+=priorI*square;w2+=min(i,priorI)*square;
        lower+=(t-priorT)*min(i,priorI);
        right+=(t-priorT)*i;left+=(t-priorT)*priorI;
        priorT=t;priorI=i;
    }
    check(priorT>0n,'step length');
    const gap=prev?fixed(first.time,tick)-fixed(first.t,tick)-fixed(prev.time,tick):0n;
    return {b,k,sign,rest,right,left,lower,r2,l2,w2,gap,duration:priorT,bad,n:rows.length};
}
// Age is elapsed time backwards from the start of the rest. On a step
// of constant sign F (integrated current) is monotone, even for a varying rate.
function signTest(history,side,includeGap){
    let F=0n,L=0n,floor=0n,low=0n;
    for(let j=history.length-1;j>=0;j--){
        const {duration,gap}=history[j],next=F+history[j][side];
        // L = twice the time integral of F. Each step adds 2*F*D
        // plus twice the current's first moment about the forward step start.
        // Negative current makes the area concave, so endpoints suffice.
        // For a positive step spanning zero use a lower rectangle as well.
        if(F<0n && next>0n)low=min(low,L+2n*F*duration);
        L+=2n*F*duration+history[j][{right:'r2',left:'l2',lower:'w2'}[side]];
        low=min(low,L);
        floor=min(floor,next);
        F=next;
        if(includeGap && gap>0n){L+=2n*F*gap;low=min(low,L);}
    }
    const result=F<0n?'negative_long':floor>=0n?'positive':low>=0n?'integrated':'open';
    return {net:Number(F)/(tick*amp*3.6),minimum:Number(floor)/(tick*amp*3.6),
            area:Number(low)/(2*tick*tick*amp*3.6),result};
}

function recover(root,rows){
    const blocks=[],temps=[],context=[];
    const files=sources(root);
    for(const [name,raw] of Object.entries(files).filter(([p])=>!p.includes('Metadata'))){
        const ref=parse(raw,name).rests,parts=split(raw);
        const file=ref[0].row.series+ref[0].row.channel;
        const steps=[];
        let index=0;
        for(const [i,p] of parts.entries()){
            const step=summarize(p,parts[i-1]?.rows.at(-1));
            const {k,b,n,duration,gap,sign,rest,right,left,lower,bad}=step;
            const s={k,b,n,sign,rest,duration:Number(duration),gap:Number(gap),
                r2:String(step.r2),l2:String(step.l2),w2:String(step.w2),
                right:String(right),left:String(left),lower:String(lower),bad,id:null};
            if(rest){
                const old=ref[index++].row;
                if(old.eligible){
                    const id=temps.length,r=rows[id];
                    check(file===r.file && old.bin===r.bin && old.pos*4===k &&
                          old.nominal===20*(b+1),'identity');
                    s.id=id;
                    const record={id};
                    const v=[],dt=[];
                    for(let j=1;j<=30;j++){
                        const t=j*120;
                        const a=p.rows.reduce((u,w)=>Math.abs(u.t-t)<=Math.abs(w.t-t)?u:w);
                        if(r.t[j]===null){
                            check(Math.abs(a.t-t)>.1,'undocumented missing time');
                            record['z'+j]='';continue;
                        }
                        check(Math.abs(r.t[j]-a.t)<1e-6 && Number.isFinite(a.temp),'timing or temperature');
                        check(Math.abs(r.y[j]-1000*(a.V-ref[index-1].early[4].v))<1e-6,'voltage');
                        record['z'+j]=Math.round((a.temp-30)*1e7);
                        v.push(a.temp);dt.push(a.t-t);
                    }
                    temps.push(record);
                    const pulse=steps.at(-1),before=steps.slice().reverse().find(q=>q.sign<0);
                    check(pulse.sign===1 && before && sign===0,'pulse context');
                    const f=Number(pulse.right)/(amp*tick*3.6);
                    const last=parts[i-1].rows.at(-1);
                    const between=steps.slice(steps.lastIndexOf(before)+1,-1);
                    const extra=between.reduce((v,s)=>v+Number(s.right),0)/(amp*tick*3.6);
                    context.push({id,file,bin:old.bin,pos:old.pos,rate:old.rate,
                        current_A:3.6*f*tick/pulse.duration,pulse_s:pulse.duration/tick,
                        charge_mAh:f,intervening_mAh:extra,previous_discharge_mAh:-Number(before.right)/(amp*tick*3.6),
                        pulse_end_V:last.V,pulse_end_C:last.temp,
                        T2_C:v[0],T60_C:v.at(-1),change_C:v.at(-1)-v[0],
                        span_C:Math.max(...v)-Math.min(...v),n:v.length,jitter_s:peak(dt),
                        special:+special.includes(id)});
                }
            }
            steps.push(s);
        }
        check(index===36,'rest count');
        blocks.push({file,steps});
    }
    return {blocks,temps,context};
}

function audit(history,set){
    const tests=['right','left','lower'].map(side=>signTest(history,side,set));
    const [r,l,m]=tests;
    return {right:r.result,left:l.result,envelope:['positive','integrated'].includes(m.result)?m.result:'open',
        right_net:r.net,left_net:l.net,min_right:r.minimum,min_left:l.minimum,
        min_envelope:m.minimum,area_envelope:m.area};
}
function historyTable(blocks){
    const out=[],issues=[];
    for(const {file,steps} of blocks){
        const past=[];
        let age=0n;
        for(const [index,s] of steps.entries()){
            const r={...s};
            for(const key of ['duration','gap','left','right','lower','l2','r2','w2'])r[key]=BigInt(s[key]);
            check(r.duration>0n && r.lower<=min(r.left,r.right) && r.w2<=min(r.l2,r.r2),'step bounds');
            if(s.rest)check(s.sign===0 && !r.left && !r.right && !r.w2,'rest current');
            if(s.gap<0 || s.bad>0)issues.push({file,index,block:s.b,step:s.k,id:s.id??'omitted',
                bad:s.bad,gap_s:s.gap/tick,zero_current:+(s.sign===0)});
            if(s.id!==null){
                check(s.rest && s.id===out.length,'rest order');
                const a=audit(past,false),b=audit(past,true);
                out.push({id:s.id,file,age_s:Number(age)/tick,...a,
                    right_gaps:b.right,left_gaps:b.left,envelope_gaps:b.envelope});
            }
            age+=r.duration;
            past.push(r);
        }
    }
    return {history:out,issues};
}

// Signed initial states at the beginning of the record. For a contrast d
// known nonnegative on every single decay, bound the maximum contribution
// per unit of initial amplitude after an age of at least age_s seconds.
// Taylor upper sums end at even degree for d>=0 and odd degree for d<0.
// Each positive monomial times exp(-age*lambda) peaks at lambda=j/age.
function initialBound(points,age_s,{d,deficit,norm},degree=12){
    const age=fixed(age_s,tick),prec=10n**12n;
    check(age>0n && degree%2===0 && degree>=2,'positive age and even degree');
    check(d.reduce((a,b)=>a+b,0n)===0n,'constant cancels');
    let factorial=1n,sup=0n;
    for(let j=1;j<=degree;j++){
        const k=BigInt(j);
        factorial*=k;
        const m=points.reduce((s,p)=>s+(j===degree && d[p.k]<0n?0n:
            d[p.k]*(-BigInt(p.t))**k),0n);
        if(m>0n){
            const top=prec*m*(1000n*k)**k,bottom=factorial*(2718n*age)**k;
            sup+=(top+bottom-1n)/bottom;
        }
    }
    check(sup>0n && norm>0n,'sensitivity');
    const gap=deficit-1000000n*norm;
    // Integer quotient in microvolts, rounded down. No additive temperature term.
    const lower=gap<=0n?0n:gap*prec/(sup*10000n);
    check(lower<=BigInt(Number.MAX_SAFE_INTEGER),'bound size');
    return {age_s,initial_min_mV:Number(lower)/1000};
}
function initialEffects(rows,history,records){
    const out=[];
    for(const id of special){
        const points=inspect(rows[id]),model=records[id].find(r=>r.cap===0);
        const h=history[id];
        check(h.envelope!=='open' && h.envelope_gaps!=='open','input sign');
        const w=functional(points,model);
        for(const fraction of [1,.5,.25]){
            const elapsed=Math.floor(h.age_s*fraction);
            const result=initialBound(points,elapsed,w);
            out.push({id,fraction,...result});
        }
    }
    return out;
}

function comparators(context){
    const table=[];
    for(const id of special){
        const r=context[id];
        for(const group of ['same_bin','same_file_position','same_position_bin']){
            const other=context.filter(s=>s.id!==id && (group==='same_bin'?s.bin===r.bin:
                group==='same_file_position'?s.file===r.file && s.pos===r.pos:
                s.pos===r.pos && s.bin===r.bin));
            const stat={id,group,n:other.length,other_exclusions:other.filter(s=>s.special).length};
            for(const k of ['span_C','change_C','charge_mAh','current_A','jitter_s']){
                const v=other.map(s=>s[k]);
                stat[k]=r[k];stat[k+'_median']=median(v);
                stat[k+'_min']=Math.min(...v);stat[k+'_max']=Math.max(...v);
            }
            table.push(stat);
        }
    }
    return table;
}
function tests(){
    const step=(value,duration)=>({right:BigInt(value*duration),duration:BigInt(duration),
        r2:BigInt(value*duration*duration),gap:0n});
    const sign=steps=>signTest(steps,'right',false).result;
    check(sign([step(-1,1),step(1,1)])==='positive','equal pulses');
    check(sign([step(-3,1),step(1,1)])==='negative_long','negative background');
    check(sign([step(2,1),step(-2,1),step(1,2)])==='positive','positive integral');
    check(sign([step(3,1),step(-3,1),step(1,2)])==='integrated','second integral');
    check(sign([step(5,1),step(-5,1),step(1,1)])==='open','unresolved history');
    // Nonnegative endpoint areas can conceal an interior minimum.
    check(sign([step(1,10),step(-10,1),step(5,1)])==='open','hidden minimum');
    const a=initialBound([{k:1,t:10000},{k:2,t:20000}],1000,
        {norm:2n,d:[0n,1n,-1n],deficit:4000000n});
    check(a.initial_min_mV>=540 && a.initial_min_mV<=545,'initial mode scale');
}
function main(args){
    const write=args.at(-1)==='--write';
    if(write)args.pop();
    check(!args.length || (args.length===2 && args[0]==='--source'),
        'usage: node history_sign.cjs [--source ROOT] [--write]');
    tests();
    const {read,save}=files(),pending={};
    const rows=loadRows(read),records=JSON.parse(read('compatibility_evidence.json'));
    if(args.length){
        const data=recover(args[1],rows);
        pending['history_steps.json']=JSON.stringify(data.blocks)+'\n';
        pending['history_temperature.csv']=csv(data.temps);
        pending['history_context.csv']=csv(data.context);
    }
    const get=k=>pending[k]??read(k);
    const blocks=JSON.parse(get('history_steps.json'));
    const {history,issues}=historyTable(blocks);
    const context=readTable(get('history_context.csv'));
    const temps=readTable(get('history_temperature.csv'));
    check(blocks.length===7 && history.length===rows.length && context.length===history.length &&
          temps.length===rows.length,'record counts');
    for(const row of rows){
        const r=context[row.id],t=temps[row.id];
        check(t.id===row.id && r.id===row.id && row.file===r.file && row.bin===r.bin &&
            history[r.id].file===r.file && r.special===+special.includes(r.id),'identity');
        const z=row.t.slice(1).flatMap((time,i)=>{
            const v=t['z'+(i+1)];
            check(time===null?v==='':Number.isSafeInteger(v),'temperature alignment');
            return time===null?[]:[30+v/1e7];
        });
        check(z.length===r.n && Math.abs(Math.max(...z)-Math.min(...z)-r.span_C)<2e-7 &&
            Math.abs(z.at(-1)-z[0]-r.change_C)<2e-7,'temperature summary');
    }
    const initial=initialEffects(rows,history,records);
    check(history.every(r=>r.right===r.right_gaps && r.left===r.left_gaps &&
        r.envelope===r.envelope_gaps),'timing sensitivity');
    check(issues.length===3 && history.filter(r=>r.right==='negative_long').length===62 &&
          history.filter(r=>r.left==='negative_long').length===71,'history audit');
    pending['history_signs.csv']=csv(history);
    pending['history_issues.csv']=csv(issues);
    pending['history_peers.csv']=csv(comparators(context));
    pending['history_initial.csv']=csv(initial);
    save(pending,write);
    console.log('Checked 248 current histories and 7438 temperature observations. All four C14 exceptions have nonnegative forced response.');
}
module.exports={special,initialBound,historyTable};
if(require.main===module)main(process.argv.slice(2));
