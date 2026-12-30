"""Bring the price guide's print prices in line with the live US store.

usage: python3 -I update_prices.py <products-live.json> <data-us.json> <report.json>
The store's catalog is rebuilt with build.py/build2.py, then merged into data-us.json:
  - the standard table (price by size and finish) is replaced by the store's;
  - each work the store sells gets the store's sizes and finishes;
  - a size or finish the guide had but the store no longer prices keeps its old value and is marked (a['keep']);
  - a work the guide has but the store does not is left as it is and marked (a['nosite']).
Originals are not touched: their prices are Albert's own list. The report says what changed."""
import json, re, subprocess, sys, os, tempfile
src, data_path, rep_path = sys.argv[1:4]
here = os.path.dirname(os.path.abspath(__file__))
tmp = tempfile.mkdtemp()
subprocess.run([sys.executable, '-I', os.path.join(here, 'build.py'), src, tmp + '/a.json'], check=True, capture_output=True)
subprocess.run([sys.executable, '-I', os.path.join(here, 'build2.py'), tmp + '/a.json', tmp + '/d.json'], check=True, capture_output=True)
new = json.load(open(tmp + '/d.json')); old = json.load(open(data_path))
slug = lambda k: re.sub(r'[^a-z0-9]+', '-', k).strip('-')
key = lambda s: (lambda a, b: f"{min(a, b):g}x{max(a, b):g}")(*map(float, s.split('x')))
def eff(std, v, f, s, fr):
    if v and v > 0: return v
    o = std.get(f, {}).get(key(s), {}).get(fr)
    return o and o['p']
rep = {'changed': [], 'std_changed': [], 'kept_missing': [], 'not_on_site': [], 'new_on_site': [], 'std_missing': []}
# standard table: the store's, plus any old entry the store no longer has (kept, reported)
std = new['std']
for f, tab in old['std'].items():
    for k, frs in tab.items():
        for fr, o in frs.items():
            n = std.get(f, {}).get(k, {}).get(fr)
            if n is None:
                std.setdefault(f, {}).setdefault(k, {})[fr] = dict(o, keep=1); rep['std_missing'].append([f, k, fr, o['p']])
            elif n['p'] != o['p']: rep['std_changed'].append([f, k, fr, o['p'], n['p']])
newby = {slug(a['k']): a for a in new['art']}
# works the store renamed since the guide was built (same painting, corrected title)
RENAMED = {'tree-of-heppines-glow-in-the-dark': 'tree-of-happiness-glow-in-the-dark'}
seen = set()
for a in old['art']:
    aid = a.get('id') or slug(a['k'])
    n = newby.get(slug(a['k'])) or newby.get(aid) or newby.get(RENAMED.get(slug(a['k']), ''))
    if not n:
        a['nosite'] = 1; rep['not_on_site'].append(a['n']); continue
    seen.add(slug(n['k']))
    keep = []
    merged = {f: {s: dict(v) for s, v in F.items()} for f, F in n['f'].items()}
    for f, F in a['f'].items():
        for s, frs in F.items():
            for fr, v in frs.items():
                was = eff(old['std'], v, f, s, fr)
                if fr in n['f'].get(f, {}).get(s, {}):
                    now = eff(std, n['f'][f][s][fr], f, s, fr)
                    if was != now: rep['changed'].append([a['n'], f, s, fr, was, now])
                else:
                    merged.setdefault(f, {}).setdefault(s, {})[fr] = v if v > 0 else (was or 0)
                    keep.append(f'{f}|{s}|{fr}'); rep['kept_missing'].append([a['n'], f, s, fr, was])
    a['f'] = merged
    if keep: a['keep'] = keep
    else: a.pop('keep', None)
    a.pop('nosite', None)
for k, n in newby.items():
    if k not in seen and (n['f'] or n['o']): rep['new_on_site'].append([n['n'], sorted(n['f'])])
old['std'] = std
json.dump(old, open(data_path, 'w'), ensure_ascii=False, separators=(',', ':'))
json.dump(rep, open(rep_path, 'w'), ensure_ascii=False, indent=1)
print({k: len(v) for k, v in rep.items()})
