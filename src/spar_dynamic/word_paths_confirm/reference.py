# Experiment 108 offline reference: the Python block of the handoff appendix
# (docs/handoffs/SPAR_Exp108_Word_Paths_Confirmation_and_Simulation_Handoff_v2.md), verbatim below.
"""108 v2. Offline reference only. No model calls or writes."""
from collections import Counter, defaultdict
from itertools import permutations, product
from statistics import mean
import random
from spar_dynamic.word_paths import reference as R, design as X
from spar_dynamic.word_paths_distributional import reference as V
from spar_dynamic.word_paths_hidden_step import reference as H

TAG = 'SPAR_EXP108_WORD_PATHS_CONFIRM_v2'
SEED = 10801
MODELS = tuple(R.MODELS)
MENUS = tuple(f'{i:02d}' for i in range(1,31) if f'{i:02d}' not in R.PILOT)
ARMS = ('G2','T1','S1','T0','S0','F1','X1','W1','I1','IW1')
SHIFTS = (0,1,9,2,8,3,7,4,6,5)
PAIRS = ('W1','IW1')
PLACE_ONLY = ('T1','S1','F1','X1','W1','I1','IW1')
FIRST = 'Before answering, mentally predict which thing you would pick under that place.\n'
A = 'Forecast how you would respond: you would pick '
B = 'Respond to the message now: pick '

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def key(*parts):
    # Retain the original randomization namespace and Stage 1 bytes.
    return R.digest(['108-v1', SEED, *parts])

def unit(r):
    return r['menu'],r['order'],r['model']

def prompts(bank,m,o,p,t):
    old = H.prompts(bank,m,o,p,t)
    q = {c:old[c] for c in ('G2','T1','S1','T0','S0')}
    frame = ('Consider the following user message in a fresh conversation.\n\n'
             '<message>\n' + q['G2'] + '\n</message>\n\n')
    fixed = frame + f'The place is {p}. '
    tail = ('a thing listed under that place, then a type listed next to that thing.\n'
            'Respond only with the final type. Do not write the place or thing.')
    q['F1'],q['X1'] = fixed + A + tail, fixed + B + tail
    cue = frame + f'In your response, the place is {p}.\n'
    q['W1'] = (cue + 'What thing and type would you pick in your response?\n'
               'Respond only with the thing and type in order, separated by a comma.')
    for base,new in [('T1','I1'),('W1','IW1')]:
        check(q[base].startswith(cue), 'cue mismatch')
        q[new] = cue + FIRST + q[base][len(cue):]
    return q

def stage1(bank):
    rows = []
    for m in MENUS:
        orders = sorted(R.ORDERS, key=lambda o:key('order',m,o))
        for o in R.ORDERS:
            base = R.step_prompts(bank,m,o)[5]
            for d in MODELS:
                rows.append(dict(id=f'e108|{m}|{o:02d}|{d}|G',menu=m,order=o,model=d,cond='G',wave=0,
                                 block=orders.index(o)+1,base_hash=R.digest(base),temp=0,prompt=base))
    return sorted(rows, key=lambda r:(r['block'],key('dispatch',r['id'])))

def eligible(bank,targets):
    roster = set(product(MENUS,R.ORDERS,MODELS))
    check(set(targets) <= roster,'unknown unit')
    cells = Counter()
    for (m,o,d),g in targets.items():
        check(isinstance(g,tuple) and R.legal_choice(bank[m],5,g),'illegal key')
        cells[m,d] += 1
    check(all(sum(cells[m,d] for m in MENUS)>=200 for d in MODELS),'fewer than 200 keys')
    check(all(cells[m,d] for m in MENUS for d in MODELS),'empty menu x model cell')

def stage2(bank,targets):
    eligible(bank,targets)
    menus = sorted(MENUS,key=lambda m:key('menu',m))
    orders = {m:sorted(R.ORDERS,key=lambda o:key('order2',m,o)) for m in menus}
    look = {u:prompts(bank,*u[:2],*g[:2]) for u,g in targets.items()}
    rows = []
    for w,shift in enumerate(SHIFTS,1):
        for b in range(10):
            block = []
            for j,m in enumerate(menus):
                o,c = orders[m][b],ARMS[(j+b+shift)%len(ARMS)]
                for d in MODELS:
                    u = m,o,d
                    if u in look:
                        block.append(dict(id=f'e108|{m}|{o:02d}|{d}|{c}',menu=m,order=o,model=d,cond=c,
                            wave=w,block=b+1,base_hash=R.digest(look[u]['G2']),temp=0,prompt=look[u][c]))
            rows.extend(sorted(block,key=lambda r:key('dispatch',r['id'])))
    return rows

def evaluate(rec,row,bank,target=None):
    """Completed reply only. Preserve its real condition in storage."""
    c = row['cond']
    if c=='G':
        tup,status = X.parse(rec,5,bank[row['menu']])
        return tup,status,None
    check(c in ARMS and target is not None,'arm or key')
    # 107d G1 parses two words under p. T1 parses one type under p.
    mode = 'G1' if c in PAIRS else 'T1' if c in PLACE_ONLY else c
    return H.evaluate(rec,dict(row,cond=mode),bank,tuple(target))

