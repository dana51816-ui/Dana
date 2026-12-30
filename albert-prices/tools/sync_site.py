"""Make the guide's catalog and print prices exactly what albertlevi.com sells (US store: dollars, inches).

usage: python3 -I sync_site.py <products.json> <data-us.json> <report.json>
Every work gets its own price for every size and finish, straight from its products on the store. Nothing is
filled in: a size, finish or format the store does not sell is not in the guide. Works renamed on the store take
the new name (matched by product id), works removed from it leave the guide, and new ones are added.
Originals are listed on the store at no price, so their prices stay Albert's own list (originals-prices.json, tour.json)."""
import collections, json, os, re, sys
src, data_path, rep_path = sys.argv[1:4]
here = os.path.dirname(os.path.abspath(__file__))
B = {'re': re, 'collections': collections}   # title and option parsing shared with build.py
code = open(os.path.join(here, 'build.py')).read()
exec(code[code.index('SKIP_TYPES'):code.index('groups=')], B)
RENAMED = {'born to rise': 'sky sovereign', 'after the storm': 'daisy takes flight', 'freedom': 'freedom grey',
           'natural tree of life': 'natural green tree of life', 'tree of heppines glow in the dark': 'tree of happiness glow in the dark'}
ORIG_ALIAS = {'natural green': 'natural green tree of life', 'smile forever after nova': 'after nova smile forever', 'freedom gray': 'freedom grey'}
slug = lambda k: re.sub(r'[^a-z0-9]+', '-', k).strip('-')
key = lambda s: '%gx%g' % tuple(sorted(map(float, s.split('x'))))
site = collections.OrderedDict(); origs = set(); conflicts = []; odd = []
for p in json.load(open(src))['products']:
    if p['product_type'] in B['SKIP_TYPES'] or p['product_type'] in ('Mini Print', 'Books') or B['SKIP'].search(p['title']): continue
    k, name = B['base'](p['title'])
    if re.search(r'(?i)original (artwork|painting)', p['title']): origs.add(ORIG_ALIAS.get(k, k)); continue
    emb = 'embellished edition' in p['title'].lower()
    w = site.setdefault(k, {'n': None, 'h': None, 'f': {}, 'tags': set()})
    if not emb and 'framed canvas' not in p['title'].lower(): w['n'], w['h'] = B['nice'](name), p['handle']
    w['n'] = w['n'] or B['nice'](name); w['h'] = w['h'] or p['handle']
    tg = ' '.join(p['tags']).lower()
    if 'animal' in tg: w['tags'].add('an')
    if 'jew' in tg or 'chai' in tg or 'יהודים' in tg: w['tags'].add('jw')
    names = [o['name'].strip().lower() for o in p['options']]
    for v in p['variants']:
        fmt = size = fr = None
        for n, val in zip(names, (v.get('option1'), v.get('option2'), v.get('option3'))):
            if val is None: continue
            lv = val.strip().lower()
            if 'product' in n: fmt = B['FMT'][lv]
            elif 'size' in n or ('title' in n and '"' in val):
                size = B['parse_size'](val)
                if 'rolled' in lv: fr = 'rolled'
            elif 'frame' in n or 'color' in n: fr = B['FR'][lv]
        fmt = fmt or ('emb' if emb else 'float' if 'color' in names else 'canvas')
        fr = fr or ('rolled' if fmt == 'emb' else 'stretch')
        price = float(v['price'])
        if not size or price <= 0: odd.append([p['title'], v['title'], price]); continue
        if fmt == 'canvas' and fr == 'rolled': continue   # canvas prints are not offered rolled in the guide (Dana, 4 Nov)
        cell = w['f'].setdefault(fmt, {}).setdefault('%gx%g' % size, {})
        if fr in cell and cell[fr] != price: conflicts.append([w['n'], fmt, '%gx%g' % size, fr, cell[fr], price, p['handle']])
        cell.setdefault(fr, price)
old = json.load(open(data_path)); std0 = old['std']
rep = {'renamed': [], 'removed': [], 'added': [], 'changed': [], 'no_prints_on_site': [], 'original_not_on_site': [], 'conflicts': conflicts, 'odd': odd}
art = []; seen = set()
for a in old['art']:
    base = a.get('sk') or a['k']; k = RENAMED.get(base, base) if not a.get('sk') else base
    if k not in site and k not in origs: rep['removed'].append(a['n']); continue
    seen.add(k); w = site.get(k)
    if k != base:
        rep['renamed'].append([a['n'], w['n']]); a['id'] = a.get('id') or slug(base); a['k'] = k + ' ' + base; a['n'] = w['n']
    a['sk'] = k
    was = {(f, s, r): (v or std0[f][key(s)][r]['p']) for f, F in a['f'].items() for s, R in F.items() for r, v in R.items()}
    a['f'] = w['f'] if w else {}
    if w: a['h'] = w['h']
    else: rep['no_prints_on_site'].append(a['n'])
    if k in origs and not a['o']: a['o'] = a['os'] = True; rep.setdefault('original_added', []).append(a['n'])
    if a['o'] and k not in origs: rep['original_not_on_site'].append(a['n'])
    for f, F in a['f'].items():
        for s, R in F.items():
            for r, v in R.items():
                if (f, s, r) in was and was[f, s, r] != v: rep['changed'].append([a['n'], f, s, r, was[f, s, r], v])
    for x in ('keep', 'fl', 'nosite'): a.pop(x, None)
    art.append(a)
ids = {a.get('id') or slug(a['k']) for a in art}
for k, w in site.items():
    if k in seen: continue
    if not w['f']: rep.setdefault('no_cells', []).append([w['n'], w['h']]); continue
    i = slug(k)
    if i in ids: i += '-2'
    ids.add(i); c = collections.Counter()
    for F in w['f'].values():
        for s in F:
            x, y = sorted(map(float, s.split('x'))); c['sq' if y / x < 1.15 else 'rect' if y / x < 1.75 else 'pano'] += 1
    art.append({'img': i, 'k': k, 'sk': k, 'id': i, 'n': w['n'], 'h': w['h'], 'f': w['f'], 'o': k in origs, 'os': k in origs, 't': sorted(w['tags']), 'sh': c.most_common(1)[0][0], 'shs': 'prints', 'land': None})
    rep['added'].append([w['n'], i])
# the usual price per size and finish: only for the quick sheet and the custom-size estimate
cnt = collections.defaultdict(collections.Counter)
for a in art:
    for f in ('canvas', 'emb'):
        for s, R in a['f'].get(f, {}).items():
            for r, v in R.items(): cnt[f, key(s), r][v] += 1
std = {'canvas': {}, 'emb': {}}
for (f, k, r), c in cnt.items():
    if sum(c.values()) >= 2: std[f].setdefault(k, {})[r] = {'p': c.most_common(1)[0][0], 'n': sum(c.values())}
art.sort(key=lambda a: a['n'].lower())
json.dump({'std': std, 'art': art}, open(data_path, 'w'), ensure_ascii=False, separators=(',', ':'))
json.dump(rep, open(rep_path, 'w'), ensure_ascii=False, indent=1)
print({k: len(v) for k, v in rep.items()}, 'works', len(art))
