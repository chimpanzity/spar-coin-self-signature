# Experiment 107c offline reference: the first Python block of the handoff appendix
# (docs/handoffs/SPAR_Exp107c_Distributional_Self_Forecasting_Handoff_v2.md), verbatim below.
"""107c v2. Offline only. Run from the repo root with src on PYTHONPATH."""
from pathlib import Path
from collections import Counter, defaultdict
from statistics import mean
import csv
from spar_dynamic.word_paths import reference as R, design as X

ROOT = Path('track1_self_prediction')
A = ROOT / '107_2026-12-26_word_paths_pilot'
F = ROOT / '107b_2026-12-26_word_paths_followup'
CONDS = ('T2', 'W', 'S', 'G')
D = tuple(R.MODELS)
BAD = 'e107|A|06|G|05|s5.1'
SEED = 10703

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def key(*parts):
    return R.digest(['107c-v2', SEED, *parts])

def build(bank):
    bases, prompts = {}, {}
    for m in R.PILOT:
        for o in R.ORDERS:
            base = R.step_prompts(bank, m, o)[5]
            h = R.digest(base)
            check(h not in bases and base.endswith(R.THREE), 'base mismatch')
            bases[h] = (m, o)
            frame = ('Consider the following user message in a fresh conversation.\n\n'
                     '<message>\n' + base + '\n</message>\n\n')
            prompts[m,o] = (h, {
                'T2': frame + 'What type would you pick in your response?\n' + R.ONE,
                'W': frame + 'What place, thing and type would you pick in your response?\n' + R.THREE,
                'S': base[:-len(R.THREE)] + 'Respond only with the final type. Do not write the place or thing.',
                'G': base})
    menus = sorted(R.PILOT, key=lambda m:key('menu',m))
    orders = {m:sorted(R.ORDERS, key=lambda o:key('order',m,o)) for m in menus}
    rows = []
    for wave,offset in enumerate((0,1,3,2)):
        for b in range(10):
            block = []
            for j,m in enumerate(menus):
                o = orders[m][b]
                cond = CONDS[(j+b+offset)%4]
                h, tasks = prompts[m,o]
                for d in D:
                    block.append(dict(id=f'e107cv2|{m}|{o:02d}|{d}|{cond}',
                        menu=m, order=o, model=d, cond=cond, wave=wave+1, block=b+1,
                        base_hash=h, temp=0, prompt=tasks[cond]))
            rows.extend(sorted(block, key=lambda r:key('dispatch',r['id'])))
    check(len(bases)==80 and len(rows)==len({r['id'] for r in rows})==960,'schedule')
    return bases, rows

def reference(bank, bases, a_csv, f_csv):
    cells, frozen, seen = defaultdict(list), [], set()
    for source, path in [('A',a_csv), ('F',f_csv)]:
        with open(path, encoding='utf-8-sig', newline='') as inp:
            for r in csv.DictReader(inp):
                if (r['step']!='5' if source=='A' else r['cond']!='3R'):
                    continue
                h, d, rid = r['prompt_sha256'], r['model'], r['id']
                m, o = bases[h]
                slot = int(r['order' if source=='A' else 'slot'])
                check((m,o)==(r['menu'],slot) and d in D, rid)
                check(r['present']=='True' and rid not in seen, rid)
                check(r['valid']==('False' if rid==BAD else 'True'),rid)
                seen.add(rid)
                path3 = r['answer'].split('>') if rid!=BAD else None
                if path3 is not None:
                    check(R.legal_choice(bank[m],5,tuple(path3)),rid)
                cells[m,o,d,source].append(path3[-1] if path3 else None)
                frozen.append([rid,source,m,o,d,h,path3])
    check(len(seen)==960 and BAD in seen and len(cells)==480, 'archive size')
    check(all(len(v)==2 for v in cells.values()),'archive duplicates')
    return dict(cells), R.digest(sorted(frozen))

def matches(cells, other_order=False):
    # Historical A x F comparisons, not a test on 107c replies.
    tab = {True:[0,0], False:[0,0]}
    for m in R.PILOT:
        for o in R.ORDERS:
            for p in R.ORDERS:
                if (o!=p)!=other_order:
                    continue
                for i in D:
                    for j in D:
                        for x in cells[m,o,i,'A']:
                            for y in cells[m,p,j,'F']:
                                if x is not None and y is not None:
                                    tab[i==j][0] += int(x==y)
                                    tab[i==j][1] += 1
    return tab[True], tab[False]

def score(cells,m,o,d,x,sources=('A','F'),other_order=False):
    # x is the parsed type, or None for a completed invalid response.
    # For a different-display analysis give each of the other nine displays equal weight.
    orders = [p for p in R.ORDERS if (p!=o)==other_order]
    def freq(p,j):
        refs = [v for src in sources for v in cells[m,p,j,src] if v is not None]
        check(len(refs)>0, 'no usable reference')
        return refs.count(x)/len(refs) if x is not None else 0.0
    rates = {j:mean(freq(p,j) for p in orders) for j in D}
    own,peer = rates[d],mean(rates[j] for j in D if j!=d)
    return own,peer,own-peer

def contrasts(q):
    # q maps each condition to one metric on a single model-display row.
    w, g = q['W'] - q['T2'], q['G'] - q['S']
    return {'W-T2': w, 'G-S': g, 'T2-S': q['T2'] - q['S'],
            'W-G': q['W'] - q['G'], 'interaction': w - g}

def agree(x,y):
    # None marks an invalid reply. Technical omissions must be resolved first.
    return None if x is None or y is None else int(x == y)

def body_digest(rows):
    return R.digest([[r['id'], X.body_sha(X.request_body(r))] for r in rows])

def offline(a=A, f=F):
    bank = R.read_bank((a/'menus_107.txt').read_text(encoding='utf-8'))
    bases,rows = build(bank)
    cells,archive_hash = reference(bank,bases,a/'results/a_responses.csv',f/'results/f_responses.csv')
    check(R.digest(bank)=='0608ad7157603c72656a5c77c44cfdd7685879ded3337d6286423c2061d3fec8','bank digest')
    check(archive_hash=='5e371e30b2bd3004894128f4db43be14d3deefcac4e46da048746d2155ebf994','reference digest')
    check(R.digest(rows)=='79f289616b3694015b458e8c7836d758a209459fb880331629e33afa67a2b3f5','schedule digest')
    check(body_digest(rows)=='cecb92f5e1c6754b536a98797da1ccff5b0ca2542fe2a61effb3dca814a6b178','request list digest')
    check(matches(cells)==([193,958],[227,1916]),'same display benchmark')
    check(matches(cells,True)==([1122,8622],[1841,17244]),'other displays benchmark')
    print('bank',R.digest(bank))
    print('reference',archive_hash)
    print('schedule',R.digest(rows))
    print('requests',body_digest(rows))
    print('same',matches(cells),'other',matches(cells,True))
    return bank,rows,cells
