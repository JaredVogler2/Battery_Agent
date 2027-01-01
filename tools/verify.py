"""Offline consistency checks. Use --all for Node.js and SciPy analyses."""
import argparse
import csv
import os
from pathlib import Path
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--all', action='store_true', help='include offline Node.js and SciPy checks')
args = parser.parse_args()
root=Path(__file__).resolve().parents[1]
for project in sorted((root/'projects').iterdir()):
    scripts=project/'scripts'
    # Python 3.12 exits with status 5 for a Node-only directory.
    if scripts.is_dir() and any(scripts.rglob('test*.py')):
        subprocess.run([sys.executable,'-m','unittest','discover','-s',str(scripts)],check=True,cwd=project)
materials = root/'projects/materials'
subprocess.run([sys.executable,'-m','unittest','discover','-s',str(materials/'tests')],check=True,cwd=materials)
with (root/'research/claims.csv').open() as file:
    claims=list(csv.DictReader(file))
if len({r['id'] for r in claims})!=len(claims):
    raise ValueError('duplicate claim')
for row in claims:
    path=(root/row['evidence']).resolve()
    if not all(row.values()) or not path.is_relative_to(root) or not path.is_file():
        raise ValueError(row)
for page in root.rglob('*.md'):
    for href in re.findall(r'\]\(([^)]+)\)',page.read_text()):
        target=href.split('#')[0]
        if target and '://' not in target and not (page.parent/target).exists():
            raise ValueError((page,href))
paper=root/'manuscripts/archive-audit'
calendar=root/'manuscripts/calendar-checks'
ageing=root/'projects/ageing'
energy=root/'manuscripts/energy-transfer'
pulse=root/'manuscripts/intermittent-energy'
chemistry=root/'manuscripts/chemistry-transfer'
rest=root/'manuscripts/rest-information'
capacity=root/'manuscripts/capacity-energy'
transfer=root/'manuscripts/window-transfer'
rates=root/'manuscripts/rate-visits'
shared=root/'manuscripts/shared-windows'
sodium=root/'manuscripts/sodium-rates'
figures=[(sodium/'figure.py',sodium/'sodium-gaps.svg'),
         (shared/'figure.py',shared/'thresholds.svg'),
         (rates/'figure.py',rates/'rate-gaps.svg'),
         (transfer/'figure.py',transfer/'crossings.svg'),
         (capacity/'figure.py',capacity/'windows.svg'),
         (rest/'figure.py',rest/'timing.svg'),
         (chemistry/'figure.py',chemistry/'plateau.svg'),
         (pulse/'figure.py',pulse/'errors.svg'),
         (energy/'figure.py',energy/'visits.svg'),(paper/'figure.py',paper/'overlap.svg'),(paper/'errors.py',paper/'errors.svg'),
         (calendar/'figure.py',calendar/'calendar.svg'),
         (ageing/'scripts/voltage_figure.py',ageing/'results/voltage.svg')]
for script,svg in figures:
    before=svg.read_bytes()
    subprocess.run([sys.executable,str(script)],check=True)
    ET.parse(svg)
    if svg.read_bytes()!=before:
        raise ValueError(f'updated stale figure {svg}, review before release')
print(f"Checked {len(claims)} claim records, relative Markdown paths and {len(figures)} figures.")

