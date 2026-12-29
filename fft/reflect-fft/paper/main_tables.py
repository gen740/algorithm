"""Rebuild the integrated paper's tables and check the recorded operation counts."""
import csv
import json
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def rows(path):
    with path.open() as f:
        yield from csv.DictReader(f)


def tex_row(*cells):
    return ' & '.join(f'{v:,}' if isinstance(v, int) else v for v in cells) + r'\\'


def macro(name, data):
    return '\\newcommand{\\' + name + '}{%\n' + '\n'.join(data) + '}\n'


def experiment(name):
    native = ROOT/'bridge/native/any'
    modes = ('fftw_estimate', 'fftw_measure', 'fftw_patient', 'fftw_exhaustive')
    layouts = ('split', 'interleaved')
    root = native/name
    info = json.loads((root/'build.json').read_text())
    assert info['planner'] == 'all' and info['rounds'] == 9 and info['seeds'] == 3
    assert info['initial'] and name in ('fixed_modes', 'x86_modes')
    assert (root/'replayed.csv').read_bytes() == (native/'results/plans.csv').read_bytes()
    plans = {(int(p['n']), p['layout'], p['method']): p for p in rows(root/'plans.csv')}
    data = {}
    for r in rows(root/'rows.csv'):
        case = int(r['n']), r['layout']
        samples = data.setdefault(case, {}).setdefault(r['method'], {})
        key = int(r['seed']), int(r['round'])
        assert key not in samples and 0 <= float(r['rel_l2_vs_fftw']) < 1e-10
        samples[key] = float(r['ns']) / 1000
    assert set(data) == {(n, layout) for n in info['lengths'] for layout in layouts}

    summary = {}
    for key, samples in data.items():
        selected = samples['selected']
        assert len(selected) == 27 and all(x.keys() == selected.keys() for x in samples.values())
        assert plans[*key, 'selected']['tried'] == plans[*key, 'dedicated']['tried']
        times = {m: median(v.values()) for m, v in samples.items()}
        winner = min(modes, key=times.get)
        ratio = median(samples[winner][k] / v for k, v in selected.items())
        summary[key] = dict(times=times, winner=winner, ratio=ratio)
    return summary


def check_table(number, expected):
    section = (HERE/'RESULTS.md').read_text().split(f'**Table {number}.**', 1)[1]
    block = section.split('\n|', 1)[1].split('\n\n', 1)[0]
    actual = [line.replace('**', '').strip('| ').split(' | ') for line in block.splitlines()[2:]]
    if number == 3:
        expected.append(['N log₂ N coefficient', '7/3', '7/3', '7/3', '5/2', '8/3'])
    assert actual == expected, (number, actual, expected)


def fixed_table():
    times = {(r['cpu'], int(r['n']), r['plan']): float(r['ns'])
             for r in rows(ROOT/'codelet16/fixed.csv') if r['sign'] == '-1' and r['samples'] == '16'}
    data = []
    for cpu, label in [('turin', 'Turin'), ('granite', 'Granite Rapids')]:
        for n in (256, 512, 1024):
            plans = ['4', '8', '16', 'T', 'TN']
            data.append([label, f'{n:,}'] + [
                '—' if plan == 'TN' and n != 256 else f'{times[cpu, n, plan]:,.1f}'
                for plan in plans])
    return data


def cells_for(*values):
    return [f'{v:,}' if isinstance(v, int) else v for v in values]


