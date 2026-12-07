#!/usr/bin/env python3
"""Render the fictional inspection figures with the optional mudplot[render] extra."""

import argparse
from collections import Counter
from dataclasses import dataclass
from itertools import chain
from pathlib import Path

import matplotlib.pyplot as plt
import mudplot as mp
from matplotlib.patches import Rectangle
from matplotlib.ticker import MaxNLocator


ROOT = Path(__file__).resolve().parents[1]
SIZE = (16, 9)
DPI = 120
METHODS = ('One pass', 'Two passes')
ONE, TWO = range(2)
INK, MUTED = '#172e35', '#445b64'
ACCENT, BASELINE = '#156651', '#527189'
PAPER, WHITE, RULE = '#eef3f3', '#ffffff', '#ccd9dc'
DARK, LIGHT = '#163c39', '#b8e9d6'


@dataclass(frozen=True)
class SingleBatch:
    known: int
    minutes: tuple[int, int]
    found: tuple[int, int]

    def chart_data(self):
        return {'method': list(METHODS), 'minutes': list(self.minutes), 'found': list(self.found)}

    @property
    def difference(self):
        return self.found[TWO] - self.found[ONE], self.minutes[TWO] - self.minutes[ONE]


# The original fictional batch supplies every measured value in both editions.
BATCH = SingleBatch(known=40, minutes=(9, 12), found=(31, 37))


@dataclass(frozen=True)
class Observation:
    batch_id: str
    method: int
    found: int


# Separate fictional comparison: each observation gets the same time budget.
DESIGN_KNOWN, DESIGN_MINUTES = 40, 9
PAIRED = (
    Observation('P01', ONE, 24), Observation('P02', ONE, 30), Observation('P03', ONE, 39),
    Observation('P03', TWO, 36), Observation('P01', TWO, 29), Observation('P02', TWO, 32),
)
INDEPENDENT = (
    Observation('U01', ONE, 23), Observation('U02', ONE, 28), Observation('U03', ONE, 33),
    Observation('U04', TWO, 26), Observation('U05', TWO, 35), Observation('U06', TWO, 39),
)


def _chart(data):
    return mp.plot(data).theme('publication').size(*SIZE)


def _scatter(chart, x, y, method, order, panel=0):
    return chart.scatter(x, y, panel=panel, color=ACCENT, marker_size=11,
                         semantics={'style': method, 'style_order': list(order),
                                    'markers': ['o', 'D'], 'legend': False})


def _canvas(chart):
    fig = mp.render(chart.spec)
    fig.set_layout_engine('none')
    fig.set_facecolor(PAPER)
    return fig


def _block(fig, x, y, w, h, color):
    fig.add_artist(Rectangle((x, y), w, h, transform=fig.transFigure,
                             facecolor=color, linewidth=0, zorder=-1))


def _text(fig, x, y, value, size, *, color=INK, bold=False, align='left'):
    fig.text(x, y, value, color=color, fontsize=size, fontfamily='DejaVu Sans',
             fontweight='bold' if bold else 'normal', va='center', ha=align)


def _axis(ax, box, *, grid):
    ax.set_position(box)
    ax.set_facecolor(WHITE)
    ax.set_axisbelow(True)
    ax.grid(False)
    ax.grid(axis=grid, color=RULE, linewidth=.8, alpha=.85)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(axis='both', length=0, colors=MUTED, labelsize=15, pad=10)


def _footer(fig, text):
    _block(fig, .063, .109, .874, .0015, RULE)
    _text(fig, .064, .070, text, 16, color=MUTED)


def _count_axis(ax, low, known, highest, locator, headroom):
    ax.yaxis.set_major_locator(locator)
    ax.set_ylim(low, known)
    upper = highest + headroom * (known - low)
    if upper > known:
        # Keep padding for marks and labels without ticking above the possible count.
        ax.set_yticks([tick for tick in ax.get_yticks() if low <= tick <= known])
        ax.set_ylim(low, upper)


def _unit(change, singular):
    return singular if abs(change) == 1 else f'{singular}s'


