// C17. Test each sign separately. Alpha uses units of 10^-6 mV/degree C.
// Temperature uses units of 10^-7 degree C relative to a common 30 C.
'use strict';
const {check,csv,readTable}=require('./particles.cjs');
const {inspect,search,loadRows,files,functional,curve}=require('./compatibility.cjs');
const {special,initialBound,historyTable}=require('./history_sign.cjs');
const abs=x=>x<0n?-x:x;
const max=(a,b)=>a>b?a:b;
const mv=10000000n,slope=1000000n;
const integer=x=>{check(Number.isSafeInteger(x),'integer expected');return BigInt(x);};
const ceil=(a,b)=>(a+b-1n)/b;
function input(row,temperature){
    check(row.id===temperature.id,'row match');
    return inspect(row).map(p=>{
        const z=temperature['z'+p.k];
        check(Number.isSafeInteger(z),'temperature required');
        return {...p,z};
    });
}
function corrected(points,alpha){
    return points.map(p=>({...p,y:Number(integer(p.y)-integer(alpha)*integer(p.z)/slope)}));
}
function line(points,model){
    check(model.cap===0,'unrestricted amplitude');
    const {norm,deficit,d}=functional(points,model);
    check(norm>0n && d.reduce((s,v)=>s+v,0n)===0n,'contrast norm');
    const z=points.reduce((s,p)=>s+d[p.k]*integer(p.z),0n);
    return {norm,deficit,z,d};
}
function checkCurve(points,m){
    const {upper}=curve(corrected(points,m.alpha),m);
    // One unit for truncating the adjusted voltage and one temperature unit
    // for the distance between the retained and original temperature.
    return {alpha:integer(m.alpha),upper:upper+1n+ceil(abs(integer(m.alpha)),slope)};
}
// Search proposes curves and separating contrasts, independently verified below.
// Bisect the derivative of the finite-grid distance for each direction and offset.
function propose(points){
    const fits=new Map();
    function get(alpha){
        if(!fits.has(alpha)){
            const data=corrected(points,alpha);
            let fit;
            for(let depth=6;depth>=0;depth--){
                try{fit=search(data,0,depth);break;}
                catch(e){if(!depth || !['iteration limit','unbounded pivot'].includes(e.message))throw e;}
            }
            fits.set(alpha,{alpha,...fit});
        }
        return fits.get(alpha);
    }
    get(0);
    for(const sign of [-1,1]){
        for(const limit of [100000,1000000,5000000])get(sign*limit);
        for(const eta of [0,.01,.05,.1]){
            let lo=0,hi=5000000;
            for(let i=0;i<14;i++){
                const mid=Math.round((lo+hi)/2),r=get(sign*mid);
                const gradient=r.a.reduce((s,[k,a])=>
                    s+a*points.find(p=>p.k===k).z/1e19,0);
                if(sign*gradient<eta)lo=mid;else hi=mid;
            }
        }
    }
    return [...fits.values()];
}

// For x=|alpha| and either sign, every line gives a necessary inequality
// delta >= (deficit + x * (sign*d.T - eta*norm))/norm.
// Evaluate on an entire half-line or interval using constant lower bounds
// from pairs with opposite slopes, and the individual endpoint minima.
function envelope(lines,sign,eta,cap){
    const constraints=lines.map(({deficit,norm,z})=>({
        b:deficit,n:norm,m:sign*z-(eta+1n)*norm}));
    let best={lower:0n,first:-1,second:-1};
    function keep(i,j,v){
        if(v>best.lower)best={lower:v,first:i,second:j};
    }
    constraints.forEach(({b,n,m},i)=>{
        if(m>=0n)keep(i,-1,b/n);
        else if(cap!==null)keep(i,-1,(b*slope+cap*m)/(n*slope));
        if(m<=0n)return;
        constraints.forEach(({b:c,n:k,m:w},j)=>{
            if(w<0n)keep(i,j,(m*c-w*b)/(m*k-w*n));
        });
    });
    return best;
}
function assess(id,models,lines,curves,eta,cap){
    const pos=envelope(lines,1n,eta,cap),neg=envelope(lines,-1n,eta,cap);
    const lower=pos.lower<neg.lower?pos.lower:neg.lower;
    let upper=null,index=-1;
    curves.forEach(({alpha,upper:v},i)=>{
        if(cap!==null && abs(alpha)>cap)return;
        // Independent shifts may absorb up to |alpha|*eta of each residual.
        const u=max(0n,v-abs(alpha)*eta/slope);
        if(upper===null || u<upper){upper=u;index=i;}
    });
    check(index>=0 && upper>=lower,'thermal bounds');
    const status=upper<=mv/10n?'possible':lower>mv/10n?'excluded':'open';
    return {id,offset_C:Number(eta)/1e7,limit:cap===null?'free':Number(cap)/1e6,
        lower_mV:Number(lower)/1e7,upper_mV:Number(upper)/1e7,status,
        example_slope:models[index].alpha/1e6,example:index,
        pos1:pos.first,pos2:pos.second,neg1:neg.first,neg2:neg.second};
}
function compare(points,{id,fits}){
    const lines=fits.map(r=>line(points,r)),curves=fits.map(r=>checkCurve(points,r));
    return [[0n,null],...[0n,100000n,500000n,1000000n].flatMap(eta=>
        [100000n,1000000n,5000000n].map(cap=>[eta,cap]))]
        .map(([eta,cap])=>assess(id,fits,lines,curves,eta,cap));
}