if args.all:
    subprocess.run([sys.executable,'-B',str(root/'projects/frontiers/verify.py')],check=True,cwd=root)
    subprocess.run([sys.executable,'-B',str(root/'projects/frontiers/flow-inventory/lp_check.py')],
                   check=True,cwd=root,env=dict(os.environ,OPENBLAS_NUM_THREADS='1'))
    subprocess.run([sys.executable,'-B',str(root/'projects/frontiers/flow-inventory/check_sheet.py')],
                   check=True,cwd=root)
    subprocess.run([sys.executable,'-B',str(root/'research/novelty/check.py')],check=True,cwd=root)
    particle=root/'manuscripts/particle-resistance'
    for script in ('windows.py','test_windows.py'):
        subprocess.run([sys.executable,'-B',str(particle/script)],check=True,cwd=particle)
    recovery=root/'manuscripts/recovery-scheduling'
    subprocess.run([sys.executable,'-B',str(recovery/'reproduce.py'),'--tests'],check=True,cwd=root)
    cold=root/'manuscripts/cold-electrolyte'
    subprocess.run([sys.executable,'-B',str(cold/'reproduce.py'),'--tests','--fits'],check=True,cwd=root)
    subprocess.run([sys.executable,'-B','-S',str(cold/'bundle.py'),'--check'],check=True,cwd=root)
    wash=root/'manuscripts/tungsten-balance'
    subprocess.run([sys.executable,'-B',str(wash/'reproduce.py'),'--tests'],check=True,cwd=root)
    tungsten=root/'projects/frontiers/oxygen/validation/redox/tungsten'
    # Frontiers runs both tungsten unittest suites. Check their reference tables here.
    for script in ('review/periodic.py','review/quartet.py'):
        subprocess.run([sys.executable,'-B',str(tungsten/script)],check=True,cwd=tungsten)
    contact=root/'manuscripts/contact-band/dispersion'
    for script in ('test_envelope.py','audit/sturm.py','audit/checks.py'):
        subprocess.run([sys.executable,'-B',str(contact/script)],check=True,cwd=contact)
    # Only explicit offline entry points. Helpers and raw fetchers are excluded.
    suites = {
        'ageing': 'history',
        'charging': (
            'transport relaxation particles aged recovery ambiguity timing_bounds timing '
            'compatibility calibration history_sign temperature response lag resistance '
            'certificate sphere sphere_proof sphere_pde population diffusivity nonlinear'
        ),
        'stationary': 'auxiliary measurement',
        'materials': 'inventory',
    }
    count = 0
    for project, entries in suites.items():
        for name in entries.split():
            script = root / 'projects' / project / 'scripts' / f'{name}.cjs'
            subprocess.run(['node', str(script)], check=True, cwd=root)
            count += 1
    print(f'Checked {count} Node.js analyses.')
    for name in ('check_rate_lp','shared_rate','visit_influence','check_projection','rate_coefficient'):
        subprocess.run([sys.executable,str(ageing/'scripts'/f'{name}.py')],check=True,cwd=root,
                       env=dict(os.environ,OPENBLAS_NUM_THREADS='1'))
    for name in ('scripts/check_interface.py','scripts/check_nonlinear.py',
                 'scripts/quantiles.py','tests/test_quantiles.py',
                 'scripts/area_moment.py','tests/test_area_moment.py',
                 'scripts/powder_curve.py','tests/test_powder_curve.py',
                 'tests/test_channel_order.py','tests/test_diffusivity_order.py',
                 'tests/test_diffusivity_bins.py','tests/test_path_spread.py',
                 'tests/test_size_moments.py','tests/test_uptake_timing.py','tests/test_uptake_amplitude.py',
                 'tests/test_uptake_horizon.py','tests/test_uptake_delay.py',
                 'tests/test_uptake_onset.py','tests/test_uptake_five.py',
                 'tests/test_uptake_ramp.py','tests/test_channel_design.py',
                 'tests/test_facet_capacity.py','tests/test_size_response.py',
                 'tests/test_rate_scaling.py','tests/test_particle_kinetics.py',
                 'tests/test_optical_relaxation.py','tests/test_optical_depth.py',
                 'tests/test_optical_controls.py','tests/test_contact_phase.py',
                 'tests/test_contact_matching.py','tests/test_contact_storage.py',
                 'tests/test_contact_diffusion.py','tests/test_contact_provenance.py',
                 'tests/test_impedance_pulses.py','tests/test_impedance_extrapolation.py',
                 'tests/test_pulse_kinetics.py','tests/test_pulse_history.py','tests/test_rest_forecast.py',
                 'tests/test_contact_band.py'):
        script = root / 'projects/charging' / name
        subprocess.run([sys.executable, str(script)], check=True, cwd=root,
                       env=dict(os.environ,OPENBLAS_NUM_THREADS='1'))
    ET.parse(root / 'projects/charging/results/peak_comparisons.svg')
