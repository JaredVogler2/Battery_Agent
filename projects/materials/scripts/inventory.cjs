// M01–M02. Conditional sodium and mass balances using two indexed abstracts.
'use strict';
const {check, result} = require('../../../tools/evidence.cjs')(__dirname);

const Na = 22.98977, faraday = 96485.33212;
const host = .67*Na + .1*6.94 + .37*55.845 + .53*54.938044 + 2*15.999;
const before=61, after=125, gain=after-before, extra=.32;
const added=extra*Na, budget=extra*faraday/3.6; // mAh per mole of oxide
const balance=[], ceilings=[];
for (const d of [0,added]) {
    const massMax = (budget-after*d)/gain;
    const hcMax = massMax-host;
    const hcMinThroughput = after*(massMax+d)/hcMax;
    const cathodeUse = (gain*host+after*d)/budget;
    check(hcMax>0 && cathodeUse<1, 'mass budget');
    check(Math.abs(hcMinThroughput*hcMax-before*massMax-budget)<1e-8, 'charge closure');
    balance.push({oxide_g_per_mol:host,added_Na_g_per_mol:added,counted_Na_g_per_mol:d,
        budget_mAh_per_mol:budget,max_baseline_g_per_mol:massMax,max_HC_g_per_mol:hcMax,
        min_HC_mAh_per_g:hcMinThroughput,cathode_only_fraction:cathodeUse});
    for (const limit of [300,350,400,500,750]) {
        const h = after*(host+d)/(limit-after);
        const required = gain*(host+h)+after*d;
        const beyond = Math.max(0,required-budget);
        check(Math.abs(h*limit-after*(host+h+d))<1e-8, 'HC closure');
        check((limit>=hcMinThroughput)===(beyond===0), 'boundary');
        const normalized = Math.max(0,gain-(budget-before*d)*(limit-after)/(limit*(host+d)));
        check(Math.abs(normalized-beyond/(host+h+d))<1e-9, 'normalized bound');
        ceilings.push({counted_Na_g_per_mol:d,HC_ceiling_mAh_per_g:limit,min_HC_g_per_mol:h,
            min_gain_mAh_per_mol:required,min_beyond_mAh_per_mol:beyond,min_fraction_beyond:beyond/required});
    }
}
const control=112, modified=130, retention=.951;
const core=[];
for (const f of [.85,.9,.95,1]) for (const v of [.95,1]) {
    const ratio0 = modified*f/control;
    const ratio120 = ratio0*retention*v;
    const needed = control/(modified*retention*v);
    check((ratio120>1)===(f>needed), 'core threshold');
    core.push({relative_core_fraction:f,relative_voltage_120:v,threshold_f_initial:control/modified,
        threshold_f_120:needed,ratio_initial:ratio0,ratio_120_vs_fresh:ratio120});
}
result('inventory.csv',balance);
result('throughput.csv',ceilings);
result('core_mass.csv',core);
console.log('Checked two mass conventions, ten throughput cases and eight core scenarios.');
