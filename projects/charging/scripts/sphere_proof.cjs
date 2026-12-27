// C25 and C27. Integer verification independent of floating spectral sums.
'use strict';
const {check, result} = require('../../../tools/evidence.cjs')(__dirname);

const U=10n**24n, ceil=(x,y)=>(x+y-1n)/y;
const abs=x=>x<0n?-x:x;
const sq=x=>x*x;
// Upper and lower bounds for exp(-x), with x encoded at scale U.
function exponential(x,upper) {
    const n=1n<<40n;
    check(x>=0n && x<n*U,'exponential domain');
    let y=upper ? ceil(U*U*n,U*n+x) : U-ceil(x,n);
    for(let j=0;j<40;j++) y=upper?ceil(y*y,U):y*y/U;
    return y;
}
const piL=3141592653589793238462643n, piH=piL+1n;
const roots=[4493409457n,7725251836n,10904121659n,14066193912n];
// Sign of sin(x)-x cos(x). Sum the terms through x^101 over a
// common denominator 101! d^101. Bound both Taylor errors together.
function signAt(p,d) {
    let fac=1n, v=0n;
    for(let j=1n;j<=101n;j++) fac*=j;
    let term=1n;
    for(let j=1n;j<=101n;j++) {
        term*=j;
        if(j%2n===1n) v+=(j%4n===1n?1n:-1n)*(1n-j)*p**j*d**(101n-j)*(fac/term);
    }
    // Error <= x^102/102! + x*x^101/101! < 2 x^102/101!.
    check(abs(v)*d>2n*p**102n,'Taylor uncertainty');
    return v>0n?1:-1;
}
for(const [i,r] of roots.entries()) {
    const n=BigInt(i+1), d=10n**9n;
    check(n*piH*d<r*U && (r+1n)*2n*U<(2n*n+1n)*piL*d,'root branch');
    check(signAt(r,d)===(i%2?-1:1) && signAt(r,d)===-signAt(r+1n,d),'root sign');
}
// Terms subtracted from the long-time limits decrease with eigenvalue.
// For a lower total, subtract an upper bound for all omitted terms.
function spectrum(theta,upper) {
    let S=3n*theta+U/5n, B=upper?ceil(U*U,3n*theta):U*U/(3n*theta), W=0n;
    for(const [i,lo] of roots.entries()) {
        const n=BigInt(i+1);
        const a=sq(upper?lo+1n:lo)*10n**6n;
        const b=upper?ceil(sq(n*piH),U):sq(n*piL)/U;
        const e=k=>exponential(upper?ceil(k*theta,U):k*theta/U,!upper);
        const f=e(a), g=e(b);
        S-=upper?2n*f*U/a:ceil(2n*f*U,a);
        B-=upper?2n*g*U*U/(b*theta):ceil(2n*g*U*U,b*theta);
        if(upper) W+=2n*g;
    }
    if(!upper) {
        const tail=exponential(25n*piL*piL*theta/(U*U),true);
        S-=ceil(tail,5n);
        B-=ceil(tail*U,3n*theta);
    }
    return {S,B,Wlower:W};
}

// Upper S at the right endpoint, upper B at the left. Their product
// need not be assumed monotone. Beyond stop use conservation.
function certify(cap,start,stop,base) {
    const scale=10n**15n;
    let count=0, peak=0n;
    for(let l=start;l<stop;) {
        const step=(l-base)/100n;
        check(step>0n,'interval');
        const u=l+step<stop?l+step:stop;
        const area=spectrum(u*scale,true).S*spectrum(l*scale,true).B;
        check(area*cap<10n*U*U,'uncertified interval');
        if (peak<area) peak=area;
        count++;
        l=u;
    }
    const end=3n*stop*scale;
    check(end*10n>=cap*(end+U/5n),'inventory tail');
    return {peak_cap:Number(cap)/10,from_theta:Number(start)/1e9,to_theta:Number(stop)/1e9,
        intervals:count,interval_floor_1e11:String(10n**11n*U*U/peak)};
}
const proofs=[certify(8n,100500000n,267000000n,100460000n),
    certify(9n,589310000n,600000000n,589306000n)];
