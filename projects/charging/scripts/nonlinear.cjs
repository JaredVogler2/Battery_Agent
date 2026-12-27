// C32–C34. Symmetric Butler–Volmer interface at a fixed zero-current slope.
// Dimensionless total charge, mean current and duration all equal one.
'use strict';
const {check, result, table} = require('../../../tools/evidence.cjs')(__dirname);

const geometries = {
    'spread_0.75': [[.5,.25],[.5,1.75]],
    minority: [[.01,.25],[.99,.9975/.99]]
};
const weighted = (g,fn) => g.reduce((s,p) => s+p.area*fn(p),0);
const equilibrium = g => 1/weighted(g,p => p.u);

function model(spec,theta) {
    const g=spec.map(([area,r]) => {
        // A(x) = integral of the inverse diffusion kernel from zero to x.
        // The short-time Poisson form avoids cancellation. Omitted images
        // have exp(-n^2/z) <= exp(-50 n^2), z=theta*x/r^2.
        function A(x) {
            const z=theta*x/(r*r);
            if(z<.02) return 6*Math.sqrt(theta*x/Math.PI)-3*theta*x/r;
            const v=Math.PI**2*z;
            let tail=0;
            for(let n=1;n*n*v<48;n++) tail+=Math.exp(-n*n*v)/(n*n);
            return r*(1-6*tail/Math.PI**2);
        }
        return {area,r,theta,A,u:A(1)};
    });
    check(g.length===2 && theta>0 && g.every(p=>p.r>0 && p.area>0 && p.u>0)
        && Math.abs(weighted(g,p=>p.r)-1)<1e-12 && Math.abs(weighted(g,()=>1)-1)<1e-12,
        'two-class geometry');
    return g;
}

// P is a trial surface cap. At the crossing for each class, the maximum
// saved charge per unit P is A(1-x). Use both deficit inequalities when
// the total input is bounded by L. No sign restriction on local currents.
function capacityFloor(g,kappa,b=Infinity,L=Infinity) {
    check(kappa>=0 && b>0 && L>=1,'kinetic parameters');
    if(kappa===0) return equilibrium(g);
    const uMin=Math.min(...g.map(p=>p.u));
    function capacity(P) {
        const t=P/(kappa*b);
        const coeff=Math.exp(t)/kappa;
        // On Y in [0,P+a asinh(L/b)] the difference of sinh terms is
        // convex in Y. At zero use the worst negative-branch derivative.
        // At the other endpoint use the secant over the full deficit P.
        const capped=L===Infinity ? Infinity : b===Infinity ? 1/kappa :
            Math.max(Math.cosh(t)/kappa,
                2*b/P*Math.sinh(t/2)*Math.cosh(Math.asinh(L/b)+t/2));
        return P*weighted(g,p=>{
            if(p.u===uMin) return uMin;
            let lo=0, hi=1;
            for(let n=0;n<52;n++) {
                const x=(lo+hi)/2;
                const loss=Math.min(t*p.A(x)+coeff*x,capped*x);
                if(p.A(1-x)-uMin>loss) lo=x;
                else hi=x;
            }
            return p.A(1-lo);
        });
    }
    let lo=equilibrium(g), hi=1/uMin;
    for(let n=0;n<52;n++) {
        const P=(lo+hi)/2;
        if(capacity(P)<1) lo=P;
        else hi=P;
    }
    return lo;
}

// For affine concentrations C_i=offset_i+slope_i*q_i the potential
// mismatch increases strictly with q_small. Expand the bracket if needed
// to admit signed redistribution, even though the tested CC cases are
// expected to have nonnegative local flux. Infinity gives the linear law.
function split(g,kappa,b,small,large) {
    const [s,l]=g;
    const polar=q => b===Infinity ? kappa*q : kappa*b*Math.asinh(q/b);
    const qLarge=q => (1-s.area*q)/l.area;
    const potential=(m,q)=>m.offset+m.slope*q+polar(q);
    const residual=q=>potential(small,q)-potential(large,qLarge(q));
    let lo=0, hi=1/s.area;
    while(residual(lo)>0) lo-=hi-lo;
    while(residual(hi)<0) hi+=hi-lo;
    for(let i=0;i<54;i++) {
        const q=(lo+hi)/2;
        if(residual(q)<0) lo=q;
        else hi=q;
    }
    const qs=(lo+hi)/2, ql=qLarge(qs);
    const ys=potential(small,qs), yl=potential(large,ql);
    check(Math.abs(s.area*qs+l.area*ql-1)<1e-12 && Math.abs(ys-yl)<1e-10,'interface balance');
    return {flux:[qs,ql], y:Math.max(ys,yl), error:Math.abs(ys-yl)};
}

// Constant potential p makes the surfaces nondecreasing. Chebyshev and
// Jensen give Q_i/u_i + a asinh(Q_i/b) >= p. Choose p so that the two
// inverse lower estimates have area-weighted sum one. This upper bound
// on the achievable peak does not impose a ceiling on total current.
function constantUpper(g,kappa,b) {
    const [s,l]=g.map(p=>({offset:0,slope:1/p.u}));
    return split(g,kappa,b,s,l).y;
}

