# Experiment 107d offline reference: the Python block of the handoff appendix
# (docs/handoffs/SPAR_Exp107d_Word_Paths_Hidden_Step_Final_Handoff.md), verbatim below.
"""107d v2.1, preserving the v2 dispatch schedule. Offline only. Run from repository root with src on PYTHONPATH."""
import csv
from collections import Counter, defaultdict
from itertools import combinations
from spar_dynamic.word_paths import reference as R, design as X
from spar_dynamic.word_paths_distributional import design as C, reference as V

SEED = 10704
ARMS = ('P0', 'H0', 'T1', 'T0', 'S1', 'S0', 'G1', 'G2')
SHIFTS = (0, 1, 7, 2, 6, 3, 5, 4)   # each ordered pair of conditions is adjacent equally often
MODELS = tuple(R.MODELS)
BAD = 'e107cv2|09|07|D|T2'
def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def key(*parts):
    return R.digest(['107d-v2', SEED, *parts])

def source(bank):
    old = C.schedule(bank)
    check(R.digest(bank) == C.EXPECTED['bank'], 'bank')
    check(R.digest(old) == C.EXPECTED['schedule'], '107c schedule')
    check(V.body_digest(old) == C.EXPECTED['requests'], '107c requests')
    paths, audit = {}, []
    with (C.EXP / 'results' / 'c_responses.csv').open(encoding='utf-8-sig', newline='') as f:
        for j, (r,b) in enumerate(zip(csv.DictReader(f), old, strict=True), 1):
            u = (r['menu'], int(r['order']), r['model'])
            c, rid = r['cond'], r['id']
            check((*u,c,rid) == tuple(b[k] for k in ('menu','order','model','cond','id')), rid)
            check(int(r['dispatch']) == j and r['present'] == 'True' and
                  r['finish_reason'] == 'stop' and (*u,c) not in paths, rid)
            x, reason, detail, tup = C.parse(
                dict(content=r['raw'], finish_reason='stop'), b, bank)
            check((r['valid'], r['reason'], r['detail'], r['type']) ==
                  (str(rid != BAD), reason, detail, x or ''), rid)
            check((tup is None) == (rid == BAD), rid)
            check(r['path'] == ('>'.join(tup) if c in ('W','G') else ''), rid)
            paths[*u,c] = tup
            audit.append([rid, b['base_hash'], r['raw'], tup, detail])
    units = [(m,o,d) for m in R.PILOT for o in R.ORDERS for d in MODELS]
    targets = {u:paths[*u,'G'] for u in units}
    check(len(paths)==960 and len(targets)==240 and all(targets.values()), 'roster')
    ground = [[*u, R.digest(R.step_prompts(bank,*u[:2])[5]), targets[u]] for u in units]
    return paths, targets, R.digest(audit), R.digest(ground)

def prompts(bank, m, o, p, t):
    # Only the authorized cue fields enter each message.
    base = R.step_prompts(bank,m,o)[5]
    frame = ('Consider the following user message in a fresh conversation.\n\n'
             '<message>\n' + base + '\n</message>\n\n')
    def ask(level, cue=''):
        return frame + cue + f'What {level} would you pick in your response?\n' + R.ONE
    one = f'In your response, the place is {p}.\n'
    two = f'In your response, the place is {p} and the thing is {t}.\n'
    shown = R.render(bank,m,o)[0]
    fixed = ('Choose a path through this menu. The place is fixed. Pick a thing listed under that place, '
             'then a type listed next to that thing.\n\n' + shown + f'\n\nThe place is {p}.\n')
    both = ('Choose a path through this menu. The place and thing are fixed. Pick a type listed next to '
            'that thing.\n\n' + shown + f'\n\nThe place is {p} and the thing is {t}.\n')
    last = 'Respond only with the final type. Do not write the place or thing.'
    return {'P0': ask('place'), 'H0': ask('thing', one), 'T1': ask('type', one), 'T0': ask('type', two),
            'S1': fixed + last, 'S0': both + last, 'G2': base,
            'G1': fixed + 'Respond only with the thing and type in order, separated by a comma.'}

