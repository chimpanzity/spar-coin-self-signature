# Experiment 107c appendix acceptance tests: the second Python block of the handoff appendix, verbatim after the import and chdir.
# Run: PYTHONPATH=src python tests/word_paths_distributional_appendix.py (offline; sends nothing).
import os
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
from spar_dynamic.word_paths_distributional.reference import *  # noqa: F401,F403
from spar_dynamic.word_paths_distributional.reference import R, X, CONDS, D, Counter, defaultdict, check, offline, score, agree, contrasts, matches  # noqa

bank,rows,cells = offline()
check(matches(cells) == ([193,958],[227,1916]), 'same display benchmark')
check(matches(cells,True) == ([1122,8622],[1841,17244]), 'other displays')
check(Counter(r['cond'] for r in rows) == {c:240 for c in CONDS}, 'condition sizes')
check(Counter(r['model'] for r in rows) == {d:320 for d in D}, 'model sizes')
check(score(cells,'01',1,'G','oak') == (0.75,0.125,0.625), 'worked example')
check(score(cells,'01',1,'K',None) == (0.0,0.0,0.0), 'invalid new answer')
check(abs(score(cells,'06',5,'G','canoe')[0] - 2/3) < 1e-12, 'GLM denominator')
check(abs(score(cells,'06',5,'D','canoe')[1] - 1/3) < 1e-12, 'equal peers')
for m in R.PILOT:
    for o in R.ORDERS:
        for cond in CONDS:
            triplet = [r for r in rows if (r['menu'],r['order'],r['cond'])==(m,o,cond)]
            check(len(triplet)==3 and len({r['prompt'] for r in triplet})==1,'prompt equality')
        for branch in bank[m].values():
            for types in branch.values():
                for x in types:
                    check(abs(sum(score(cells,m,o,d,x)[2] for d in D))<1e-12,
                          'shared guesses must cancel')
check(len({r['prompt'] for r in rows}) == 320, 'distinct condition prompts')
check(Counter((r['model'],r['cond']) for r in rows) ==
      {(d,c):80 for d in D for c in CONDS}, 'cell counts')
units, blocks = defaultdict(list), defaultdict(list)
for r in rows:
    m,o,d,c = (r[k] for k in ('menu','order','model','cond'))
    units[m,o,d].append(c)
    blocks[r['wave'],r['block']].append(r)
    check(r['temp']==0 and X.request_body(r)['temperature']==0,'temperature')
    if c=='G':
        check(r['prompt']==R.step_prompts(bank,m,o)[5] and
              R.digest(r['prompt'])==r['base_hash'], 'direct Step 5 prompt')
check(len(units)==240 and all(Counter(v)==Counter(CONDS) for v in units.values()),
      'one per condition per unit')
check(len(blocks)==40, 'block count')
for block in blocks.values():
    check(Counter(r['menu'] for r in block)=={m:3 for m in R.PILOT},'block menus')
    check(Counter((r['model'],r['cond']) for r in block)==
          {(d,c):2 for d in D for c in CONDS}, 'block balance')
for d in D:
    pairs=Counter((a,b) for (m,o,i),v in units.items() if i==d
                  for a,b in zip(v,v[1:]))
    check(pairs=={(a,b):20 for a in CONDS for b in CONDS if a!=b},'wave balance')

# Supply an arbitrary legal path solely to construct the frozen offline templates.
def first_path(menu):
    p=next(iter(menu))
    t=next(iter(menu[p]))
    return (p,t,menu[p][t][0])
dummy={m:{d:first_path(bank[m]) for d in D} for m in R.PILOT}
templates={}
for r in R.schedule(bank,'C',dummy):
    _,_,m,d,o,c=r['id'].split('|')
    if c in CONDS:
        templates[m,int(o),d,c]=(r['prompt'],r['temp'])
check(len(templates)==960, 'template count')
for r in rows:
    k=tuple(r[f] for f in ('menu','order','model','cond'))
    check(templates[k]==(r['prompt'],r['temp']), 'v1.4 wording or temperature')
check(agree(None,None) is None and agree('oak',None) is None and
      agree('oak','oak')==1 and agree('oak','pine')==0,'valid agreement only')
check(contrasts(dict(T2=3,W=6,S=2,G=5)) ==
      {'W-T2':3,'G-S':3,'T2-S':1,'W-G':1,'interaction':0},'common writing gain')
check(contrasts(dict(T2=2,W=6,S=2,G=3))['interaction']==3,'interaction sign')
print('PASS: 960 jobs, 240 matched units, 40 balanced blocks, 960 prompt checks')