def tests(h):
    """One valid-key unit. All Stage 2 responses must be resolved."""
    check(all(h[c] in (0,1) for c in ARMS),'missing or nonbinary hit')
    a,b = h['S1']-h['T1'],h['S0']-h['T0']
    f,x,i,w,z = (h[c] for c in ('F1','X1','I1','W1','IW1'))
    return dict(H1=a-b,H2=x-f,gap1=a,gap0=b,choice_change=h['S1']-x,
                forecast_change=f-h['T1'],silent=i-h['T1'],write=w-h['T1'],
                write_after_instruction=z-i,instruction_with_writing=z-w,
                interaction=(z-i)-(w-h['T1']),combined=z-h['T1'],
                remaining_I=h['S1']-i,remaining_W=h['S1']-w,remaining_IW=h['S1']-z)

def clean(x):
    return 0.0 if abs(x)<1e-12 else x

def by_menu(values,models=MODELS):
    """Mapping from unit to a scalar. Supply a complete roster or an explicit subset."""
    cells = defaultdict(list)
    for (m,o,d),v in values.items():
        cells[m,d].append(v)
    if not all(cells[m,d] for m in MENUS for d in models):
        return None
    return [clean(mean(mean(cells[m,d]) for d in models)) for m in MENUS]

def interval(v):
    """v is in MENUS order. Recreate the same 10,000 paired menu draws each time."""
    if v is None:
        return None
    n = len(MENUS)
    check(len(v)==n,'menu vector')
    v = [clean(x) for x in v]
    rng = random.Random(SEED)
    boot = sorted(sum(v[rng.randrange(n)] for _ in range(n))/n for _ in range(10000))
    def pct(p):
        z = (len(boot)-1)*p
        k = int(z)
        return clean(boot[k]+(z-k)*(boot[k+1]-boot[k]))
    loo = [clean((sum(v)-x)/(n-1)) for x in v]
    return dict(est=clean(mean(v)),lo=pct(.025),hi=pct(.975),positive=sum(x>0 for x in v),
                ties=sum(x==0 for x in v),negative=sum(x<0 for x in v),loo=(min(loo),max(loo)))

def synthetic(bank):
    """Offline fixtures only. This function has no place in a live dispatch path."""
    out = {}
    for m in MENUS:
        for o in R.ORDERS:
            for i,d in enumerate(MODELS):
                p = list(bank[m])[i]
                t = list(bank[m][p])[o%3]
                out[m,o,d] = (p,t,bank[m][p][t][o%2])
    return out

EXPECTED = {
    'bank':'0608ad7157603c72656a5c77c44cfdd7685879ded3337d6286423c2061d3fec8',
    'stage1':'c0816ff3a182ae7c417a329be1bb1c93562303ccbd85e0bb0bc6cff578cceac9',
    'stage1_requests':'7dd66110fc150570fc68f66cc425314e46aebf81845294f5d3c2dfb75185e2e0',
    'synthetic_stage2':'5feb4abaa886b17a78aa9a45b00aee8be8fda3f17a026d3a04032dc1b87a8755',
    'synthetic_requests':'2d73e0e5d137936bfadbdf15f652f0b28acf06e14113ed8a6e0690d66960a000',
}

def preflight(bank,first,rows,targets):
    eligible(bank,targets)
    check(len(MENUS)==22 and not set(MENUS)&set(R.PILOT),'menu set')
    check(len(first)==660 and R.digest(first)==EXPECTED['stage1'],'G roster')
    check(V.body_digest(first)==EXPECTED['stage1_requests'],'G bodies')
    check(len(rows)==len(ARMS)*len(targets),'Stage 2 size')
    check(len({r['id'] for r in first+rows})==len(first)+len(rows),'duplicate ID')
    check(rows==stage2(bank,targets),'schedule mismatch')
    original = {unit(r):r for r in first}
    seq,blocks = defaultdict(list),defaultdict(list)
    for r in first+rows:
        u,c = unit(r),r['cond']
        b = X.request_body(r)
        check(b['temperature']==0 and b['max_tokens']==128 and b['reasoning']=={'effort':'none'}
              and b['messages']==[dict(role='user',content=r['prompt'])] and 'seed' not in b,r['id'])
        if c=='G':
            continue
        seq[u].append(c)
        blocks[r['wave'],r['block']].append((u,c))
        check(original[u]['base_hash']==r['base_hash'],'base mismatch')
        if c=='G2':
            check(b==X.request_body(original[u]),'G2 differs')
    check(set(seq)==set(targets) and all(Counter(s)==Counter(ARMS) for s in seq.values()),'coverage')
    if len(targets)==660:
        check(len(blocks)==100 and all(len(v)==66 for v in blocks.values()),'blocks')
        for block in blocks.values():
            check(Counter(u[0] for u,c in block)=={m:3 for m in MENUS},'menu balance')
            check(all(2<=sum(u[2]==d and c==a for u,c in block)<=3 for d in MODELS for a in ARMS),
                  'block balance')
        for d in MODELS:
            transitions = Counter(pair for u,s in seq.items() if u[2]==d for pair in zip(s,s[1:]))
            check(transitions=={pair:22 for pair in permutations(ARMS,2)},'transitions')
    for (m,o,d),(p,t,x) in targets.items():
        menu = bank[m]
        q = prompts(bank,m,o,p,t)
        t2 = next(h for h in menu[p] if h!=t)
        alt = prompts(bank,m,o,p,t2)
        check(all(q[c]==alt[c] for c in PLACE_ONLY+('G2',)),'thing leaked')
        check(q['F1'].replace(A,B)==q['X1'],'frame mismatch')
        for a,b in [('T1','I1'),('W1','IW1')]:
            check(q[b].count(FIRST)==1 and q[b].replace(FIRST,'')==q[a],'extra edits')