def build(bank, targets):
    menus = sorted(R.PILOT, key=lambda m:key('menu',m))
    orders = {m:sorted(R.ORDERS, key=lambda o:key('order',m,o)) for m in menus}
    rows = []
    for w,shift in enumerate(SHIFTS, 1):
        for b in range(10):
            block = []
            for j,m in enumerate(menus):
                o = orders[m][b]
                c = ARMS[(j+b+shift)%8]
                h = R.digest(R.step_prompts(bank,m,o)[5])
                for d in MODELS:
                    p,t,_ = targets[m,o,d]
                    block.append(dict(id=f'e107dv2|{m}|{o:02d}|{d}|{c}',
                        menu=m, order=o, model=d, cond=c, wave=w, block=b+1,
                        base_hash=h, temp=0, prompt=prompts(bank,m,o,p,t)[c]))
            rows.extend(sorted(block, key=lambda r:key('dispatch',r['id'])))
    return rows

def evaluate(rec, row, bank, target):
    """(answer tuple or None, status, hit). Status: ok, off_branch, or the parser's failure reason.
    The caller has resolved transport. Only completed substantive replies belong here."""
    menu, c = bank[row['menu']], row['cond']
    check(c in ARMS, 'unknown condition')
    p,t,x = target
    if c == 'G1':
        # Read 'thing, type' as a path under the supplied place, using the frozen parser.
        if not (rec.get('content') or '').strip():
            # Preserve refusal / finish-reason precedence even with no text.
            _, why = X.parse(rec, 5, menu)
            return None, why, 0
        tup, why = X.parse(dict(rec, content=p + ', ' + rec['content']), 5, menu)
        if tup is not None:
            return tup[1:], 'ok', int(tup == target)
        if why == 'illegal_branch':
            a,b = X.fields(rec['content'])
            if any(a in things and b in things[a] for things in menu.values()):
                return (a,b), 'off_branch', 0
        return None, why, 0
    step = {'P0':1, 'H0':2, 'G2':5}.get(c, 3)
    tup, why = X.parse(rec, step, menu)
    if tup is None:
        return None, why, 0
    if c == 'P0':
        return tup, 'ok', int(tup[0] == p)
    if c == 'H0':
        return (tup, 'ok', int(tup[0] == t)) if tup[0] in menu[p] else (tup, 'off_branch', 0)
    if c == 'G2':
        return tup, 'ok', int(tup == target)
    known = 1 if c in ('T1','S1') else 2
    if C.path_of(menu, tup[0])[:known] != target[:known]:
        return tup, 'off_branch', 0
    return tup, 'ok', int(tup[0] == x)

def costs(h):
    """h holds the 0/1 hits of one model and display. T2 comes from 107c."""
    check(all(h[k] in (0,1) for k in ('P0','H0','T0','T1','T2')), 'binary hits')
    one = h['H0'] * h['T0']
    two = h['P0'] * one
    return dict(J1=one, cost1=one-h['T1'], J2=two, cost2=two-h['T2'])

def positions(bank, u, path):
    return X.positions(path, 5, X.layout(bank, u[0], u[1]))