def cpu_table():
    native = ROOT/'bridge/native'
    mac = experiment('fixed_modes')
    intel = experiment('x86_modes')
    assert len(mac) == len(intel) == 38
    assert sum(case['ratio'] > 1 for case in mac.values()) == 33
    assert sum(case['ratio'] > 1 for case in intel.values()) == 6
    ops = {(int(r['n']), r['layout'], r['method']): int(r['ops'])
           for r in rows(native/'any/four_counts.csv') if r['experiment'] == 'fixed_modes'}
    data = []
    for row in rows(native/'any/x86_64/exact/scheduled/strict/pooled.csv'):
        assert int(row['pairs']) == 135
        data.append(cells_for('Core i9', row['layout'], 1024, 'Bridge', 22240,
                            f"{float(row['scheduled_us']):.3f}",
                            f"{float(row[row['best_fftw']+'_us']):.3f}",
                            f"{float(row['fftw_over_scheduled']):.3f}"))
    # The three 1,024-point kernels share inputs and FFTW plans within a round.
    checks = {r['symbol']: r for r in rows(ROOT/'reflect/neon/results/instructions.csv')}
    for symbol in ('reflect1024', 'reflect1024_split'):
        count = checks[symbol]
        assert int(count['scalar_gates']) == 2 * (int(count['add_sub_vectors']) +
                                                  int(count['fma_vectors'])) == 21838
    trials = {'split': {}, 'interleaved': {}}
    for r in rows(ROOT/'reflect/neon/results/rows.csv'):
        key = r['seed'], int(r['round'])
        sample = trials[r['layout']].setdefault(r['method'], {})
        assert key not in sample and int(r['loops']) == 2048
        assert float(r['ns']) > 0 and 0 <= float(r['rel_l2']) < 1e-12
        sample[key] = float(r['ns']) / 1000
    modes = ['estimate', 'measure', 'patient', 'exhaustive']
    for name, method, gates in [('Reflect', 'reflect', 21838),
                                ('Bridge', 'bridge', 22240),
                                ('Tiled', 'fast_tile', 26368)]:
        for layout, runs in trials.items():
            ours = runs[method]
            seeds = {s for s, _ in ours}
            assert len(seeds) == 8 and set(ours) == {(s, i) for s in seeds for i in range(21)}
            assert all(runs[m].keys() == ours.keys() for m in modes)
            if method != 'reflect':
                assert gates == ops[1024, layout, 'exact' if method == 'bridge' else 'selected']
            best = min((runs[m] for m in modes), key=lambda v: median(v.values()))
            ratio = median(best[k] / t for k, t in ours.items())
            data.append(cells_for('M3 Max', layout, 1024, name, gates,
                                f'{median(ours.values()):.3f}',
                                f'{median(best.values()):.3f}', f'{ratio:.3f}'))

    for layout in ('split', 'interleaved'):
        case = mac[65536, layout]
        times = case['times']
        row = next(r for r in rows(native/'any/fixed_modes/summary.csv')
                   if (int(r['n']), r['layout'], r['method']) == (65536, layout, 'selected'))
        assert abs(float(row['fftw_us']) - times[case['winner']]) < 1e-6
        assert abs(float(row['fftw_over_method']) - case['ratio']) < 1e-6
        data.append(cells_for('M3 Max', layout, 65536, 'Tiled',
                            ops[65536, layout, 'selected'], f"{times['selected']:.2f}",
                            f"{times[case['winner']]:.2f}", f"{case['ratio']:.3f}"))

    batch = {}
    for row in rows(native/'batch/final.csv'):
        batch.setdefault(row['method'], {})[row['seed'], row['round']] = float(row['ns'])/1000
    pair = batch['pair']
    assert len(pair) == 51
    assert [round(median(batch[k].values()), 3) for k in
            ('pair', 'fftw_pair', 'fftw_pre_split')] == [1.487, 2.462, 1.418]
    assert round(median(batch['fftw_pair'][k]/v for k, v in pair.items()), 2) == 1.65
    return data