def _defect_change(gain):
    if not gain:
        return 'the same number of defects'
    return f'{abs(gain)} {"more" if gain > 0 else "fewer"} {_unit(gain, "defect")}'


def _time_change(cost):
    if not cost:
        return 'in the same time'
    prefix = 'for' if cost > 0 else 'in'
    change = 'extra' if cost > 0 else 'fewer'
    return f'{prefix} {abs(cost)} {change} {_unit(cost, "minute")}'


def lab_figure(batch):
    data = batch.chart_data()
    gain, cost = batch.difference
    fig = _canvas(_scatter(_chart(data), 'minutes', 'found', 'method', METHODS))
    ax = fig.axes[0]
    _block(fig, .063, .135, .555, .594, WHITE)
    _block(fig, .650, .135, .287, .594, WHITE)
    _axis(ax, (.114, .239, .466, .401), grid='both')
    ax.xaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
    locator = MaxNLocator(nbins=4, integer=True, steps=[1, 2, 4, 5, 10])
    ax.set_xlim(min(batch.minutes) - 1, max(batch.minutes) + 1)
    _count_axis(ax, min(batch.found) - 3, batch.known, max(batch.found), locator, .15)
    _text(fig, .063, .942, 'FICTIONAL TILE INSPECTION  /  MEASURED SETTINGS', 14, color=ACCENT, bold=True)
    _text(fig, .063, .867, 'Tile inspection on one batch', 43, bold=True)
    _text(fig, .063, .792, f'Both methods inspected the same batch of {batch.known} known defects. '
          + ('Elapsed time differed.' if cost else 'Elapsed time was the same.'), 19, color=MUTED)
    _text(fig, .114, .680, f'Known defects found (of {batch.known})', 17, bold=True)
    _text(fig, .347, .170, 'Elapsed time (min per batch)', 17, align='center')
    if not gain and not cost:
        labels = [('One pass and two passes', batch.minutes[ONE], batch.found[ONE], (0, 13), 'center', 'bottom')]
    elif not cost:
        labels = [('One pass', batch.minutes[ONE], batch.found[ONE], (-10, 0), 'right', 'center'),
                  ('Two passes', batch.minutes[TWO], batch.found[TWO], (10, 0), 'left', 'center')]
    else:
        labels = [(method, minutes, found, (0, 13), 'center', 'bottom')
                  for method, minutes, found in zip(METHODS, batch.minutes, batch.found)]
    for label, minutes, found, offset, ha, va in labels:
        ax.annotate(label, (minutes, found), xytext=offset, textcoords='offset points',
                    ha=ha, va=va, fontfamily='DejaVu Sans', color=INK, fontsize=17,
                    bbox={'boxstyle': 'square,pad=.18', 'facecolor': WHITE, 'edgecolor': 'none'})

    _text(fig, .674, .680, 'Observed settings', 20, bold=True)
    left, center, right = .674, .821, .913
    for x, label, align in ((left, 'Method', 'left'), (center, 'Found', 'center'), (right, 'Time', 'right')):
        _text(fig, x, .596, label, 16, color=MUTED, align=align)
    for row, method in enumerate(METHODS):
        y = .527 - row * .065
        _block(fig, left, y + .033, right - left, .0014, RULE)
        _text(fig, left, y, method, 17, bold=row == TWO)
        _text(fig, center, y, f'{data["found"][row]} / {batch.known}', 17, align='center')
        _text(fig, right, y, f'{data["minutes"][row]} min', 17, align='right')
    _block(fig, left, .365, right - left, .0014, RULE)
    _text(fig, left, .324, 'Two passes vs one pass', 16, color=MUTED)
    outcome = f'{gain:+d} {_unit(gain, "defect")} found' if gain else 'Same defect count'
    elapsed = f'{cost:+d} min per batch' if cost else 'Same time per batch'
    _text(fig, left, .258, outcome, 23, color=ACCENT, bold=True)
    _text(fig, left, .205, elapsed, 19, bold=True)
    _footer(fig, 'One batch only. No estimates at other times or across batches.')
    return fig