// Backward Euler on spherical shells, Neumann load per unit local flux.
// The last face is half a grid spacing beyond the last shell centre.
function solve(g,N,steps,kappa,b=Infinity) {
    const dr=1/N, last=N-1;
    const vol=Array.from({length:N},(_,j)=>((j+1)**3-j**3)*dr**3/3);
    function setup({r,theta}) {
        const lower=[],diag=[],upper=[];
        for(let j=0;j<N;j++) {
            const f=theta/(r*r*steps*vol[j]*dr);
            lower[j]=-f*(j*dr)**2;
            upper[j]=j===last ? 0 : -f*((j+1)*dr)**2;
            diag[j]=1-lower[j]-upper[j];
            if(j>0) {
                lower[j]/=diag[j-1];
                diag[j]-=lower[j]*upper[j-1];
            }
        }
        function advance(v) {
            for(let j=1;j<N;j++) v[j]-=lower[j]*v[j-1];
            v[last]/=diag[last];
            for(let j=last-1;j>=0;j--) v[j]=(v[j]-upper[j]*v[j+1])/diag[j];
        }
        const state=new Float64Array(N), gain=new Float64Array(N);
        gain[last]=1/(3*r*steps*vol[last]);
        advance(gain);
        const wall=dr*r/(6*theta);
        return {state,gain,advance,wall,slope:gain[last]+wall,offset:0,charge:0};
    }
    const modes=g.map(setup);
    let peak=0, minFlux=Infinity, couplingError=0;
    for(let n=0;n<steps;n++) {
        for(const m of modes) {
            m.advance(m.state);
            m.offset=m.state[last];
        }
        const {flux,error}=split(g,kappa,b,modes[0],modes[1]);
        couplingError=Math.max(couplingError,error);
        for(let i=0;i<2;i++) {
            const m=modes[i], q=flux[i];
            for(let j=0;j<N;j++) m.state[j]+=q*m.gain[j];
            const surface=m.state[last]+q*m.wall;
            check(surface>=-1e-10,'surface sign');
            peak=Math.max(peak,surface);
            minFlux=Math.min(minFlux,q);
            m.charge+=q/steps;
        }
    }
    let total=0, inventoryError=0;
    for(let i=0;i<2;i++) {
        const m=modes[i], p=g[i];
        const mass=3*p.r*vol.reduce((s,v,j)=>s+v*m.state[j],0);
        inventoryError=Math.max(inventoryError,Math.abs(m.charge-mass));
        total+=p.area*mass;
    }
    inventoryError=Math.max(inventoryError,Math.abs(total-1));
    check(inventoryError<1e-8,'class or total mass');
    return {peak,minFlux,smallShare:g[0].area*modes[0].charge,inventoryError,couplingError};
}

function main() {
    const refs=table('population_kinetics.csv',['theta','name','kappa','lower','cc_peak']);
    // A single affine step with one class starting higher must admit
    // redistribution. This exercises the signed branch outside the CC grid.
    const equal=model([[.5,1],[.5,1]],.1);
    const signed=split(equal,1,.1,{offset:1,slope:.1},{offset:0,slope:.1});
    check(signed.flux[0]<0 && signed.flux[1]>2,'signed current split');
    check(Math.abs(capacityFloor(equal,1,.1,2)-equilibrium(equal))<1e-12,
        'identical class limit');
    const records=[];
    for(const theta of [.1,.3,1]) for(const [name,spec] of Object.entries(geometries)) {
        const g=model(spec,theta), eq=equilibrium(g);
        for(const kappa of [.1,1,10]) {
            const linear=capacityFloor(g,kappa), linearCC=solve(g,128,4096,kappa).peak;
            const ref=refs.find(r=>+r.theta===theta && r.name===name && +r.kappa===kappa);
            check(ref && Math.abs(linear-ref.lower)<1e-8 && Math.abs(linearCC-ref.cc_peak)<1e-8,
                'C31 linear reference');
            for(const b of [.1,1,10,1e6]) {
                const free=capacityFloor(g,kappa,b), capped=capacityFloor(g,kappa,b,2);
                const upper=constantUpper(g,kappa,b);
                const coarse=solve(g,64,1024,kappa,b), fine=solve(g,128,4096,kappa,b);
                const change=Math.abs(coarse.peak-fine.peak);
                check(eq<=free+1e-10 && free<=capped+1e-10 && capped<=linear+1e-10 &&
                    free<=upper+1e-10,'analytical order');
                check(change<.005 && fine.peak+change>=capped,'CC refinement and floor');
                if(b===1e6) check(Math.abs(fine.peak-linearCC)<1e-8 && linear-free<2e-5,
                    'large-scale linear limit');
                records.push({theta,name,kappa,b,a:kappa*b,equilibrium:eq,linear_floor:linear,
                    free_floor:free,ceiling_floor:capped,constant_y_upper:upper,linear_cc:linearCC,
                    cc_coarse:coarse.peak,cc_peak:fine.peak,change,min_local_flux:fine.minFlux,
                    small_charge_share:fine.smallShare,
                    // Keep numerical residuals below the CSV roundoff threshold.
                    inventory_error:fine.inventoryError.toExponential(2),
                    coupling_error:fine.couplingError.toExponential(2)});
            }
        }
    }
    const minority=model(geometries.minority,.1);
    check(constantUpper(minority,10,.04)<2.9 && capacityFloor(minority,10)>2.96,
        'constant-potential counterexample');
    result('nonlinear.csv',records);
    console.log('Checked '+records.length+' nonlinear cases at two resolutions and the C31 linear limit.');
}

module.exports={geometries,model,capacityFloor,constantUpper,solve};
if(require.main===module) main();