result('sphere_proofs.csv',proofs);

// Separate near-threshold loss proof, theta=h*100=0.1 and cap 0.8.
const l=spectrum(U/10n,false), u=spectrum(U/10n,true);
check(l.S>48676168n*U/10n**8n && u.S<48676169n*U/10n**8n,'S');
check(l.B>256826245n*U/10n**8n && u.B<256826247n*U/10n**8n,'B');
check(u.Wlower>784286n*U/10n**6n,'W');
check(4n*l.S*l.B>5n*U*U && 4n*u.S*u.B<5n*U*(U+1055n*U/10n**7n),'slack');
const A=1784124n*U/10n**6n, plus=A+U/10n**6n;
check(A*A*piH<10n*U**3n && plus*plus*piL>10n*U**3n,'A');
const small=316227n*U/10n**7n, large=10004998n*U/10n**7n, unit=U/10n**7n;
check(small**2n<U*U/1000n && (small+unit)**2n>U*U/1000n,'sqrt h');
check(large**2n<1001n*U*U/1000n && (large+unit)**2n>1001n*U*U/1000n,'sqrt 1+h');
const muL=19377n*U/10000n, muH=muL+U/10000n;
check(muL<2n*(large-small-unit) && muH>2n*(large+unit-small),'mean');
check(31622n**2n<1000n*1000n**2n && 31638n**2n<1001n*1000n**2n,'sqrt arguments');
check(exponential(41472n*U/10000n,false)*63260n>1000n*U,'asinh');
check(exponential(690876n*U/100000n,true)*1001n<U,'log');
const slack=1055n*U/10n**7n;
const v=690876n*U/100000n-muL**2n/U;
const integral=2n*A*41472n/10000n-muH;
const gain=4n*l.S*integral/(5n*U)-slack-ceil(slack*plus*1000n,u.Wlower)-muH;
check(gain>0n && 1000n*gain**2n>2539n*v*U,'H > 3.539');
check(2539n*5n>2115n*6n,'J > 3.115');

// Limit the peak-to-mean current ratio. On the early window t<=0.032^2,
// S(t) <= 3 theta t + 2 A theta sqrt(t). Test L=33.
const r=32n*U/1000n, b=r*r/U, Plo=4n*l.S/5n;
const area=ceil(3n*b*b,20n*U)+ceil(4n*plus*b*r,30n*U*U);
check(u.Wlower*(Plo*b/U-33n*area)>slack*U,'L=33 exclusion');
// At L=35, S(t) >= 2 A theta sqrt(t) makes the deficit vanish by .001.
// Bound W(.999) with four terms and a geometric tail of ratio below 1/2.
const z=piL*piL*999n/(10000n*U);
check(2n*exponential(z,true)<U,'tail ratio');
let Wmax=4n*exponential(25n*z,true);
for(let n=1n;n<=4n;n++) Wmax+=2n*exponential(n*n*z,true);
const Phi=ceil(4n*u.S,5n);
check(Phi*Phi*1000n<49n*A*A,'early window');
check(Wmax*Phi<3000n*(Plo*l.B-U*U),'L=35 feasibility');
// Upper comparison for H without a current ceiling. Use a short linear
// ramp in surface concentration as an analytical test function.
const eps=67n*U/100000n, c=999n*U/1000n;
check(Phi*Wmax*eps<2n*U*(Plo*l.B-U*U),'ramp mass');
const ex=exponential(10n*U,true);
check(2n*plus*ex<(U-c)*(U-ex),'Poisson remainder');
check(4n*exponential(8695n*U/1000n,true)<eps,'log 4/eps');
check(c*c<U*(U-eps) && eps*eps<2n*U*U/1000000n,'rounding');
const bound=plus**2n*(10195001n*U/1000000n)-4n*A*c*c+U**3n;
check(Phi**2n*bound<4n*U**5n,'ramp comparison');
console.log('Verified '+proofs.map(p=>p.intervals).join(' + ')+' intervals and the near-limit loss floor.');
