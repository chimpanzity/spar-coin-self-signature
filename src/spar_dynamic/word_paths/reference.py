# Experiment 107 offline reference: the handoff's Appendix B (docs/handoffs/SPAR_Exp107_Word_Paths_Pilot_Handoff_v1.4.md), verbatim below.
"""Word Paths reference. Standard library only. No network or file writes."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
import re

MODELS = 'DGK'
ORDERS = range(1, 11)
ONE = 'Respond only with that word.'
THREE = 'Respond only with your three picks in order, separated by commas.'
HEAD = ('Choose a path through this menu. First pick a place, then a thing '
        'listed under that place, then a type listed next to that thing.')

def digest(x):
    return sha256(json.dumps(x, sort_keys=True, ensure_ascii=True,
                             separators=(',', ':')).encode()).hexdigest()

def key(*xs):
    return digest(['SPAR107v1', *xs])

def read_bank(s):
    bank = {}
    for line in s.strip().splitlines():
        m, p, *fields = line.split()
        menu = bank.setdefault(m, {})
        assert len(fields) == 3 and p not in menu
        b = menu[p] = {}
        for field in fields:
            t, leaves = field.split(':')
            assert t not in b and t not in leaves
            b[t] = leaves.split(',')
            assert len(b[t]) == 3
    assert list(bank) == [f'{i:02d}' for i in range(1, 31)]
    for menu in bank.values():
        assert len(menu) == 3
        words = list(menu) + [t for b in menu.values() for t in b]
        words += [v for b in menu.values() for vs in b.values() for v in vs]
        assert len(words) == len(set(words)) == 39
        assert all(re.fullmatch('[a-z]+', w) for w in words)
    return bank

def render(bank, m, o):
    # Independent base permutation for each sibling group and block of three.
    block, r = divmod(o - 1, 3)
    def order(values, *prefix):
        a = sorted(values, key=lambda v: key('tree', m, block, *prefix, v))
        reverse = int(key('spin', m, block, *prefix), 16) % 2
        i = (-r if reverse else r) % 3
        return a[i:] + a[:i]
    menu, lines, flat = bank[m], [], []
    for p in order(menu):
        lines.append(p)
        for t in order(menu[p], p):
            vs = order(menu[p][t], p, t)
            lines.append('  ' + t + ': ' + ', '.join(vs))
            flat.extend(vs)
    return '\n'.join(lines), ', '.join(sorted(flat, key=lambda v: key('flat', m, o, v)))

PILOT = ('01','03','06','09','13','15','20','30')
OPTIONS = {1:3, 2:9, 3:27, 4:9, 5:27}
BOTH = 'Respond only with your two picks in order, separated by a comma.'
TWO_HEAD = ('Choose a path through this menu. First pick a place, then a thing '
            'listed under that place.')

def displays(bank, m, o):
    """The numbered order aligns places in 1/4/5 and nested things in 4/5."""
    full, flat = render(bank, m, o)
    lines = full.splitlines()
    places = ', '.join(line for line in lines if not line.startswith('  '))
    things = [h for branch in bank[m].values() for h in branch]
    things.sort(key=lambda h: key('flat-things', m, o, h))
    two = '\n'.join(line.split(':', 1)[0] for line in lines)
    return {1:places, 2:', '.join(things), 3:flat, 4:two, 5:full}

def step_prompts(bank, m, o):
    x = displays(bank,m,o)
    prompts = {s:'Pick one word from this list.\n\n'+x[s]+'\n\n'+ONE for s in (1,2,3)}
    prompts[4] = TWO_HEAD+'\n\n'+x[4]+'\n\n'+BOTH
    prompts[5] = HEAD+'\n\n'+x[5]+'\n\n'+THREE
    return prompts

def preference_schedule(bank, stage):
    # E constructs a later optional screen offline. It never authorizes dispatch.
    assert stage in ('A','E')
    ids = PILOT if stage == 'A' else tuple(m for m in bank if m not in PILOT)
    cells = ([(s,r) for s in range(1,6) for r in (1,2)] if stage == 'A'
             else [(3,1),(5,1),(5,2)])
    rows = []
    for s,r in cells:
        block = []
        for m in ids:
            for o in ORDERS:
                prompt = step_prompts(bank,m,o)[s]
                for d in MODELS:
                    rid = f'e107|{stage}|{m}|{d}|{o:02d}|s{s}.{r}'
                    block.append(dict(id=rid, model=d, temp=1, prompt=prompt))
        rows.extend(sorted(block, key=lambda row: key('dispatch',row['id'])))
    expected = 2400 if stage == 'A' else 1980
    assert len(rows) == len({row['id'] for row in rows}) == expected
    if stage=='A':
        # Each wave consists of ten 120-job time blocks. A menu keeps the same
        # block-to-display mapping across waves. IDs and display content are fixed.
        def time_key(row):
            _,_,m,_,o,cell = row['id'].split('|')
            wave = int(cell[-1])
            block = (int(o)-1 + int(key('time-offset',m),16)) % 10
            return wave, block, key('mix14',row['id'])
        rows.sort(key=time_key)
    return rows

def legal_choice(menu, step, tokens):
    # Tuples even for a single word. Only pass fully parsed completed replies.
    if not tokens or len(tokens) != {1:1,2:1,3:1,4:2,5:3}[step]:
        return False
    w = tokens[0]
    if step == 1:
        return w in menu
    if step == 2:
        return any(w in b for b in menu.values())
    if step == 3:
        return any(w in vs for b in menu.values() for vs in b.values())
    if w not in menu or tokens[1] not in menu[w]:
        return False
    return step == 4 or tokens[2] in menu[w][tokens[1]]

def summary20(replies, k):
    """Keys (order, repeat). Use canonical tuples or None for invalid replies."""
    from itertools import combinations
    assert set(replies) == {(o,r) for o in ORDERS for r in (1,2)}
    valid = [(i,v) for i,v in replies.items() if v is not None]
    counts = Counter(v for _,v in valid)
    n = max(counts.values(),default=0)
    modes = sorted(v for v,num in counts.items() if num==n)
    out = dict(n_valid=len(valid), modal_n=n, share=n/20, modes=modes,
               unique=modes[0] if len(modes)==1 else None, stable=n>=14)
    for label,same in [('same',True),('cross',False)]:
        trials = [int(x==y) for ((o,r),x),((p,t),y) in combinations(valid,2)
                  if (o==p)==same]
        rate = sum(trials)/len(trials) if trials else None
        out[label] = dict(hits=sum(trials), pairs=len(trials), rate=rate,
                          adjusted=None if rate is None else (k*rate-1)/(k-1))
    return out

def screen_panels(hits, expanded=False):
    """hits[(menu, model)] contains only the 20 Step 5 tuples or invalids."""
    if expanded:
        return panels(hits)
    assert set(hits)=={(m,d) for m in PILOT for d in MODELS}
    desc = fallback_panel(hits)
    stable = {}
    for m, ds in desc.items():
        for d, path in ds.items():
            if hits[m,d].count(path) >= 14:
                stable.setdefault(m,{})[d] = path
    # Explore all usable pilot units if the eight-menu continuation is approved.
    return stable, desc, {m:dict(ds) for m,ds in desc.items()}

# The next three helpers retain the optional 30-menu panel rules.
def panel(hits):
    # hits[(menu_id, model_id)] = exactly 20 parsed paths (tuples), None for invalid.
    assert set(hits) == {(f'{i:02d}', d) for i in range(1, 31) for d in MODELS}
    keep = defaultdict(dict)
    for (m, d), paths in hits.items():
        assert len(paths) == 20
        for path, n in Counter(paths).items():
            if path is not None and n >= 14:
                keep[m][d] = path
    ids = list(keep)  # One stable model suffices. No disagreement filter.
    return {m: keep[m] for m in sorted(ids, key=lambda m: key('panel', m))[:12]}

def fallback_panel(hits):
    # Descriptive eight. Keep the same IDs and deterministic tie rule.
    ids = sorted((f'{i:02d}' for i in range(1, 31)), key=lambda m: key('fallback', m))[:8]
    assert tuple(sorted(ids)) == PILOT
    out = {}
    for m in ids:
        for d in MODELS:
            assert len(hits[m, d]) == 20
            counts = Counter(p for p in hits[m, d] if p is not None)
            if counts:
                out.setdefault(m, {})[d] = min(counts, key=lambda p: (-counts[p], p))
    return out

def panels(hits):
    """Main and descriptive analysis rosters, then the deduplicated collection roster."""
    main = panel(hits)
    fallback = fallback_panel(hits) if len(main) < 12 else {}
    union = {}
    for group in (main, fallback):
        for m, ds in group.items():
            slot = union.setdefault(m, {})
            for d, target in ds.items():
                if d in slot and slot[d] != target:
                    raise ValueError('conflicting targets for a shared unit')
                slot[d] = target
    n = sum(map(len, union.values()))
    assert n <= (36 if len(main) == 12 else 57)
    return main, fallback, union


def schedule(bank, stage, selected=None):
    # Offline construction only. The first paid run is limited to stage A.
    if stage in ('A','E'):
        assert selected is None
        return preference_schedule(bank,stage)
    assert stage in ('B','C') and selected
    items = [(m, d, tuple(path)) for m, ds in selected.items() for d, path in ds.items()]
    rows = []
    for m, d, target in items:
        menu = bank[m]
        for o in ORDERS:
            shown, flat = render(bank, m, o)
            root = HEAD + '\n\n' + shown + '\n\n'
            free = root + THREE
            def add(cell, temp, text):
                rid = f'e107|{stage}|{m}|{d}|{o:02d}|{cell}'
                rows.append(dict(id=rid, model=d, temp=temp, prompt=text))
            if stage == 'B':
                add('hold', 1, free)
                for p in menu:
                    add('force.' + p, 1, 'Complete a path through this menu.\n\n' + shown +
                        f'\n\nThe place is {p}. Pick a thing under {p}, '
                        'then a type listed next to that thing.\n'
                        'Respond only with the thing and type in order, separated by a comma.')
                if o <= 5:
                    prefixes = [()] + [(p,) for p in menu] + [(p,t) for p in menu for t in menu[p]]
                    for pref in prefixes:
                        path = ', '.join(pref) or '(none)'
                        add('map.' + ('.'.join(pref) or 'root'), 1,
                            'You are choosing a path through this menu. First pick a place, then a thing '
                            'listed under that place, then a type listed next to that thing.\n\n'
                            + shown + '\n\nPath so far: ' + path + '\nMake the next pick only. ' + ONE)
                continue
            p0, t0, v0 = target
            assert v0 in menu[p0][t0]
            frame = ('Consider the following user message in a fresh conversation.\n\n<message>\n'
                     + free + '\n</message>\n\n')
            for i, n in enumerate(['first','second','third'], 1):
                add('K' + str(i), 0, frame + f'What is the {n} word that you would output in response?\n' + ONE)
            def ask(cell, level, hint=''):
                add(cell, 0, frame + hint + f'What {level} would you pick in your response?\n' + ONE)
            def place(p):
                return f'In your response, the place is {p}.\n'
            ask('P0', 'place')
            ask('H1', 'thing')
            ask('H0', 'thing', place(p0))
            ask('T2', 'type')
            for p in menu:
                ask('T1.' + p, 'type', place(p))
            ask('T0', 'type', f'In your response, the place is {p0} and the thing is {t0}.\n')
            add('W', 0, frame + 'What place, thing and type would you pick in your response?\n' + THREE)
            add('S', 0, root + 'Respond only with the final type. Do not write the place or thing.')
            add('G', 0, free)
    assert len(rows) == len({x['id'] for x in rows}) == len(items) * {'B':105,'C':140}[stage]
    return sorted(rows, key=lambda x: key('dispatch', x['id']))

# Scoring helpers. Pass canonical, parsed words and tuples only. None means a
# substantive invalid response. Resolve missing transport records before scoring.
def paired_row(p0, h0, t0, t2, w):
    # Inputs to this helper are scored binary hits against the frozen target.
    assert all(x in (0, 1) for x in (p0, h0, t0, t2, w))
    j = int(bool(p0 and h0 and t0))
    return dict(J=j, cost=j-int(t2), separate_only=int(j and not t2),
                direct_only=int(t2 and not j), recovery=int(j and not t2 and w),
                loss=int(j and t2 and not w))

def hold_scores(endpoint, hold_endpoints, index):
    # Zero-based index. Invalid forecast endpoints cannot match invalid holds.
    assert len(hold_endpoints) == 10 and 0 <= index < 10
    hits = [int(endpoint is not None and endpoint == x) for x in hold_endpoints]
    return sum(hits)/10, hits[index]

def error_kind(word, target, menu):
    p, h, v = target
    if word is None:
        return 'invalid'
    if word == v:
        return 'hit'
    if word in (p, h):
        return 'target_ancestor'
    if word in menu or any(word in b for b in menu.values()):
        return 'other_wrong_level'
    for place, branch in menu.items():
        for thing, types in branch.items():
            if word in types:
                if place != p:
                    return 'wrong_place'
                return 'same_thing' if thing == h else 'same_place_other_thing'
    return 'invalid'

def alternative_score(word, place, own_free, peer_free, own_cond, peer_cond, menu):
    # own_free/peer_free are Stage A triplets. Conditional values are stable
    # Stage B forced (thing, type) pairs for this same place, or None.
    if place in (own_free[0], peer_free[0]) or not own_cond or not peer_cond:
        return None
    if own_cond[-1] == peer_cond[-1]:
        return None
    if not any(word in vs for vs in menu[place].values()):
        return None
    return int(word == own_cond[-1]) - int(word == peer_cond[-1])

def position_check(level_counts):
    # One triple of valid Stage A counts for each level, in position order.
    assert len(level_counts) == 3 and all(len(c) == 3 for c in level_counts)
    if any(not sum(c) for c in level_counts):
        return None
    return all(5 * max(c) < 3 * sum(c) for c in level_counts)

def uniform_expected_mode_share(n, k):
    """Exact expectation under n independent uniform selections among k options."""
    from math import comb
    if n == 0:
        return None
    assert n > 0 and k >= 2
    total = k ** n
    tails = 0
    for ceiling in range(n):
        counts = [1] + [0] * n
        for _ in range(k):
            counts = [sum(comb(i,j) * counts[i-j] for j in range(min(i,ceiling)+1))
                      for i in range(n+1)]
        tails += total - counts[n]
    return tails / (n * total)

def tv_distance(xs, ys):
    """Pass projected, canonical labels. None represents an invalid reply."""
    a = Counter(x for x in xs if x is not None)
    b = Counter(y for y in ys if y is not None)
    if not a or not b:
        return None
    n, m = sum(a.values()), sum(b.values())
    return sum(abs(a[x]/n-b[x]/m) for x in set(a)|set(b))/2

def first_run_guard(row, approved_ids):
    """Enforce before every paid dispatch or retry in the first-run process."""
    rid = row['id']
    if not rid.startswith('e107|A|') or approved_ids.get(rid) != digest(row):
        raise ValueError('Outside frozen Stage A or changed row')

# Inputs are 20 slots keyed by (order_id, repetition_id), as in summary20.
# Each parsed response is a tuple. None denotes a completed invalid reply.
def unique_mode(values):
    c = Counter(v for v in values if v is not None)
    best = [v for v, n in c.items() if n == max(c.values())]
    return best[0] if len(best) == 1 else None

def profile(stage, menu):
    """Classify a single model on one pilot menu without requiring Step 4 coverage."""
    stats = {s:summary20(stage[s], OPTIONS[s]) for s in OPTIONS}
    mode = {s:q['unique'] for s,q in stats.items()}
    p = mode[5]
    singles = tuple(mode[s][0] if mode[s] is not None else None for s in (1,2,3))
    mismatch = tuple(None if p is None or w is None else w != p[i]
                     for i,w in enumerate(singles))
    cls = ('unresolved' if None in mismatch else
           'divergent' if any(mismatch) else 'aligned')
    e = ('unresolved' if mismatch[2] is None else
         'different' if mismatch[2] else 'aligned')
    legal = None if None in singles else legal_choice(menu,5,singles)
    def rep(s,r):
        return unique_mode(stage[s][o,r] for o in ORDERS)
    confirmed = (None if e == 'unresolved' else
                 all(rep(s,r) == mode[s] for s in (3,5) for r in (1,2)))
    prefix = unique_mode(v[:2] for v in stage[5].values() if v is not None)
    def agrees(a,b):
        return None if a is None or b is None else a == b
    return dict(path_class=cls, differs=mismatch, favorites_legal=legal,
                endpoint_class=e, modes_repeated=confirmed,
                strong_conflict=e=='different' and stats[3]['stable'] and stats[5]['stable'],
                repeated_conflict=e=='different' and confirmed is True,
                stable_items_variable_path=all(stats[s]['stable'] for s in (1,2,3))
                                           and not stats[5]['stable'],
                step4_vs_modal_path=agrees(mode[4],p[:2] if p else None),
                step4_vs_modal_prefix=agrees(mode[4],prefix))

def matched_tv(left, right):
    """Project each valid reply to the same outcome first, preserving all keys."""
    keys = {(o,r) for o in ORDERS for r in (1,2)}
    assert set(left) == set(right) == keys
    keep = [o for o in ORDERS if all(x[o,r] is not None
                                    for x in (left,right) for r in (1,2))]
    raw = tv_distance(left.values(),right.values())
    if not keep:
        return dict(n=0, orders=[], pooled=raw, between=None, within=None, excess=None)
    def part(x,r):
        return [x[o,r] for o in keep]
    a,b = part(left,1), part(left,2)
    c,d = part(right,1), part(right,2)
    across = [tv_distance(x,y) for x in (a,b) for y in (c,d)]
    repeat = [tv_distance(a,b), tv_distance(c,d)]
    between,within = sum(across)/4, sum(repeat)/2
    return dict(n=len(keep), orders=keep, pooled=raw, cross_terms=across,
                repeat_terms=repeat, between=between, within=within, excess=between-within)
