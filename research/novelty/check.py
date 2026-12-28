"""Independent repository review. Use --history in a clone with both branches."""
from argparse import ArgumentParser
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
CHECKS = ('charging_check.py', 'materials.py', 'ageing_audit.py', 'ageing_clock.py',
          'scheduling.py', 'ageing_station/test_station.py', 'ageing_station/station.py',
          'ageing_station/test_impact.py', 'ageing_station/impact.py',
          'ageing_station/impact_figure.py', 'ageing_station/repeats.py',
          'ageing_station/test_repeats.py', 'contact_check.py')


def replay(history=False):
    scripts = CHECKS + (('archive.py',) if history else ())
    for script in scripts:
        target = HERE / script
        print('Checking', script, flush=True)
        subprocess.run([sys.executable, '-B', str(target)], cwd=target.parent, check=True)
    print(f'Checked {len(scripts)} parts of the repository review.')


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--history', action='store_true')
    replay(parser.parse_args().history)