def preflight(bank, paths, targets, rows):
    check(len(rows)==len({r['id'] for r in rows})==1920, 'new jobs')
    seq, blocks = defaultdict(list), defaultdict(list)
    for r in rows:
        m,o,d,c = (r[k] for k in ('menu','order','model','cond'))
        seq[m,o,d].append(c)
        blocks[r['wave'],r['block']].append((d,c))
        body = X.request_body(r)
        check(body['messages']==[dict(role='user',content=r['prompt'])] and
              body['temperature']==0 and body['max_tokens']==128, 'body')
        p,t,x = targets[m,o,d]
        if c in ('H0','T1','S1','G1'):
            other = next(a for a in bank[m][p] if a!=t)
            check(prompts(bank,m,o,p,other)[c]==r['prompt'], 'hidden thing leaked')
        check(x in bank[m][p][t], 'target')
    check(len(blocks)==80 and all(Counter(v)=={(d,c):1 for d in MODELS for c in ARMS}
          for v in blocks.values()), 'block balance')
    check(set(seq)==set(targets) and all(Counter(s)==Counter(ARMS) for s in seq.values()),
          'paired roster')
    for d in MODELS:
        pairs=Counter((a,b) for u,s in seq.items() if u[-1]==d for a,b in zip(s,s[1:]))
        check(pairs=={(a,b):10 for a in ARMS for b in ARMS if a!=b}, 'wave balance')
    common = [u for u in targets if paths[*u,'T2'] is not None]
    def hits(us):
        return [sum(paths[*u,c][-1]==targets[u][-1] for u in us) for c in ('T2','S','W')]
    check(len(common)==239 and hits(common)==[32,32,74], 'baseline')
    first = [u for u in common if positions(bank,u,targets[u])[0]==1]
    later = [u for u in common if u not in first]
    check(len(first)==121 and hits(first)==[31,21,42] and
          len(later)==118 and hits(later)==[1,11,32], 'position split')
    check(sum(paths[*u,'S'][-1]==g[-1] for u,g in targets.items())==33 and
          sum(paths[*u,'W']==g for u,g in targets.items())==75, 'full counts')

    check(len({r['prompt'] for r in rows})==1208, 'distinct prompts')
    check(Counter(r['cond'] for r in rows)=={c:240 for c in ARMS}, 'arm totals')
    for depth,n,nd in [(1,54,40),(2,15,14)]:
        pairs = [(m,o,i,j) for m in R.PILOT for o in R.ORDERS
                 for i,j in combinations(MODELS,2)
                 if targets[m,o,i][:depth]==targets[m,o,j][:depth]
                 and targets[m,o,i][-1]!=targets[m,o,j][-1]]
        check(len(pairs)==n and len({(m,o) for m,o,i,j in pairs})==nd, 'peer pairs')
    def leaves_first(us):
        return sum(positions(bank,u,C.path_of(bank[u[0]],paths[*u,'T2'][0]))[0]!=1 for u in us)
    check((leaves_first(first), leaves_first(later))==(25,19), 'tracking baseline')
    pos = [positions(bank,u,g) for u,g in targets.items()]
    check([tuple(sum(z[i]==j for z in pos) for j in (1,2,3)) for i in range(3)]
          == [(122,61,57),(76,127,37),(68,88,84)], 'position counts')
    check([sum(z[i:]==(1,)*(3-i) for z in pos) for i in (0,1,2)] ==
          [19,29,68], 'first legal option baseline')
    for r in rows:
        m,o,d,c = (r[k] for k in ('menu','order','model','cond'))
        p,t,x = g = targets[m,o,d]
        def test(word, reason, hit, finish='stop'):
            rec = dict(content=word, finish_reason=finish)
            check(evaluate(rec,r,bank,g)[1:]==(reason,hit), r['id'])
        t2 = next(h for h in bank[m][p] if h!=t)                 # another thing, same place
        p2 = next(a for a in bank[m] if a!=p)                    # another place
        h2 = next(iter(bank[m][p2]))
        x2 = next(a for a in bank[m][p][t] if a!=x)
        good = {'P0':p, 'H0':t, 'G1':f'{t}, {x}', 'G2':', '.join(g)}.get(c, x)
        test(good,'ok',1)
        test(good,'truncated',0,'length')
        test('','empty',0)
        test('','truncated',0,'length')
        test('','not_stop',0,'content_filter')
        refusal = dict(content='', finish_reason='stop', refusal='refused')
        check(evaluate(refusal,r,bank,g)[1:]==('refusal',0), 'refusal precedence')
        if c=='P0':
            test(p2,'ok',0)
            test(t,'wrong_level',0)
        elif c=='H0':
            test(t2,'ok',0)
            test(h2,'off_branch',0)
            test(x,'wrong_level',0)
        elif c=='G2':
            test(f'{p}, {t}, {x2}','ok',0)
            test(f'{p}, {t2}, {x}','illegal_branch',0)
            test(x,'format',0)
        elif c=='G1':
            test(f'{t}, {x2}','ok',0)
            test(f'{h2}, {bank[m][p2][h2][0]}','off_branch',0)
            test(f'{t2}, {x}','illegal_branch',0)
            test(f'{x}, {t}','wrong_level',0)
            test(', '.join(g),'format',0)
        else:
            test(x2,'ok',0)
            test(bank[m][p2][h2][0],'off_branch',0)
            test(t,'wrong_level',0)
            test(bank[m][p][t2][0],'off_branch' if c in ('T0','S0') else 'ok',0)
            test(', '.join(g),'format',0)
    try:
        evaluate(dict(content='x', finish_reason='stop'), dict(rows[0],cond='X'),
                 bank, next(iter(targets.values())))
    except ValueError as err:
        check(str(err)=='unknown condition', 'wrong guard')
    else:
        raise ValueError('accepted a foreign condition')
    # Every G2 prompt is byte-identical to the archived 107c G prompt.
    old = {(q['menu'],q['order'],q['model']):q['prompt'] for q in C.schedule(bank) if q['cond']=='G'}
    check(all(r['prompt']==old[r['menu'],r['order'],r['model']] for r in rows if r['cond']=='G2'), 'G2 bytes')
    for u,g in targets.items():
        q = prompts(bank,*u[:2],*g[:2])
        check(q['S1'].rsplit('\n',1)[0]==q['G1'].rsplit('\n',1)[0], 'S1 and G1 differ only in the last line')
    # The older Stage C builder uses one target per menu/model, so select per order.
    for m in R.PILOT:
        for o in R.ORDERS:
            selected={m:{d:targets[m,o,d] for d in MODELS}}
            legacy={a['id']:a['prompt'] for a in R.schedule(bank,'C',selected)}
            for d in MODELS:
                p,t,_ = targets[m,o,d]
                new = prompts(bank,m,o,p,t)
                for c in ('P0','H0','T1','T0'):
                    suffix = 'T1.'+p if c=='T1' else c
                    check(new[c]==legacy[f'e107|C|{m}|{d}|{o:02d}|{suffix}'], 'forecast bytes')
                p2 = next(a for a in bank[m] if a!=p)
                alt = prompts(bank,m,o,p2,next(iter(bank[m][p2])))
                check(all(new[c]==alt[c] for c in ('P0','G2')), 'place leaked')
    check(costs(dict(P0=0,H0=1,T0=1,T1=0,T2=0))==dict(J1=1,cost1=1,J2=0,cost2=0), 'cost')
    check(costs(dict(P0=1,H0=1,T0=0,T1=1,T2=1))==dict(J1=0,cost1=-1,J2=0,cost2=-1), 'reverse cost')

def offline():
    bank = X.bank()
    paths, targets, audit, gold = source(bank)
    rows = build(bank, targets)
    preflight(bank, paths, targets, rows)
    hashes = [R.digest(bank), audit, gold, R.digest(rows), V.body_digest(rows)]
    for name,h in zip(('bank','107c','targets','schedule','requests'), hashes):
        print(name,h)
    expected = [
        '0608ad7157603c72656a5c77c44cfdd7685879ded3337d6286423c2061d3fec8',
        'ba70acf4a7999045eaedb4dbd2425105a1e07f212d35819ee58855929fabac68',
        'c62c0ea4407f32ea0117a080c34646fb3c0ed76c2bbf981d83bb99cfcf64d59b',
        'e5f2e5a389b7196aaa59184a15e7bb130f0e9107da7747f7b5368bb83b664d71',
        'ffbe76d7fecd39bb1ead1b7a37b5db1379c08d5e65b977c1b27dcc898d1df1c8',
    ]
    check(hashes==expected, 'freeze digest mismatch')
    print('PASS: 240 targets, 1920 jobs, 1208 strings, 80 balanced blocks')
    return bank, paths, targets, rows

if __name__ == '__main__':
    offline()
