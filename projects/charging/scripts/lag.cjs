// C21. Exponential smoothing on the observation index with retention q.
// The first reading initializes the filter. For i>=2 the temperature shift
// from the initial reading equals (1-q) times a polynomial in q.
'use strict';
const {check,csv,readTable}=require('./particles.cjs');
const {inspect,search,functional,curve,files,loadRows}=require('./compatibility.cjs');
const {choose}=require('./timing_bounds.cjs');
const {special}=require('./history_sign.cjs');
const integer=x=>{check(Number.isSafeInteger(x),'unsafe integer');return BigInt(x);};
const min=(a,b)=>a<b?a:b,max=(a,b)=>a>b?a:b,abs=x=>x<0n?-x:x;
const unit=1000000n; // 0.1 mV in units of 10^-7 mV
function inputs(row,t){
    const points=inspect(row);
    check(row.id===t.id && points.length===30,'complete aligned observations');
    return points.map(p=>({...p,z:integer(t['z'+p.k])-integer(t.z1)}));
}
const {sufficient}=require('./response.cjs');

// Fixed q and coefficient. q is in thousandths, alpha in thousandths
// of a mV/degree C. Retain the exact filter numerator at each time.
function corrected(points,q,alpha){
    const Q=integer(q),A=integer(alpha),M=1000n;
    check(Q>=0n && Q<=M,'retention');
    let den=1n,z=0n;
    return points.map(p=>{
        z=z*Q+(M-Q)*p.z*den;
        den*=M;
        return {...p,y:Number(integer(p.y)-A*z/(M*den))};
    });
}

// Bernstein coefficients on [0,1] rounded down to integers. At each
// degree we subtract the independent 10^-7 C rounding allowances on
// the measured sample and on the initialization sample.
const floor=(x,y)=>x>=0n?x/y:-((-x+y-1n)/y);
const factorial=Array.from({length:28},(_,j)=>BigInt(j+1)).reduce((a,b)=>a*b);
const transform=Array.from({length:29},(_,k)=>Array.from({length:k+1},
    (_,j)=>choose(k,j)*(factorial/choose(28,j))));
function polynomial({norm,coeff},sign){
    return transform.map(row=>floor(row.reduce((s,v,j)=>
        s+v*(sign*coeff[j]-2n*norm),0n),factorial));
}
function split(row){
    const l=[],r=[];
    while(row.length){
        l.push(row[0]);r.push(row.at(-1));
        row=row.slice(1).map((v,j)=>(v+row[j])>>1n);
    }
    return [l,r.reverse()];
}
// Necessary on each interval: E_i + |alpha|(1-q) * low_i <= 0 for all i.
// Intersect the induced lower and upper bounds on the nonnegative multiplier.
function incompatible(lines,rows){
    let a=0n,b=1n,c=0n,d=0n,lo=-1,hi=-1;
    for(let i=0;i<lines.length;i++){
        const E=lines[i].E,m=rows[i].reduce(min);
        if(E>0n && m>=0n)return [i,-1];
        if(m<0n && E*b>a*(-m)){a=E;b=-m;lo=i;}
        if(m>0n && (!d || (-E)*d<c*m)){c=-E;d=m;hi=i;}
        if(d && a*d>c*b)return [lo,hi];
    }
    return null;
}
function cover(id,lines,sign,limit=10){
    const segments=[];
    function visit(rows,start,end,depth){
        const pair=incompatible(lines,rows);
        if(pair || depth===limit){
            segments.push({id,sign:Number(sign),start,end,depth,
                first:pair?.[0]??'',second:pair?.[1]??'',status:pair?'excluded':'open'});
            return;
        }
        const halves=rows.map(split),mid=(start+end)/2;
        visit(halves.map(r=>r[0]),start,mid,depth+1);
        visit(halves.map(r=>r[1]),mid,end,depth+1);
    }
    visit(lines.map(s=>polynomial(s,sign)),0,1,0);
    return segments;
}

// C22. For a proposed gain ratio r/10000 multiply the positive prefix
// weights by r and the negative ones by 10000, then take differences.
function gain(points,a,r){
    const {d}=functional(points,{a,cap:0});
    let prefix=0n,last=0n;
    const g=[0n];
    for(const {k} of points){
        prefix+=d[k];
        const value=prefix*(prefix>=0n?integer(r):10000n);
        g.push(value-last);
        last=value;
    }
    check(last===0n,'total');
    const norm=g.reduce((s,v)=>s+abs(v),0n);
    const deficit=-points.reduce((s,p)=>s+g[p.k]*integer(p.y),0n);
    const coeff=Array(29).fill(0n);
    for(let i=1;i<30;i++)for(let j=1;j<=i;j++)coeff[i-j]+=g[i+1]*points[j].z;
    return {norm,E:deficit-unit*norm,coeff};
}

