"""Render numbered vector figures and the plotted values from the verified inputs."""
from pathlib import Path
import sys
import csv
import os

os.environ.setdefault('SOURCE_DATE_EPOCH', '1798675200')
import numpy as np
import matplotlib as mpl
mpl.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D

from windows import HERE, Q, cases

sys.path.insert(0, str(HERE.parents[1]/'projects/charging/scripts'))
from contact_matching import CASES, matching
from contact_band import amplitudes
from contact_storage import TRIALS

OUT = HERE/'figures'
INK, GREY, BLUE, RED, GREEN = '#142934', '#475965', '#0A5EA0', '#A94509', '#097065'
mpl.rcParams.update({
    'font.size': 9, 'axes.labelsize': 9, 'axes.titlesize': 9.5, 'axes.titleweight': 'bold',
    'font.family': 'DejaVu Sans', 'text.color': INK, 'axes.labelcolor': INK,
    'xtick.color': GREY, 'ytick.color': GREY, 'xtick.labelsize': 8.5, 'ytick.labelsize': 8.5,
    'axes.edgecolor': GREY, 'axes.spines.top': False, 'axes.spines.right': False,
    'pdf.fonttype': 42, 'ps.fonttype': 42, 'axes.linewidth': .75, 'axes.axisbelow': True,
    'xtick.direction':'out', 'ytick.direction':'out', 'axes.titlepad': 9, 'legend.fontsize': 8.5,
})
X, R, GX, GY, POLES = CASES['two']
X, R, GX, GY = map(Q, (X, R, GX, GY))
DELTA = X*(20-R)/19
LOW, HIGH = matching([Q('.2'), Q('.4')], list(map(Q, POLES.split())), DELTA)
curves = [(int(r), float(rx), [(float(t), float(m)) for t, m in modes])
          for r, rx, modes in [(5, X, LOW), (20, X-DELTA, HIGH)]]


def charge(f, circuit, weak):
    r, rx, modes = circuit
    s = 1j*f
    return float(GY if weak else GX)/(1+s*rx*(r if weak else 1)+sum(w*s/(t+s) for t,w in modes))


def axes(a):
    a.grid(axis='y', linewidth=.55, color='#d2dce0')
    a.set_xscale('log')
    a.set_xlim(.008, 12)
    a.set_xticks([.01, .1, 1, 10], ['0.01', '0.1', '1', '10'])
    a.set_xlabel('Frequency (Hz)')


def save(fig, name):
    fig.savefig(OUT/f'{name}.pdf', metadata={'Creator':'Matplotlib', 'Author':''})
    plt.close(fig)


def comparison():
    f, ax, ay = np.array(amplitudes(), float).T
    grid = np.geomspace(.01, 10, 401)
    fig, panels = plt.subplots(2, 2, figsize=(6.48, 4.65),
                               gridspec_kw={'height_ratios':[1.3, 1]})
    fig.subplots_adjust(left=.104, right=.98, top=.83, bottom=.116, hspace=.46, wspace=.24)
    handles = [Line2D([], [], marker='o', ls='', color=INK, markersize=4.5),
               Line2D([], [], color=BLUE, lw=2), Line2D([], [], color=RED, lw=1.8, ls='--')]
    fig.legend(handles, ['Published amplitude', 'Fivefold model', 'Twentyfold model'],
               ncol=3, frameon=False, loc='upper center', bbox_to_anchor=(.54, 1))
    records = []
    for j, (obs, title) in enumerate([(ax, 'Enhanced contact'), (ay, 'Weak contact')]):
        top, bot = panels[:, j]
        for a in [top, bot]:
            axes(a)
        top.set_title('ab'[j]+'   '+title, loc='left')
        top.set_xlabel('')
        top.set_ylim(-.055, 1.115)
        top.set_yticks([0, .25, .50, .75, 1])
        top.errorbar(f, obs, yerr=[np.minimum(obs, .05), np.full_like(obs, .05)], fmt='o', ms=3.2, capsize=2.2, color=INK, elinewidth=.9,
                     mec='white', mew=.55, ecolor=GREY, zorder=4)
        for circuit, c, style in zip(curves, [BLUE, RED], ['-', '--']):
            top.plot(grid, abs(charge(grid, circuit, j)), c=c, lw=1.75, ls=style)
        bot.set_title('cd'[j]+'   Predicted lag difference', loc='left')
        def gap(fs):
            return np.angle(charge(fs, curves[0], j)/charge(fs, curves[1], j), deg=True)
        bot.axhline(0, color=GREY, lw=.8)
        bot.plot(grid, gap(grid), color=GREEN, lw=1.65)
        bot.set_ylim(*[(-49, 9), (-7, 1.5)][j])
        bot.set_yticks([[-40, -20, 0], [-6, -4, -2, 0]][j])
        bot.plot([.2, .4], [0, 0], marker='D', mfc='white', mec=INK, lw=0, ms=4.3, mew=1)
        bot.text(.28, [-12, -1.8][j], '0.2, 0.4 Hz', ha='center', color=INK, fontsize=8)
        first, second = (charge(f, u, j) for u in curves)
        for i, freq in enumerate(f):
            records.append((['X','Y'][j], str(freq), obs[i], abs(first[i]), abs(second[i]),
                            -np.angle(first[i], deg=True), -np.angle(second[i], deg=True), 0 if freq in (.2, .4) else gap(f)[i]))
    panels[0,0].set_ylabel('Amplitude / peak')
    panels[1,0].set_ylabel('Lag difference (°)')
    with (OUT/'comparison.csv').open('w') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow('state Hz measured predicted5 predicted20 lag5_deg lag20_deg lag20_minus_lag5_deg'.split())
        writer.writerows([[arm, hz, *(f'{v:.10f}' for v in values)] for arm,hz,*values in records])
    save(fig, 'figure1')


