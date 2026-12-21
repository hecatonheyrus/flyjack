"""Figures for docs/ARTICLE.md, drawn from the stored results only.
Usage: uv run --no-project --with matplotlib python scripts/report_figures.py"""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

R = Path(__file__).resolve().parents[1]; D = R / 'outputs/diagnostics'; OUT = R / 'docs/figures'
BLUE, ORANGE, INK, MUTED, GRID = '#257de0', '#f47230', '#191919', '#666666', '#e6e6e6'
plt.rcParams.update({'font.family': 'Liberation Sans', 'font.size': 13, 'text.color': INK, 'axes.edgecolor': GRID, 'xtick.color': MUTED, 'ytick.color': MUTED,
                     'axes.labelcolor': MUTED, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.spines.left': False, 'xtick.major.size': 0, 'ytick.major.size': 0})
rows = lambda p: [json.loads(l) for l in open(p) if l.strip()]


def figure(title, sub):
    f, ax = plt.subplots(figsize=(10, 5.6), dpi=160); f.subplots_adjust(left=.13, right=.95, top=.80, bottom=.13)
    f.text(.03, .94, title, fontsize=18, weight='bold', va='center'); f.text(.03, .875, sub, fontsize=12.5, color=MUTED, va='center')
    ax.set_axisbelow(True); ax.tick_params(pad=8); return f, ax


def save(f, name): OUT.mkdir(exist_ok=True); f.savefig(OUT / name, facecolor='white'); plt.close(f)


# 1. memory cells per picture (docs/RESULTS.md 2026-12-12, table; all 8 pictures)
cues = [('Black', 0), ('Green', 0), ('Vertical', 0), ('Left blue: LOW hand', 1), ('Horizontal', 2), ('Blue', 4), ('White: middle hands', 4), ('Right blue: HIGH hand', 1464)]
f, ax = figure('Almost nothing, or far too much', 'Memory cells (of 4,064) active while each picture is shown')
f.subplots_adjust(left=.24)
ax.axvspan(.005 * 4064, .15 * 4064, color='#ededed', lw=0, zorder=0)
ax.text(325, -.85, 'range we needed', ha='center', color=MUTED, fontsize=12)
for i, (n, v) in enumerate(cues):
    ax.barh(i, v, height=.5, color=BLUE, zorder=2); ax.text(v + 15, i, f'{v:,}', va='center', zorder=3)
ax.set_yticks(range(len(cues)), [c[0] for c in cues], color=INK); ax.set_ylim(len(cues) - .4, -1.2); ax.set_xlim(0, 1650); ax.set_xticks([0, 500, 1000], ['0', '500', '1,000'])
ax.grid(axis='x', color=GRID, lw=1); save(f, 'fig1-memory-cells.png')

# 2. dark runs with and without the added current
f, ax = figure('With the added current, it ignites in total darkness', 'Whole-network activity in 20 runs with no light, million spikes per second (first 0.1 s not shown)')
end = {}
for r in rows(D / '2026-12-19-v7-medulla-dark/runs.jsonl'):
    if r['seed'] == 0: continue
    y = r['total_per_10ms']; y = [sum(y[i:i + 5]) / 5 * 100 / 1e6 for i in range(10, 300, 5)]
    ax.plot([(i + 2.5) / 100 for i in range(10, 300, 5)], y, color=ORANGE if r['current'] else BLUE, lw=1.6, alpha=.75)
ax.set_xlim(0, 3); ax.set_ylim(0, 1.15); ax.set_xlabel('Seconds of simulated darkness'); ax.grid(axis='y', color=GRID, lw=1)
ax.text(2.98, 1.05, 'With the added current: 10 of 10 ignite', ha='right'); ax.text(2.98, .30, 'Without it: 0 of 10', ha='right')
h = [plt.Line2D([], [], color=c, lw=2.5) for c in (ORANGE, BLUE)]; ax.legend(h, ['Added current on', 'Added current off'], frameon=False, loc='upper left', bbox_to_anchor=(0, 1.1), ncol=2)
save(f, 'fig2-dark-ignition.png')

# 3. the state outlasts its trigger
rs = [r for r in rows(D / '2026-12-21-v7-current-off/runs.jsonl') if r['condition'] == 'all']; assert len(rs) == 5
f, ax = figure('We removed the trigger. The activity stayed.', 'Thousand spikes per second in darkness; 5 runs (thin) and their mean (thick); first 0.1 s not shown')
x = [(i + .5) / 10 for i in range(1, 30)]
for name, ks, c in (('Vision cells we drove', ('Mi1', 'Tm3', 'Tm1', 'Tm2'), ORANGE), ('Central complex', ('CX',), BLUE)):
    ys = [[sum(r['per_100ms'][k][i] for k in ks) * 10 / 1000 for i in range(1, 30)] for r in rs]
    for y in ys: ax.plot(x, y, color=c, lw=1, alpha=.35)
    ax.plot(x, [sum(v) / 5 for v in zip(*ys)], color=c, lw=2.5, label=name)
ax.axvline(1, color=MUTED, lw=1, ls=(0, (4, 3))); ax.text(1.03, 84, 'added current switched off', color=MUTED)
ax.text(2.98, 26.3, 'Central complex: still on', ha='right'); ax.text(2.98, 2.5, 'Vision cells we drove: almost silent', ha='right')
ax.set_xlim(0, 3); ax.set_ylim(0, 90); ax.set_xlabel('Seconds of simulated darkness'); ax.grid(axis='y', color=GRID, lw=1); ax.legend(loc='upper right', bbox_to_anchor=(1, 1.02), facecolor='white', framealpha=1, edgecolor='white')
save(f, 'fig3-outlasts-trigger.png')