// C21 and exploratory C22. Use a compact subset of C17 and C20
// witnesses and additional search points chosen after inspecting gaps.
// Extreme probe coefficients are numerical aids with no physical status.
const plans={
    18:{temperature:[4,20,43],monotone:[13],probes:[],ratio:11000},
    52:{temperature:[2,3,4,12],monotone:[6],ratio:11000,
        probes:[[750,-22000,11000],[900,-50000,11000],[940,-100000,11000],
                [995,-600000,11300],[970,-90000,11000],[990,-175000,11200],
                [650,-3600,11500]]},
    59:{temperature:[36,37,41,43,44],monotone:[],ratio:10020,
        probes:[[800,1000,10000],[780,1000,10000]]},
    230:{temperature:[0,35,36],monotone:[],probes:[],ratio:10100}
};
function nominate(id,points,before,nonlinear){
    const {temperature,monotone,probes}=plans[id];
    const fits=before.find(r=>r.id===id).fits;
    const pool=temperature.map(i=>({type:'C17',index:i,a:fits[i].a}));
    for(const j of monotone)pool.push({type:'decreasing',index:j,a:[[j+1,1e12],[j+2,-1e12]]});
    for(const r of nonlinear.filter(r=>r.id===id))pool.push({type:'C20',uv:r.uv,a:r.a});
    for(const [q,alpha,r] of probes){
        const v=search(corrected(points,q,alpha),0,r===10000?5:4,r/10000);
        const m={type:'probe',q,alpha,r,a:v.a};
        if(id===52 && q===650)m.terms=v.terms;
        pool.push(m);
    }
    return {id,pool};
}
function verify(points,{id,pool},ratio){
    const lines=pool.map(w=>gain(points,w.a,ratio));
    const out=[];
    for(const sign of [1n,-1n]){
        const leaves=cover(id,lines,sign);
        let end=0;
        for(const s of leaves){
            check(s.start===end && s.end>s.start,'partition');
            end=s.end;
            out.push({ratio:ratio/1e4,...s});
        }
        check(end===1,'retention coverage');
    }
    return out;
}
function jointExample(points,record){
    const entry=record.pool.find(m=>m.terms);
    const {q,alpha,terms}=entry;
    // z and the initial z each have up to one unit of rounding error.
    // An additional unit accounts for truncation of the voltage correction.
    const margin=1n+(2n*abs(integer(alpha))+999n)/1000n;
    const u=sufficient(corrected(points,q,alpha),terms,unit-margin);
    return {id:record.id,retention:q/1000,coefficient:alpha/1000,
        factor:(Number(u.factor)/1e9).toFixed(9),upper:(Number(u.hi)/1e9).toFixed(9)};
}

function figure(summary,lag){
    const ink='#162f45',muted='#405a70',blue='#246094',red='#aa421d',teal='#00756b',grid='#d2dedf';
    const svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="505" viewBox="0 0 1120 505" role="img" aria-labelledby="title desc">',
        '<title id="title">How much must the voltage slope vary?</title>',
        '<desc id="desc">The two strongest January cases require over 12 and 17 percent variation respectively at 0.1 mV tolerance. Both require over 10 percent with any single temperature lag as defined here.</desc>',
        '<rect width="1120" height="505" fill="#fcfcfa"/>','<g font-family="sans-serif">'];
    function label(x,y,s,size=15,color=ink,anchor='start',weight=400){
        svg.push('<text x="'+x+'" y="'+y+'" text-anchor="'+anchor+'" font-size="'+size+
            '" font-weight="'+weight+'" fill="'+color+'">'+s+'</text>');
    }
    function line(x,y,u,v,color=grid,width=1.2){
        svg.push('<line x1="'+x+'" y1="'+y+'" x2="'+u+'" y2="'+v+
            '" stroke="'+color+'" stroke-width="'+width+'"/>');
    }
    function dot(x,y,color,open=false){
        svg.push('<circle cx="'+x.toFixed(2)+'" cy="'+y+'" r="5.5" stroke="'+color+
            '" stroke-width="2.4" fill="'+(open?'#fcfcfa':color)+'"/>');
    }
    label(34,40,'Required variation in voltage sensitivity',26,ink,'start',700);
    label(34,70,'A linear response has 0% variation. A 10% variation means the largest slope is 1.10 times the smallest.',16,muted);
    line(34,90,1086,90);
    label(34,126,'A   No temperature correction',19,ink,'start',700);
    label(34,151,'Minimum variation by allowed voltage error',15,muted);
    label(595,126,'B   With a temperature lag',19,ink,'start',700);
    label(595,151,'Bounds on the minimum at ±0.1 mV',15,muted);
    line(566,111,566,477);
    const X=v=>130+14.9*v,Z=v=>702+18*v;
    for(const value of [0,5,10,15,20,25]){
        line(X(value),180,X(value),397);
        label(X(value),418,value+'%',13,muted,'middle');
        if(value>20)continue;
        line(Z(value),180,Z(value),397);
        label(Z(value),418,value+'%',13,muted,'middle');
    }
    special.forEach((id,i)=>{
        const y=206+i*55;
        label(34,y+5,'ID '+id,15);
        label(595,y+5,'ID '+id,15);
        for(const [u,dy,color] of [[50,-12,blue],[100,0,red],[200,12,teal]]){
            const r=summary.find(s=>s.id===id && s.uv===u);
            dot(X(100*((+r.lower + +r.upper)/2-1)),y+dy,color);
        }
        const r=lag.find(s=>s.id===id),a=100*(r.lower-1),b=100*(r.upper-1);
        line(Z(a),y,Z(b),y,teal,3);
        dot(Z(a),y,teal,true);dot(Z(b),y,teal);
        label(Z(a)-11,y+5,a.toFixed(1)+'%',13,muted,'end');
        label(Z(b)+11,y+5,b.toFixed(2)+'%',13,ink);
    });
    for(const [x,color,s] of [[42,blue,'±0.05 mV'],[202,red,'±0.1 mV'],[365,teal,'±0.2 mV']]){
        dot(x,451,color);label(x+14,456,s,15,color);
    }
    dot(603,451,teal,true);label(617,456,'Excluded through',15,muted);
    dot(815,451,teal);label(829,456,'Example fit at',15,muted);
    label(34,483,'Interval midpoints. Each bracket spans less than 0.04 percentage points.',13,muted);
    label(595,483,'Rounded values. A zero temperature coefficient is allowed.',13,muted);
    return svg.concat('</g>','</svg>','').join('\n');
}

