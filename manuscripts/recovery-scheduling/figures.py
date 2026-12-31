"""Plot the schedules and exact threshold calculations. Both figures are vector PDFs."""
from pathlib import Path
import csv
import os
import sys

os.environ.setdefault('SOURCE_DATE_EPOCH', '1798675200')
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D

from serial import F, LIMITS, UNIT, common, goal, need
from reproduce import CLOCK, HERE

OUT = HERE/'figures'
INK, GREY, BLUE, RED, GREEN = '#152F40', '#475965', '#145DA0', '#AE490C', '#006C64'
mpl.rcParams.update({
    'font.size': 9, 'axes.labelsize': 9, 'axes.titlesize': 9.5, 'axes.titleweight': 'bold',
    'font.family': 'DejaVu Sans', 'text.color': INK, 'axes.labelcolor': INK,
    'xtick.color': GREY, 'ytick.color': GREY, 'xtick.labelsize': 8.5, 'ytick.labelsize': 8.5,
    'axes.edgecolor': GREY, 'axes.spines.top': False, 'axes.spines.right': False,
    'pdf.fonttype': 42, 'ps.fonttype': 42, 'axes.linewidth': .75, 'axes.axisbelow': True,
    'xtick.direction': 'out', 'ytick.direction': 'out', 'axes.titlepad': 7,
})


def save(fig, name, rows):
    with (OUT/(name+'.csv')).open('w', newline='') as target:
        csv.writer(target, lineterminator='\n').writerows(rows)
    fig.savefig(OUT/(name+'.pdf'), metadata={'Creator': 'Matplotlib', 'Author': ''})
    plt.close(fig)


def timeline():
    sys.path.insert(0, str(CLOCK))
    import tables as sim
    prior = sim.anchors(tuple(sim.old_data()))
    k = 79
    band, log = sim.example(k, True, prior)
    center = sim.a-sim.u+(sim.b-sim.a+2*sim.u)*F(k % 23, 22)
    origins = sim.starts(sim.GAPS)
    need(len(log) == 4 and log[-1][1][-1][1] == 0, 'wrong synthetic history')
    need(band[0] <= center <= band[1] and band[1]-band[0] <= 720, 'target check')
    rows = [('specimen', 'group', 'origin_s', 'command_age_s', 'nominal_start_s',
             'target_s', 'group_decision_s', 'group_received', 'group_low_mAh',
             'group_high_mAh', 'synthetic_truth_mAh')]
    fig, ax = plt.subplots(figsize=(6.48, 3.05))
    fig.subplots_adjust(left=.115, right=.972, bottom=.209, top=.819)
    ax.set_xlim(-10, 615)
    ax.set_ylim(-.55, 4.55)
    ax.set_xticks(range(0, 601, 100))
    ax.set_yticks([4, 3, 2, 1, 0], ['Cell 1', 'Cell 2', 'Cell 3', 'Cell 4', 'Cell 5'])
    ax.set_xlabel('Minutes since the first pair began recovering')
    ax.tick_params(axis='y', length=0)
    ax.spines['left'].set_visible(False)
    ax.grid(axis='x', color='#D8E3E8', lw=.55)
    handles = [Line2D([], [], marker='o', color=BLUE, ms=5, ls=''),
               Line2D([], [], marker='^', color=RED, ms=6, ls=''),
               Line2D([], [], marker='D', color=GREEN, ms=4.7, ls='')]
    fig.legend(handles, ['First cutoff', 'Nominal probe start', 'Group decision'],
               ncol=3, loc='upper center', frameon=False, handletextpad=.25, columnspacing=1.35)
    i = 0
    for g, (leads, window, endpoints, decision) in enumerate(log):
        lo, hi = endpoints[0]-sim.u, endpoints[1]+sim.u
        values = [f'{float(v/UNIT):.8f}' for v in (lo, hi, center)]
        end = float(decision/60)
        for x in leads:
            o, age, y = origins[i], int(sim.K-x), 4-i
            start, nominal = o/60, (o+age)/60
            ax.plot([start, end], [y, y], c='#B2C4CC', lw=2, zorder=1)
            ax.plot(start, y, 'o', ms=5, color=BLUE)
            ax.plot(nominal, y, '^', ms=6, color=RED)
            ax.plot(end, y, 'D', ms=4.7, color=GREEN)
            ax.text(start+8, y+.13, f'{start:.1f}', color=BLUE, fontsize=8)
            ax.text(end-6, y+.17, f'{end:.1f}', ha='right', color=GREEN, fontsize=8)
            rows.append((i+1, g+1, o, age, o+age, int(o+sim.K), float(decision),
                         window[-1][1], *values))
            i += 1
    save(fig, 'timeline', rows)


def sensitivity():
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.5, 3.08))
    fig.subplots_adjust(left=.071, right=.965, bottom=.20, top=.845, wspace=.31)
    for ax in (a, b):
        ax.set_xlabel('Allowed mismatch (mAh)')
        ax.grid(axis='y', color='#D8E3E8', lw=.55)
    a.set_title('a   Sequential minimum', loc='left')
    b.set_title('b   Simultaneous minimum', loc='left')
    a.set_xlim(-.6, 35)
    a.set_ylim(1.6, 6.55)
    a.set_xticks([0, 10, 20, 30])
    a.set_yticks([2, 3, 4, 5, 6])
    a.set_ylabel('Specimens')
    left = 0
    for n, v in LIMITS.items():
        z = float(v)
        a.plot([left, z], [n, n], lw=2.1, c=GREEN)
        a.plot(z, n, 'o', c=GREEN, ms=4)
        a.plot(left, n, 'o', mec=GREEN, mfc='white' if n > 2 else GREEN, ms=4)
        if n < 6:
            a.plot([z, z], [n+.08, n+.92], color=GREEN, dashes=[1.5, 2], lw=.8)
        a.text(z-1 if n >= 4 else z+1, n+.12, f'{z:.2f}', ha='right' if n >= 4 else 'left',
               fontsize=7.7, color=GREEN)
        left = z
    b.set_xlim(29.9, 33.86)
    b.set_xticks([30, 31, 32, 33])
    b.set_ylim(0, 250)
    b.set_yticks([0, 50, 100, 150, 200, 250])
    b.set_ylabel('Specimens')
    values = [F(k, 100) for k in range(3000, 3364)]+[LIMITS[6]]
    rows = [('mismatch_mAh', 'simultaneous', 'sequential')]
    for u in values:
        rows.append((float(u), len(list(common(goal(u)))), min(n for n in LIMITS if u <= LIMITS[n])))
    x, y, _ = zip(*rows[1:])
    b.scatter(x, y, s=4, lw=0, color=BLUE)
    for u, count, caption, xy in [(32, 50, '50 at 32', (30.22, 87)),
                                   (33.15, 94, '94 at 33.15', (30.85, 141)),
                                   (float(LIMITS[6]), 228, '228 at the limit', (30.32, 212))]:
        need(y[x.index(u)] == count, 'count label')
        b.plot(u, count, 'o', c=RED, ms=4)
        b.annotate(caption, xy=(u, count), xytext=xy, textcoords='data',
                   arrowprops=dict(arrowstyle='-', color=RED, lw=.75), color=RED, fontsize=8)
    save(fig, 'sensitivity', rows)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    timeline()
    sensitivity()