// Exploratory joint check. For each sign of alpha take the unrestricted
// temperature proof's winning constraint(s). The combination has nonnegative
// slope in |alpha| after allowing the temperature representation error.
function joint(points,record,history,primary){
    const age=Math.floor(history[record.id].age_s);
    function bound(sign,i,j){
        const u=line(points,record.fits[i]),m=sign*u.z-u.norm;
        if(j===-1){
            check(m>=0n,'unbounded slope');
            return initialBound(points,age,u).initial_min_mV;
        }
        const v=line(points,record.fits[j]),k=sign*v.z-v.norm;
        check(m>0n && k<0n,'slope signs');
        // The weighted sum of the norms safely bounds the combined norm.
        const c={norm:m*v.norm-k*u.norm,deficit:m*v.deficit-k*u.deficit,
            d:u.d.map((a,n)=>m*v.d[n]-k*a)};
        return initialBound(points,age,c).initial_min_mV;
    }
    const pos=bound(1n,primary.pos1,primary.pos2),neg=bound(-1n,primary.neg1,primary.neg2);
    return {id:record.id,age_s:age,positive_mV:pos,negative_mV:neg,
        initial_min_mV:Math.min(pos,neg)};
}


function figure(outputs,previous){
    const ink='#182f44',muted='#415b6d',rule='#ced9df',red='#a33a28',blue='#136b65';
    const svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="500" viewBox="0 0 1100 500" role="img" aria-labelledby="title desc">',
        '<title id="title">Temperature adjustment leaves four discrepancies</title>',
        '<desc id="desc">All four minimum error bounds remain above 0.1 mV for the recorded temperatures. Independent offsets at every reading can make some fits possible. The two first January rests are less sensitive than the other two cases.</desc>',
        '<rect width="1100" height="500" fill="#fbfcfa"/>','<g font-family="sans-serif">'];
    function text(x,y,s,size=15,color=ink,anchor='start',weight=400){
        svg.push('<text x="'+x+'" y="'+y+'" font-size="'+size+'" fill="'+color+
            '" text-anchor="'+anchor+'" font-weight="'+weight+'">'+s+'</text>');
    }
    function line(x,y,u,v,color=rule,dash=''){
        svg.push('<line x1="'+x+'" y1="'+y+'" x2="'+u+'" y2="'+v+
            '" stroke="'+color+'" stroke-width="1.3"'+(dash?' stroke-dasharray="'+dash+'"':'')+'/>');
    }
    text(32,42,'A temperature correction alone leaves four discrepancies',25,ink,'start',700);
    text(32,71,'Each rest has its own constant temperature coefficient. The voltage tolerance is ±0.1 mV per reading.',16,muted);
    line(32,92,1066,92);
    text(32,127,'A   Required tolerance in mV',19,ink,'start',700);
    text(32,154,'Lower bounds using logged temperatures and any slope',14,muted);
    text(574,127,'B   Sensitivity to temperature uncertainty',19,ink,'start',700);
    text(574,154,'Allow an independent offset at each reading',14,muted);
    const x=v=>135+1110*v;
    for(const t of [0,.1,.2,.3]){
        const u=x(t);
        line(u,201,u,417,t===.1?ink:rule,t===.1?'4 3':'');
        text(u,193,t,14,muted,'middle');
    }
    for(const [block,eta] of [.01,.05,.1].entries()){
        const left=575+block*169;
        text(left+68,186,'±'+eta.toFixed(2)+' °C',15,ink,'middle',700);
        for(const [col,cap] of [.1,1,5].entries()){
            const a=left+col*47;
            text(a+21,209,cap,14,muted,'middle');
            for(const [row,id] of special.entries()){
                const r=outputs.find(v=>v.id===id && v.limit===cap && v.offset_C===eta);
                const yes=r.status==='possible',y=219+row*52;
                svg.push('<rect x="'+a+'" y="'+y+'" width="43" height="38" rx="4" fill="'+(yes?'#cce8df':'#f5d9d1')+'"/>');
                text(a+21,y+25,yes?'yes':'no',15,yes?blue:red,'middle',700);
            }
        }
    }
    for(const [i,id] of special.entries()){
        const old=previous.find(r=>r.id===id && r.cap==='free');
        const item=outputs.find(r=>r.id===id && r.limit==='free');
        const y=238+i*52;
        text(32,y+5,old.file+' / '+id,14);
        for(const [v,dy,fill] of [[old.lower,-13,muted],[item.lower_mV,3,red]]){
            svg.push('<rect x="135" y="'+(y+dy)+'" width="'+(v*1110).toFixed(2)+'" height="11" fill="'+fill+'"/>');
            text(x(v)+7,y+dy+10,v.toFixed(4),13,fill);
        }
    }
    text(32,451,'■  No temperature term',15,muted);
    text(260,451,'■  With temperature term',15,red);
    text(32,478,'The dashed line marks 0.1 mV.',14,muted);
    text(574,451,'Columns give the maximum absolute slope in mV/°C.',14,muted);
    text(574,478,'A yes means some choice of offsets allows a fit.',14,blue);
    return svg.concat('</g>','</svg>','').join('\n');
}

