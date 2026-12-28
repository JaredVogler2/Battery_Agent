"""Run all five studies from the stored tables or with optional source inputs."""
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
STUDIES = ('diagnosis/test_diagnosis.py','healing/test_healing.py',
           'multivalent/test_spinel.py','oxygen/test_balance.py','adaptive/test_adaptive.py')


def verify():
    for study in STUDIES:
        path = HERE/study
        print(f'Checking {study}',flush=True)
        subprocess.run([sys.executable,'-B',str(path),'-v'],cwd=path.parent,check=True,
                       env=dict(os.environ,OPENBLAS_NUM_THREADS='1'))
    print('Checked all five battery studies.')


if __name__=='__main__':
    verify()