def talk_figure(batch):
    gain, cost = batch.difference
    chart = _chart(batch.chart_data()).layout(1, 2)
    for panel, value in enumerate(('found', 'minutes')):
        chart = chart.barh('method', value, panel=panel, color=[BASELINE, ACCENT], bar_width=.38)
    fig = _canvas(chart)
    _block(fig, 0, .562, 1, .438, DARK)
    _text(fig, .063, .932, 'TILE INSPECTION  /  FICTIONAL EXAMPLE', 14, color=LIGHT, bold=True)
    outcome = f'{_defect_change(gain)} found' if gain else 'Same defect count'
    _text(fig, .063, .831, outcome, 52, color=WHITE, bold=True)
    _text(fig, .063, .719, _time_change(cost), 52, color=LIGHT, bold=True)
    _text(fig, .064, .622, 'Two passes versus one pass', 22, color=WHITE)
    _block(fig, .701, .637, .0015, .201, '#608e82')
    _text(fig, .728, .807, 'Same batch', 21, color=WHITE, bold=True)
    _text(fig, .728, .749, f'{batch.known} known defects', 18, color=WHITE)
    _text(fig, .728, .685, 'Unequal time budgets' if cost else 'Equal time budgets', 18, color=WHITE)

    _block(fig, .063, .135, .874, .388, WHITE)
    _block(fig, .552, .171, .0015, .309, RULE)
    metrics = (
        (batch.found, batch.known, f'Known defects found (of {batch.known})', ''),
        (batch.minutes, max(batch.minutes), 'Elapsed time (min per batch)', ' min'),
    )
    for panel, (values, maximum, title, unit) in enumerate(metrics):
        ax = fig.axes[panel]
        x = (.178, .587)[panel]
        _axis(ax, (x, .195, (.326, .298)[panel], .233), grid='x')
        ax.set_xlim(0, maximum * 1.19)
        ax.set_ylim(1.52, -.52)
        ax.xaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
        ax.set_yticks([ONE, TWO], METHODS)
        ax.tick_params(axis='y', labelleft=panel == 0)
        _text(fig, x, .476, title, 18, bold=True)
        for row, value in enumerate(values):
            ax.annotate(f'{value}{unit}', (value, row), xytext=(8, 0), textcoords='offset points',
                        va='center', color=INK, fontfamily='DejaVu Sans', fontsize=20, fontweight='bold')
    _footer(fig, 'Only the two measured settings are shown. No estimates at other times.')
    return fig


def _comparison_data(paired, independent):
    counts = Counter((row.batch_id, row.method) for row in paired)
    # Input order is not identity. An incomplete or ambiguous ID gets no line.
    linked = [row for row in paired if counts[row.batch_id, ONE] == counts[row.batch_id, TWO] == 1]
    width = max(len(paired), len(independent))
    data = {}
    for name, rows in (('paired', paired), ('independent', independent), ('linked', linked)):
        blank = [float('nan')] * (width - len(rows))
        data[f'{name}_method'] = [row.method for row in rows] + blank
        data[f'{name}_found'] = [row.found for row in rows] + blank
    data['linked_id'] = [row.batch_id for row in linked] + [''] * (width - len(linked))
    return data


