# Offline fixture only. Run in the builder namespace with bank loaded from Appendix A.
synthetic = {}
for m, menu in bank.items():
    for i, d in enumerate(MODELS):
        p = list(menu)[i]
        h = next(iter(menu[p]))
        synthetic[m, d] = [(p, h, menu[p][h][0])] * 14 + [None] * 6
test_panel = panel(synthetic)
assert len(test_panel) == 12
print(digest(bank))
for stage in 'ABC':
    rows = schedule(bank, stage, None if stage == 'A' else test_panel)
    print(stage, len(rows), digest(rows))
fallback = fallback_panel(synthetic)
assert len(fallback) == 8
for stage in 'BC':
    rows = schedule(bank, stage, fallback)
    print('fallback', stage, len(rows), digest(rows))

# Low-yield schedule. Check coverage, activation, overlapping targets and dispatch.
def fixture_units(group):
    return sum(len(ds) for ds in group.values())

low = {k: paths[:13] + [None]*7 for k, paths in synthetic.items()}
for k in [('01','D'), ('02','K')]:
    low[k] = synthetic[k]
for d in MODELS:
    low['04',d] = synthetic['04','D']
a, f, u = panels(low)
assert (len(a), fixture_units(a), fixture_units(f), fixture_units(u)) == (3,5,24,28)
assert len(a['01']) == 1 and len(set(a['04'].values())) == 1
assert a['01']['D'] == f['01']['D']
for stage in 'BC':
    rows = schedule(bank, stage, u)
    print('union', stage, len(rows), digest(rows))

# Scoring checks. These responses are synthetic.
m = bank['01']
free = ('forest','owl','barn')
peer = ('city','bridge','arch')
types = [v for branch in m.values() for group in branch.values() for v in group]
assert Counter(error_kind(v,free,m) for v in types) == {
    'hit':1, 'same_thing':2, 'same_place_other_thing':6, 'wrong_place':18}
assert error_kind('owl', free, m) == 'target_ancestor'
assert error_kind('crab', free, m) == 'other_wrong_level'
own_b, peer_b = ('shell','conch'), ('crab','fiddler')
assert [alternative_score(x,'beach',free,peer,own_b,peer_b,m)
        for x in ('conch','fiddler','blue','maple')] == [1,-1,0,None]
assert alternative_score('conch','beach',free,peer,own_b,None,m) is None
assert alternative_score('conch','beach',free,peer,own_b,own_b,m) is None
h = ['barn']*4 + ['conch']*3 + ['maple']*2 + ['arch']
assert hold_scores('conch',h,4) == (0.3,1)
assert hold_scores('conch',h,0) == (0.3,0)
assert hold_scores(None,[None]*10,0) == (0,0)
assert position_check([(4,3,3)]*3)
for c in [(6,3,1),(1,7,2),(2,1,7)]:
    assert position_check([(4,3,3),c,(3,3,4)]) is False
assert position_check([(0,0,0)]*3) is None
checks = [paired_row(j,1,1,t,w) for j,t,w in zip([1,1,0,0],[1,0,1,0],[1,1,0,0])]
assert sum(r['cost'] for r in checks)==0 and sum(r['recovery'] for r in checks)==1

# Check first-run scope, the optional extension and separation of the eight menus.
rows_a = schedule(bank,'A')
allowed = {r['id']:digest(r) for r in rows_a}
for start in range(0,2400,120):
    block = [r['id'].split('|') for r in rows_a[start:start+120]]
    assert {int(t[5][-1]) for t in block} == {1 + start//1200}
    assert len({(t[2],t[3],t[5]) for t in block}) == 120
    assert all(len({t[4] for t in block if t[2]==m})==1 for m in PILOT)
    assert Counter(t[5][:2] for t in block)=={f's{s}':24 for s in OPTIONS}
assert {r['id'].split('|')[2] for r in rows_a} == set(PILOT)
assert Counter(r['model'] for r in rows_a) == dict(D=800,G=800,K=800)
for r in rows_a:
    first_run_guard(r,allowed)
later = schedule(bank,'E')
print('E',len(later),digest(later))
assert len(later)==1980 and not ({r['id'].split('|')[2] for r in later} & set(PILOT))
for r in (later[0], rows[0], dict(rows_a[0],prompt='changed')):
    try:
        first_run_guard(r,allowed)
    except ValueError:
        pass
    else:
        raise AssertionError('first-run guard failed')

# The eight-menu pilot can be analyzed without any observations from the rest.
first = {k:v for k,v in low.items() if k[0] in PILOT}
main8, all8, union8 = screen_panels(first)
assert (fixture_units(main8),fixture_units(all8),fixture_units(union8)) == (1,24,24)
assert set(main8['01']) == {'D'} and union8==all8
assert not any(screen_panels({k:[None]*20 for k in first}))
assert legal_choice(m,4,('forest','owl'))
assert not legal_choice(m,4,('forest','crab'))
assert legal_choice(m,5,('forest','owl','snowy'))
assert not legal_choice(m,5,('forest','owl','blue'))
for s in (1,2,3):
    assert legal_choice(m,s,[('forest',),('crab',),('blue',)][s-1])
    assert not legal_choice(m,s,('unknown',))
same = {(o,r):('forest',) for o in ORDERS for r in (1,2)}
q = summary20(same,3)
assert q['same']['pairs']==10 and q['cross']['pairs']==180
assert q['stable'] and q['cross']['adjusted']==1
q = summary20({i:(('forest',) if i[1]==1 else ('beach',)) for i in same},3)
assert q['unique'] is None and q['same']['rate']==0 and q['cross']['rate']==0.5
q = summary20({i:None for i in same},3)
assert q['same']['rate'] is None and q['cross']['pairs']==0 and not q['stable']
assert tv_distance(['forest','forest'], ['forest','city'])==0.5
assert tv_distance([None],['forest']) is None
assert [round(uniform_expected_mode_share(20,k),4) for k in (3,9,27)] == [
    0.4444,0.2326,0.1432]

# Ground truth fixtures. The reference profile uses the actual hierarchy of menu 01.
def filled(v):
    return {(o,r):v for o in ORDERS for r in (1,2)}
g = {1:filled(('forest',)), 2:filled(('owl',)), 3:filled(('snowy',)),
     4:filled(('forest','owl')), 5:filled(('forest','owl','snowy'))}
assert profile(g,bank['01'])['path_class']=='aligned'
g[2]=filled(('crab',))
g[3]=filled(('blue',))
pg=profile(g,bank['01'])
assert pg['differs']==(False,True,True) and not pg['favorites_legal']
assert pg['path_class']=='divergent' and pg['strong_conflict'] and pg['repeated_conflict']
g[1] = {i:(('beach',) if i[1]==1 else ('forest',)) for i in g[1]}
pg=profile(g,bank['01'])
assert pg['path_class']=='unresolved' and pg['endpoint_class']=='different'
g[3] = {i:(('blue',) if i[1]==1 or i[0]<=4 else ('snowy',)) for i in g[3]}
pg=profile(g,bank['01'])
assert pg['strong_conflict'] and not pg['repeated_conflict']
g[3] = filled(None)
assert profile(g,bank['01'])['endpoint_class']=='unresolved'
x,y = filled('forest'),filled('beach')
assert matched_tv(x,x)['excess']==0 and matched_tv(x,y)['excess']==1
assert matched_tv(x,filled(None))['excess'] is None
x[1,1]=None
assert matched_tv(x,y)['n']==9
w = {i:('forest' if i[1]==1 else 'beach') for i in x}
assert matched_tv(w,w)['excess']==-0.5
