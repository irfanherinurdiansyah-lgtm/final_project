"""Run the notebook's 120 CV runs in parallel (one run per process, each single-threaded).
Uses the definition cells of the notebook verbatim; writes OUTPUT/cv_progress.csv in the
same format/order the notebook would, so the notebook then resumes (RESUME=True) from it.
usage: parallel_runs.py NOTEBOOK WORKERS [--fast] [--only KEY_SUBSTR] [--output DIR]"""
import os, sys, json, time, argparse, multiprocessing as mp
for v in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:
    os.environ[v] = '1'
import matplotlib; matplotlib.use('Agg')

ap = argparse.ArgumentParser()
ap.add_argument('notebook'); ap.add_argument('workers', type=int)
ap.add_argument('--fast', action='store_true'); ap.add_argument('--only', nargs='*')
ap.add_argument('--output'); ap.add_argument('--estimate')
a = ap.parse_args()

nb = json.load(open(a.notebook))
DEF_CELLS = [3, 5, 9, 11, 13, 15, 17, 19, 21, 23]
G = {'__name__': 'nbdefs'}
for i in DEF_CELLS:
    src = ''.join(nb['cells'][i]['source'])
    if i == 3:
        assert 'FAST_MODE = ' in src
        import re
        src = re.sub(r'^FAST_MODE = \w+', f'FAST_MODE = {a.fast}', src, flags=re.M)
        if a.output:
            src = re.sub(r"^OUTPUT = Path\('[^']*'\)", f"OUTPUT = Path({a.output!r})", src, flags=re.M)
    src = src.replace('plt.show()', 'plt.close("all")')
    exec(compile(src, f'cell{i}', 'exec'), G)
import pandas as pd
print('FAST_MODE', G['FAST_MODE'], 'K', G['K'], 'N_TRIALS', G['N_TRIALS'], 'OUTPUT', G['OUTPUT'], flush=True)

KEYS = ['Dataset', 'Scenario', 'Model', 'Variant']
trees, models, splits = G['trees'], G['models'], G['splits']
order = []  # canonical notebook loop order
for dataset in splits:
    for scenario in ['Original', 'SMOTE']:
        for name in models:
            vs = ['Baseline','RFECV','RFECV + GridSearchCV','RFECV + Optuna'] if name in trees else ['Baseline','GridSearchCV','Optuna']
            order += [(dataset, scenario, name, v) for v in vs]
progress = G['OUTPUT'] / 'cv_progress.csv'
records = pd.read_csv(progress).to_dict('records') if progress.exists() else []
done = {tuple(r[k] for k in KEYS) for r in records}
todo = [k for k in order if k not in done]
if a.only:
    todo = [k for k in todo if all(s in ' | '.join(k) for s in a.only)]
# longest-first scheduling, using a previous run's timings as estimate
est = {}
if a.estimate and os.path.exists(a.estimate):
    e = pd.read_csv(a.estimate)
    est = {tuple(r[k] for k in KEYS): r['Seconds'] for r in e.to_dict('records')}
todo.sort(key=lambda k: -est.get(k, 0))
print(f'{len(done)} done, {len(todo)} to run with {a.workers} workers', flush=True)

def work(key):
    X, _, y, _ = splits[key[0]]
    _, stats = G['run_variant'](X, y, key[2], key[1], key[3])
    return key, stats

def save():
    pos = {k: i for i, k in enumerate(order)}
    rs = sorted(records, key=lambda r: pos[tuple(r[k] for k in KEYS)])
    tmp = progress.with_suffix('.tmp')
    pd.DataFrame(rs).to_csv(tmp, index=False); os.replace(tmp, progress)

if todo:
    t0 = time.time()
    ctx = mp.get_context('fork')
    with ctx.Pool(a.workers, maxtasksperchild=1) as pool:
        for n, (key, stats) in enumerate(pool.imap_unordered(work, todo, chunksize=1), 1):
            records.append(dict(zip(KEYS, key), **stats)); save()
            print(f'[{time.strftime("%H:%M:%S")}] {len(done)+n}/{len(order)} {key} F1={stats["CV_F1"]:.4f} '
                  f'{stats["Seconds"]/60:.1f} min (elapsed {(time.time()-t0)/3600:.2f} h)', flush=True)
print('ALL DONE' if len(records) >= len(order) else 'PARTIAL', flush=True)