function tests(){
    const v=[0n,1000n,2000n].map(z=>({z,y:5000}));
    check(corrected(v,0,1000)[2].y===3000 && corrected(v,1000,1000)[2].y===5000 &&
          corrected(v,500,-1000)[2].y===6250,'filter response');
    const paired=incompatible([{E:2n},{E:-1n}], [[-1n],[1n]]);
    check(paired[0]===0 && paired[1]===1,'opposing requirements');
    check(incompatible([{E:1n},{E:-1n}],[[-1n],[1n]])===null,'equality is feasible');
    const [left,right]=split([1n,-2n,0n]);
    check(left[0]===1n && left.at(-1)===right[0] && right.at(-1)===0n && left[1]===-1n,'floor rounding');
}
function main(args){
    const write=args.at(-1)==='--write';
    if(write)args.pop();
    check(!args.length || (args.length===1 && args[0]==='--search'),
        'usage: node lag.cjs [--search] [--write]');
    tests();
    const {read,save}=files(),rows=loadRows(read),pending={};
    const temps=readTable(read('history_temperature.csv'));
    const use=id=>inputs(rows[id],temps[id]);
    const name='lag_evidence.json';
    let records;
    if(args.length){
        const before=JSON.parse(read('temperature_evidence.json'));
        const nonlinear=JSON.parse(read('response_evidence.json'));
        records=special.map(id=>nominate(id,use(id),before,nonlinear));
        pending[name]=JSON.stringify(records)+'\n';
    }else records=JSON.parse(read(name));
    check(records.length===4 && records.every((r,i)=>r.id===special[i]),'target rests');
    const partitions=[],summary=[];
    for(const r of records){
        const points=use(r.id);
        for(const ratio of [10000,plans[r.id].ratio]){
            const segments=verify(points,r,ratio);
            const open=segments.filter(s=>s.status==='open').length;
            partitions.push(...segments);
            summary.push({id:r.id,ratio:ratio/10000,intervals:segments.length,open,
                coefficient_limit:'unrestricted',status:open?'open':'excluded'});
        }
    }
    check(summary.every(r=>r.open===0),'incomplete coverage');
    const example=jointExample(use(52),records.find(r=>r.id===52));
    check(Number(example.upper)>1.10 && Number(example.upper)<1.15,'joint example');
    const response=readTable(read('response_summary.csv'));
    const combined=summary.filter(s=>s.ratio>1).map(s=>{
        const flat=response.find(r=>r.id===s.id && r.uv===100);
        const upper=s.id===example.id?Number(example.upper):flat.upper;
        check(s.ratio<upper && upper<=flat.upper,'joint bounds');
        return {id:s.id,lower:s.ratio,upper:upper.toFixed(9),
            example:s.id===example.id?'filtered':'zero_coefficient'};
    });
    pending['response.svg']=figure(response,combined);
    pending['lag_joint.csv']=csv(combined);
    pending['lag_summary.csv']=csv(summary);
    pending['lag_partitions.csv']=csv(partitions);
    pending['lag_example.csv']=csv([example]);
    save(pending,write);
    console.log('Verified both coefficient signs and all retention factors in eight model checks.');
}
if(require.main===module)main(process.argv.slice(2));