def planner_table():
    """Read the archived, same-mode comparisons, including fallback plans."""
    modes = ('estimate', 'measure', 'patient', 'exhaustive')
    data = []
    for arch, label, start in [('arm64', 'M3 Max', 5), ('x86_64', 'Core i9', 4)]:
        samples = {}
        for r in rows(HERE/'fftw'/f'{arch}.csv'):
            n, sign, mode = int(r['n']), int(r['sign']), r['mode']
            key = n, sign, mode
            assert key not in samples
            processes = 7 if n > 2048 else 10 if mode in modes[:2] else 3
            assert int(r['processes']) == processes
            assert int(r['pairs']) == 20*processes
            assert 0 <= int(r['reflect_plans']) <= processes
            assert 0 <= float(r['max_relative_l2']) < 1e-12
            assert all(float(r[k]) > 0 for k in ('before_ns', 'after_ns', 'paired_speedup'))
            if mode == 'estimate' and n <= 2048:
                assert int(r['reflect_plans']) == processes
            if n > 2048:
                assert int(r['reflect_plans']) == 0
            samples[key] = r
        assert set(samples) == {(2**m, sign, mode) for m in range(start, 14)
                                for sign in (-1, 1) for mode in (modes if m <= 11 else modes[:2])}
        for m in range(start, 12):
            n = 2**m
            cells = [label, f'{n:,}']
            for mode in modes:
                pair = [samples[n, s, mode] for s in (-1, 1)]
                value = " / ".join(f"{float(r['paired_speedup']):.3f}" for r in pair)
                if mode != 'estimate':
                    value += f" ({sum(int(r['reflect_plans']) for r in pair)})"
                cells.append(value)
            data.append(cells)
    return data


def render():
    bridge = {int(r['n']): r for r in rows(ROOT/'bridge/results/counts.csv')}
    reflect = {int(r['n']): r for r in rows(ROOT/'reflect/reference.csv')
               if r['kind'] == 'complex' and r['policy'] == 'short'}
    recorded = {n: int(r['ops']) for n, r in reflect.items()}
    for r in rows(ROOT/'reflect/accuracy.csv'):
        if r['policy'] == 'short':
            n = int(r['n'])
            assert recorded.get(n, int(r['ops'])) == int(r['ops'])
            recorded[n] = int(r['ops'])

    costs = []
    for m in (4, 5, 6, 8, 10, 12, 13, 16):
        n = 2**m
        row = bridge[n]
        basic, rem = divmod((42*m-19)*n + 27 + (-1)**m, 18)
        assert rem == 0
        b, r = int(row['flaps']), recorded[n]
        assert 144*b == (336*m-233)*n + 360 + 152*(-1)**m
        assert 72*r == (168*m-145)*n + 504 - 8*(-1)**m
        assert 48*(b-r) == 19*n - 216 + 56*(-1)**m
        costs.append(cells_for(n, r, b, basic, int(row['previous']), int(row['reference'])))

    breakdown = []
    for name, row, key in [('Reflect', reflect[1024], 'ops'), ('Bridge', bridge[1024], 'flaps')]:
        add, fma = int(row['add']), int(row['fma'])
        assert add+fma == int(row[key])
        breakdown.append(cells_for(name, add, fma, add+fma, add+2*fma))

    mixed = {}
    for row in rows(HERE/'mixed.csv'):
        n = int(row['n'])
        assert int(row['modular_entries']) == 8*n*n
        assert int(row['flaps']) == sum(int(row[k]) for k in ('add', 'mul', 'fma'))
        mixed[n, row['mode']] = int(row['flaps'])
    counts = []
    for n in (40, 1000, 1536):
        q = n & -n
        saved = (int(bridge[q]['flaps']) - recorded[q]) * (n//q)
        assert mixed[n, 'pfa_new'] - mixed[n, 'pfa_reflect'] == saved
    for mode, method, kernel in [
        ('split', 'Mixed split radix', 'Direct'),
        ('deep', 'Mixed split radix', 'Bridge sharing'),
        ('pfa_old', 'Good--Thomas', 'Walsh'),
        ('pfa_new', 'Good--Thomas', 'Bridge'),
        ('pfa_reflect', 'Good--Thomas', 'Reflect'),
    ]:
        if mode == 'pfa_old':
            counts.append(r'\addlinespace[3pt]')
        counts.append(tex_row(method, kernel, *(mixed[n, mode] for n in (40, 1000, 1536))))
    check_table(3, costs)
    check_table(4, breakdown)
    check_table(5, cpu_table())
    check_table(6, planner_table())
    check_table(7, fixed_table())
    return macro('JointMixed', counts)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions for count checks.')
    (HERE/'main-data.tex').write_text(render())