function tests(){
    const fake=[{norm:1n,deficit:6n,z:3n},{norm:1n,deficit:10n,z:-1n}];
    const p=envelope(fake,1n,0n,null),q=envelope(fake,1n,0n,0n);
    check(p.lower===8n && q.lower===10n,'two supporting lines');
    const independent=envelope([{norm:1n,deficit:10n,z:-1n}],1n,0n,null);
    check(independent.lower===0n,'one unbounded direction');
    check(envelope(fake,1n,3n,null).lower===0n,'independent temperature errors');
    check(corrected([{y:100,z:-10}],500000)[0].y===105,'adjustment sign');
}
function main(args){
    const write=args.at(-1)==='--write';
    if(write)args.pop();
    check(!args.length || (args.length===1 && args[0]==='--search'),
        'usage: node temperature.cjs [--search] [--write]');
    tests();
    const {read,save}=files(),pending={};
    const rows=loadRows(read),temps=readTable(read('history_temperature.csv'));
    const {history}=historyTable(JSON.parse(read('history_steps.json')));
    const use=id=>input(rows[id],temps[id]);
    const name='temperature_evidence.json';
    const records=args.length?special.map(id=>({id,fits:propose(use(id))})):JSON.parse(read(name));
    if(args.length)pending[name]=JSON.stringify(records)+'\n';
    check(records.length===4 && records.every((r,i)=>r.id===special[i]),'target rests');
    const jointCases=[],outputs=[];
    for(const record of records){
        const h=history[record.id];
        check(h.envelope!=='open' && h.envelope_gaps!=='open','history sign');
        const points=use(record.id),out=compare(points,record);
        check(out[0].status==='excluded' && out[0].upper_mV-out[0].lower_mV<.0003,'primary result');
        jointCases.push(joint(points,record,history,out[0]));
        outputs.push(...out);
    }
    check(outputs.length===52 && outputs.filter(r=>r.status==='excluded').length===36 &&
          outputs.every(r=>r.status!=='open'),'sensitivity counts');
    pending['temperature_limits.csv']=csv(outputs);
    pending['temperature.svg']=figure(outputs,readTable(read('compatibility_cases.csv')));
    pending['temperature_joint.csv']=csv(jointCases);
    save(pending,write);
    console.log('Verified four unbounded-slope tests and 48 temperature sensitivity checks.');
}
if(require.main===module)main(process.argv.slice(2));