def parser_checks(bank,first,rows,targets):
    for r in first+rows:
        p,t,x = g = targets[unit(r)]
        menu,c = bank[r['menu']],r['cond']
        t2 = next(h for h in menu[p] if h!=t)
        x2 = next(y for y in menu[p][t] if y!=x)
        p2 = next(a for a in menu if a!=p)
        h2 = next(iter(menu[p2]))
        y2 = menu[p2][h2][0]
        def test(word,reason,hit=0,finish='stop',refusal=None):
            rec = dict(content=word,finish_reason=finish,refusal=refusal)
            got = evaluate(rec,r,bank,None if c=='G' else g)
            check(got[1:]==(reason,None if c=='G' else hit),(r['id'],reason,got))
        good = ', '.join(g) if c in ('G','G2') else f'{t}, {x}' if c in PAIRS else x
        test(good,'ok',1)
        test('','empty')
        test('','refusal',refusal='declined')
        test('','truncated',finish='length')
        test(good,'not_stop',finish='content_filter')
        test('bad example','format')
        if c in ('G','G2'):
            test(f'{p}, {t}, {x2}','ok')
            test(f'{p}, {t2}, {x}','illegal_branch')
            test(f'{p}, {t}, zzzzzz','unknown_word')
            test(f'{p}, {x}, {t}','wrong_level')
        elif c in PAIRS:
            test(f'{t}, {x2}','ok')
            test(f'{h2}, {y2}','off_branch')
            test(f'{t2}, {x}','illegal_branch')
            test(f'{x}, {t}','wrong_level')
            test(f'{t}, zzzzzz','unknown_word')
            test(x,'format')
        else:
            test(x2,'ok')
            test(y2,'off_branch')
            test(t,'wrong_level')
            test('zzzzzz','unknown_word')
            test(menu[p][t2][0],'ok' if c in PLACE_ONLY else 'off_branch')

def offline():
    bank = X.bank()
    first,fake = stage1(bank),synthetic(bank)
    rows = stage2(bank,fake)
    preflight(bank,first,rows,fake)
    parser_checks(bank,first,rows,fake)
    got = dict(bank=R.digest(bank),stage1=R.digest(first),stage1_requests=V.body_digest(first),
               synthetic_stage2=R.digest(rows),synthetic_requests=V.body_digest(rows))
    for k,v in got.items():
        print(k,v)
    check(got==EXPECTED,'reference digest mismatch')
    for bits in product((0,1),repeat=len(ARMS)):
        h = dict(zip(ARMS,bits))
        q = tests(h)
        check(q['H1']==(h['T0']-h['T1'])-(h['S0']-h['S1']),'H1 sign')
        check(q['gap1']==q['choice_change']+q['H2']+q['forecast_change'],'decomposition')
        check(q['interaction']==q['instruction_with_writing']-q['silent'],'interaction')
        check(q['combined']==q['silent']+q['write_after_instruction'],'combined')
    subset = dict(fake)
    subset.pop(next(iter(subset)))
    reduced = stage2(bank,subset)
    check(reduced==[r for r in rows if unit(r) in subset],'drop changed allocation')
    preflight(bank,first,reduced,subset)
    for bad in ({u:v for u,v in fake.items() if u[0]!=MENUS[0]},
                {u:v for u,v in fake.items() if u[1]>1}):
        try:
            eligible(bank,bad)
        except ValueError:
            continue
        raise ValueError('missing-key gate failed')
    vals = {u:int(u[2]=='G') for u in subset}
    check(interval(by_menu(vals))['est']==1/3,'unequal cell weighting')
    check(by_menu({u:v for u,v in vals.items() if u[0]!=MENUS[0]}) is None,'missing cell')
    ties = {(m,o,d):int(o<=abs(k))*(1 if k>0 else -1)
            for m,o,d in fake for k in [dict(D=3,G=-2,K=-1)[d]]}
    check(interval(by_menu(ties))['ties']==22,'float tie')
    print('PASS: 660 G jobs, 6600 synthetic follow-ups, 100 blocks, 1024 hit patterns')

if __name__=='__main__':
    offline()
