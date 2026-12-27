// Finite-volume cross-check. Independent of eigenvalues and convolution.
'use strict';
const {check, result, table} = require('../../../tools/evidence.cjs')(__dirname);

const summary=table('sphere_summary.csv',['theta','S','B','infimum']);
function sphere(theta,N,steps) {
    const h=1/N, dt=1/steps;
    const volumes=Array.from({length:N},(_,i)=>((i+1)**3-i**3)*h**3/3);
    // Cell-centred shells. Multiply the radial PDE by r^2 and integrate.
    function factor(dirichlet) {
        const lower=[],diag=[],upper=[];
        for(let i=0;i<N;i++) {
            const left=(i*h)**2/h;
            const right=i<N-1?((i+1)*h)**2/h:dirichlet?2/h:0;
            const f=theta*dt/volumes[i];
            lower[i]=-f*left;
            upper[i]=i<N-1?-f*right:0;
            diag[i]=1+f*(left+right);
        }
        for(let i=1;i<N;i++) {
            lower[i]/=diag[i-1];
            diag[i]-=lower[i]*upper[i-1];
        }
        const scale=theta*dt/volumes[N-1]*(dirichlet?2/h:1);
        return (u,rhs)=>{
            u[N-1]+=scale*rhs;
            for(let i=1;i<N;i++) u[i]-=lower[i]*u[i-1];
            u[N-1]/=diag[N-1];
            for(let i=N-2;i>=0;i--) u[i]=(u[i]-upper[i]*u[i+1])/diag[i];
        };
    }
    const flux=factor(false), surface=factor(true);
    const u=new Float64Array(N),v=new Float64Array(N);
    for(let j=0;j<steps;j++) {
        flux(u,1);
        surface(v,1);
    }
    const mass=x=>volumes.reduce((s,a,i)=>s+a*x[i],0);
    check(Math.abs(mass(u)/theta-1)<1e-8,'finite-volume conservation');
    const S=u[N-1]+h/2, B=mass(v)/theta;
    return {S,B,M:1/(S*B),conservation_error:Math.abs(mass(u)/theta-1)};
}
const convergence=[];
for(const theta of [.01,.1,.3]) {
    const ref=summary.find(r=>+r.theta===theta);
    let prior=Infinity, priorS=Infinity, priorB=Infinity;
    for(const N of [32,64,128,256]) {
        const steps=N*N/4;
        const {S,B,M,conservation_error}=sphere(theta,N,steps);
        const err=Math.abs(M-ref.infimum);
        const es=Math.abs(S/ref.S-1), eb=Math.abs(B/ref.B-1);
        check(es<priorS && eb<priorB && err<prior && (N!==256 ||
            (err<.00001 && Math.max(es,eb)<.0001)), 'PDE refinement');
        if(theta===.1) check((M>.8)===(N<=64),'coarse resolution reversal');
        priorS=es;
        priorB=eb;
        prior=err;
        convergence.push({theta,N,steps,S,B,M,S_error:S-ref.S,B_error:B-ref.B,
            peak_error:M-ref.infimum,conservation_error});
    }
}
// Separate spatial and temporal effects near the 20% threshold.
const resolution=[];
const target=summary.find(r=>+r.theta===.1);
for(const [N,steps] of [[32,16384],[64,16384],[128,16384],[256,256],[256,1024],[256,4096]]) {
    const {S,B,M}=sphere(.1,N,steps);
    check((M>.8)===(steps<=1024),'temporal resolution sign');
    resolution.push({N,steps,S,B,M,peak_error:M-target.infimum,below_cap:M<.8?'yes':'no'});
}
result('sphere_pde.csv',convergence);
result('sphere_resolution.csv',resolution);
console.log('Checked twelve radial PDE discretizations and six separate refinements.');
