// C15 and exploratory C16. Fixed-grid comparisons only.
'use strict';
const {check,csv}=require('./particles.cjs');
const {candidate,certify}=require('./timing_bounds.cjs');
const {inspect,search,certifyFit,loadRows,files}=require('./compatibility.cjs');
const settings=[[200,100],[302,100],[400,100],[464,52],[400,140],[400,284],[270,284]];
const minute=i=>i===0?0:10+2*i;
function generate(rows){
    const fixed=settings.flatMap(([cap,uv])=>Array.from({length:25},(_,i)=>candidate(minute(i)/2,uv,cap)));
    return {fixed,april:search(inspect(rows[203]),464),january:search(inspect(rows[167]),270)};
}
function bounds({fixed}){
    check(fixed.length===settings.length*25,'grid size');
    return fixed.map((c,i)=>{
        const [cap,uv]=settings[Math.floor(i/25)];
        check((c.amplitude??200)===cap && c.uv===uv && c.minute===minute(i%25),'grid identity');
        const {lower_mV,upper_mV,decision,width_mV}=certify(c);
        check(width_mV<.000001 && decision!=='unresolved','bound width');
        return {cap,uv,minute:c.minute,lower_mV:lower_mV.toFixed(12),upper_mV:upper_mV.toFixed(12),decision};
    });
}
function joint(rows,records,evidence,grid){
    // Each lower bound on fit tolerance is checked independently of the
    // C14 summary. Only the indicated historical records enter this proof.
    function floor(id,cap,fit){
        const model=fit??records[id].find(c=>c.cap===cap);
        check(model.cap===cap,'fit budget');
        return certifyFit(inspect(rows[id]),model).lower;
    }
    const shape203=floor(203,0),shape52=floor(52,0);
    const above400=floor(203,400),above464=floor(203,464,evidence.april);
    const above270=floor(167,270,evidence.january);
    function band(scope,shape_id,shape,cap_id,required,cap,uv,ceiling,claim){
        const set=grid.filter(r=>r.cap===cap && r.uv===uv);
        const worst=set.reduce((p,q)=>Number(p.lower_mV)<Number(q.lower_mV)?p:q);
        check(set.length===25 && shape>uv/1000 && required>ceiling &&
              Number(worst.lower_mV)>claim,'insufficient evidence for '+scope);
        return {scope,shape_id,shape_cap:scope==='single_high'?464:'free',shape_floor:shape,cap_id,cap_floor:required,cap,uv,ceiling,
            minute:worst.minute,lower_mV:worst.lower_mV,claim};
    }
    // If tolerance exceeds the claim, two constants suffice. The second
    // single-record band uses the first band's ceiling as its lower endpoint.
    const first=band('single_low',203,shape203,203,above464,464,52,.14,1.01);
    const second=band('single_high',203,above464,203,above400,400,140,1.01,1.01);
    check(first.ceiling===second.uv/1000 && first.claim===second.ceiling,'band coverage');
    return [first,second,
        band('combined',52,shape52,203,above400,400,284,1.38,1.38),
        band('January',52,shape52,167,above270,270,284,1.07,1.07)];
}
function main(args){
    const write=args.at(-1)==='--write';
    if(write)args.pop();
    check(!args.length || (args.length===1 && args[0]==='--search'),
        'usage: node calibration.cjs [--search] [--write]');
    const {read,save}=files(),pending={};
    const rows=loadRows(read),records=JSON.parse(read('compatibility_evidence.json'));
    const name='calibration_evidence.json';
    const evidence=args.length?generate(rows):JSON.parse(read(name));
    if(args.length)pending[name]=JSON.stringify(evidence)+'\n';
    const grid=bounds(evidence),proof=joint(rows,records,evidence,grid);
    const crossings=settings.slice(0,3).map(([cap,uv])=>
        grid.find(g=>g.cap===cap && g.uv===uv && g.decision==='within')?.minute??0);
    check(crossings.join(',')==='58,58,0','crossings changed');
    pending['calibration_limits.csv']=csv(grid);
    pending['calibration_joint.csv']=csv(proof);
    save(pending,write);
    console.log('Verified 175 schedule bounds and three incompatibility results for common model parameters.');
}
if(require.main===module)main(process.argv.slice(2));