def batches_figure(paired, independent):
    data = _comparison_data(paired, independent)
    chart = _chart(data).layout(1, 2)
    if any(data['linked_id']):
        chart = chart.line('linked_method', 'linked_found', group='linked_id', color=BASELINE,
                           line_width=2, line_style='-', marker='None').legend(False)
    for panel, name in enumerate(('paired', 'independent')):
        chart = _scatter(chart, f'{name}_method', f'{name}_found', f'{name}_method', (ONE, TWO), panel)
    fig = _canvas(chart)
    for points in fig.axes[0].collections:
        points.set_zorder(3)
    _block(fig, .063, .135, .874, .598, WHITE)
    _block(fig, .505, .175, .0015, .527, RULE)
    _text(fig, .063, .942, 'FICTIONAL TILE INSPECTION  /  STUDY DESIGN', 14, color=ACCENT, bold=True)
    _text(fig, .063, .867, 'Same batches or different batches?', 43, bold=True)
    _text(fig, .063, .791, f'Both methods get {DESIGN_MINUTES} min per batch. Each batch has {DESIGN_KNOWN} known defects.',
          19, color=MUTED)
    low = min(row.found for row in chain(paired, independent)) - 3
    high = max(row.found for row in chain(paired, independent))
    for panel, rows in enumerate((paired, independent)):
        ax = fig.axes[panel]
        x = (.124, .552)[panel]
        _axis(ax, (x, .278, .344, .290), grid='y')
        ax.set_xlim(-.52, 1.52)
        _count_axis(ax, low, DESIGN_KNOWN, high, MaxNLocator(nbins=4, integer=True), .04)
        ax.set_xticks([ONE, TWO], METHODS)
        ax.tick_params(axis='y', labelleft=panel == 0)
        for row in rows:
            before = row.method == ONE
            label = f'{row.batch_id} · {row.found}' if before else f'{row.found} · {row.batch_id}'
            ax.annotate(label, (row.method, row.found), xytext=(-11 if before else 11, 0),
                        textcoords='offset points', ha='right' if before else 'left', va='center',
                        color=INK, fontfamily='DejaVu Sans', fontsize=15,
                        bbox={'boxstyle': 'square,pad=.18', 'facecolor': WHITE, 'edgecolor': 'none'})
        _text(fig, x, .682, ('Paired batches', 'Independent batches')[panel], 23, bold=True)
        _text(fig, x, .632, ('Connect only the same batch ID.', 'Different IDs; no connections.')[panel], 16, color=MUTED)
        _text(fig, x, .176, ('Lines show observed changes within a batch.',
                            'Dots show observed values across batches.')[panel], 15, color=MUTED)
    _text(fig, .124, .599, f'Known defects found (of {DESIGN_KNOWN})', 15, color=MUTED)
    _footer(fig, 'Observed differences are descriptive; uncertainty was not estimated.')
    return fig


def _single_description(batch):
    gain, cost = batch.difference
    budget = 'Time budgets differed.' if cost else 'Time budgets were equal.'
    return (
        f'Fictional tile inspection on the same batch of {batch.known} known defects. '
        f'One pass (baseline) found {batch.found[ONE]} in {batch.minutes[ONE]} minutes; '
        f'two passes found {batch.found[TWO]} in {batch.minutes[TWO]} minutes. '
        f'Two passes found {_defect_change(gain)} {_time_change(cost)}{" per batch" if cost else ""}. '
        f'{budget} No estimates at other times or across batches.'
    )


def _batches_description(paired, independent):
    parts = [f'Separate fictional study: {DESIGN_KNOWN} known defects per batch '
             f'and {DESIGN_MINUTES} minutes for either method.']
    for title, rows in (('Paired batches', paired), ('Independent batches', independent)):
        rows = sorted(rows, key=lambda row: row.batch_id)
        marks = [', '.join(f'{row.batch_id}: {row.found}' for row in rows if row.method == method)
                 for method in (ONE, TWO)]
        parts.append(f'{title}, defects found by ID: one pass (baseline) — {marks[ONE]}; two passes — {marks[TWO]}.')
    parts.append('Lines join matching IDs in the paired panel only. No pooled estimates or confidence intervals.')
    return ' '.join(parts)


def _save(fig, path, description):
    fig.savefig(path, dpi=DPI, format='png', metadata={'Description': description})
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, default=ROOT / 'examples',
                        help='directory for the three inspection PNGs (default: examples/)')
    output = parser.parse_args().output_dir
    output.mkdir(parents=True, exist_ok=True)
    plt.switch_backend('Agg')
    description = _single_description(BATCH)
    _save(lab_figure(BATCH), output / 'inspection-lab.png', description)
    _save(talk_figure(BATCH), output / 'inspection-talk.png', description)
    _save(batches_figure(PAIRED, INDEPENDENT), output / 'inspection-batches.png',
          _batches_description(PAIRED, INDEPENDENT))


if __name__ == '__main__':
    main()