def dispersion():
    row = next(row for row, *_ in cases() if row['name']=='L50_e50')
    two = [(float(row['rate'+i]), float(row['mass'+i])) for i in '12']
    one = [(float(t),float(w)) for t,w in TRIALS[1][-1]]
    comparators = [('Fivefold control', [(.187, .763)], BLUE, '-'),
                   ('Twentyfold, optical only', one, RED, '--'),
                   ('Twentyfold, electrical limit', two, GREEN, '-.')]
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.48, 2.92))
    fig.subplots_adjust(left=.10, right=.977, top=.835, bottom=.29, wspace=.29)
    a.set_title('a   Within the optical band', loc='left')
    b.set_title('b   Beyond the optical band', loc='left')
    a.set_ylabel('Scaled response  $J(f)$')
    b.set_ylabel('$J(f)$, log scale', labelpad=2)
    axes(a)
    b.set_xscale('log')
    b.set_yscale('log')
    b.set_xlim(.008, 2.e4)
    b.set_ylim(.8, 2600)
    b.set_xticks([.01, 1, 100, 10000], ['0.01','1','100','10,000'])
    b.set_xlabel('Frequency (Hz)')
    b.grid(axis='y', linewidth=.55, color='#d2dce0')
    a.set_ylim(.65, 7.75)
    a.set_yticks([1, 2, 4, 6])
    for x in [.05,10]:
        a.axvline(x, color='#778993', lw=1, ls=':')
    b.axvspan(.01, 10, facecolor='#e5edf2', zorder=-2)
    f = np.unique(np.r_[np.geomspace(.01, 2.e4, 501), .05, 10])
    curves_j = []
    for label, modes, color, style in comparators:
        vals = 1+sum(m*f*f/(f*f+t*t) for t,m in modes)
        i = f <= 10
        a.plot(f[i], vals[i], label=label, ls=style, c=color, lw=1.8)
        b.plot(f, vals, ls=style, c=color, lw=1.8)
        curves_j.append(vals)
    a.plot([.05, 10], [curves_j[-1][f==k][0] for k in (.05, 10)], 'o', ms=4, color=GREEN)
    b.text(.026, 210, 'Optical\nrange', fontsize=8, color=GREY)
    handles, labels = a.get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', bbox_to_anchor=(.51, .015), ncol=3,
               columnspacing=1.35, handlelength=2.3, fontsize=8, frameon=False)
    np.savetxt(OUT/'dispersion.csv', np.c_[f, *curves_j], fmt='%.12g', delimiter=',',
               header='Hz,J5_control,J20_optical_only,J20_electrical_limit', comments='')
    save(fig, 'figure2')


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    comparison()
    dispersion()
