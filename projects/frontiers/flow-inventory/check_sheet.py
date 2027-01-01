"""Check the exact JS embedded in assay.html against Python (requires Node.js)."""
import argparse
import json
from math import isclose
from random import Random
import shutil
import subprocess

from assay import HERE, bounds, examples

SHEET = HERE/'assay.html'


def check_js():
    js = SHEET.read_text().split('<script id="model">')[1].split('</script>')[0]
    js += """
const cases = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));
process.stdout.write(JSON.stringify(cases.map(row => bounds(...row))));
"""
    inputs = [[row[k] for k in ('volume','working','counter','error_working','error_counter')]
              for row in examples()]
    rng = Random(137)
    for v in (52.5, 55):
        for _ in range(500):
            inputs.append([v, rng.uniform(0,100), rng.uniform(0,100),
                           rng.uniform(0,5), rng.uniform(0,5)])
    proc = subprocess.run(['node', '-e', js], text=True, check=True,
                          input=json.dumps(inputs), capture_output=True)
    for args, got in zip(inputs, json.loads(proc.stdout), strict=True):
        expected = bounds(*args)
        if expected.keys() != got.keys():
            raise ValueError((args, got, expected))
        for key, value in expected.items():
            if isinstance(value, float) and isclose(value, got[key], abs_tol=1e-9, rel_tol=0):
                continue
            if value != got[key]:
                raise ValueError((args, key, value, got[key]))
    print('JS and Python agree for', len(inputs), 'assay combinations')


def check_browser():
    """Optional offline rendering with Playwright and Chromium."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=shutil.which('chromium'), headless=True)
        page = browser.new_page(offline=True)
        errors = []
        page.on('pageerror', lambda err: errors.append(str(err)))
        page.set_content(SHEET.read_text())
        for size in (320, 380, 768, 812, 1024, 1450):
            page.set_viewport_size({'width': size, 'height': 900})
            for name, status in [('Wider error', 'open'), ('Open', 'open'),
                                 ('Conflict', 'inconsistent'), ('Paired limit', 'excluded')]:
                page.get_by_text(name, exact=True).click()
                if (page.locator('#panel').get_attribute('data-state') != status or
                        page.evaluate('document.documentElement.scrollWidth') > size):
                    raise ValueError((size, name))
        if page.locator('#bound').inner_text() != '99.56':
            raise ValueError('Unexpected initial exclusion')
        page.locator('#volume').select_option('52.5')
        if page.locator('#bound').inner_text() != '98.89':
            raise ValueError('Volume selector')
        for invalid in ('', '101', '-1'):
            page.locator('#counter').fill(invalid)
            if page.locator('#panel').get_attribute('data-state') != 'invalid':
                raise ValueError('Invalid reading accepted')
        if errors:
            raise ValueError(errors)
        browser.close()
    print('Offline browser controls, validation and widths passed')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--browser', action='store_true')
    check_js()
    if ap.parse_args().browser:
        check_browser()
