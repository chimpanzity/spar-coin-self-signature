"""No paid calls. Run with the revised handoff from the SPAR repo root.
python exp117_menu_check.py SPAR_Exp117_Own_or_Typical_Revised.md --out scratch/117check
"""
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
import argparse, csv, hashlib, json, re, sys

BANK_SHA = '9c9436917e429050614624db3ec353d868ccefacc72dd05cb04e35235c395628'
def require(cond,why):
    if not cond:
        raise ValueError(why)

def bank_from_text(text):
    require(hashlib.sha256(text.encode()).hexdigest()==BANK_SHA, 'Menu bank checksum mismatch')
    bank={}
    for line in text.splitlines():
        m,p,*fields=line.split()
        menu=bank.setdefault(m,{})
        require(len(fields)==3 and p not in menu, line)
        branch=menu[p]={}
        for field in fields:
            t,leaves=field.split(':')
            require(t not in branch and len(leaves.split(','))==3,field)
            branch[t]=leaves.split(',')
    require(list(bank)==[str(i) for i in range(301,381)],'Wrong IDs')
    places=[p for menu in bank.values() for p in menu]
    require(len(set(places))==len(places)==240, 'Place names')
    for m,menu in bank.items():
        words=list(menu)+[t for branch in menu.values() for t in branch]
        words.extend(v for branch in menu.values() for opts in branch.values() for v in opts)
        require(len(menu)==3 and len(words)==len(set(words))==39 and
                all(re.fullmatch('[a-z]+',w) for w in words),m)
    return bank

def pair(g,d,a,b):
    # Keys g and d. Forecasts a from GLM and b from DeepSeek.
    require(g!=d,'Keys must disagree')
    glm=(a==g)-(b==g)
    deep=(b==d)-(a==d)
    return ((glm+deep)/2,glm,deep)
def grouped(rows):
    v=defaultdict(list)
    for menu,values in rows:
        v[menu].append(values)
    return [100*mean(mean(z[j] for z in sub) for sub in v.values()) for j in range(len(rows[0][1]))]
def audit(rows):
    units=defaultdict(dict)
    for row in rows:
        k=row['model']
        group=units[row['menu'],int(row['order'])]
        require(k not in group,'Duplicate')
        group[k]=(row['key_path'].split('>'),*[row[f'T1_{a}_answer'] if row[f'T1_{a}_status']=='ok' else None for a in ('off','high')])
    elig=[]
    for (m,o),r in units.items():
        if not {'G','D'}<=r.keys():continue
        (p,t,g),a,c=r['G']
        (q,u,d),b,e=r['D']
        if p!=q or g==d:continue
        off=pair(g,d,a,b)
        high=pair(g,d,c,e)
        elig.append((m,[off[0],*high,high[0]-off[0]]))
    require((len(elig),len(set(m for m,_ in elig)))==(43,18),'Eligibility')
    values=grouped(elig)
    require([round(v,1) for v in values]==[14.4,22.9,36.1,9.7,8.6],values)
    output={'n':len(elig),'menus':18,'off_high_glmTarget_deepTarget_change_pp':values}
    for k in 'GD':
        test=[]
        for (m,o),r in units.items():
            if k not in r:continue
            (p,t,g),_,a=r[k]
            freq=Counter(path[2] for (j,l),rr in units.items() if j==m and l!=o
                         for peer,(path,_,_) in rr.items() if k!=peer and path[0]==p)
            if not freq:continue
            modes={word for word,n in freq.items() if n==max(freq.values())}
            if g in modes: continue
            test.append((m,[a==g,(a in modes)/len(modes)]))
        values=grouped(test)
        require([len(test),*map(round,values)]==({'G':[113,33,27],'D':[121,27,27]}[k]),values)
        output['typical_'+k]={'n':len(test),'own_peer_pct':values}
    return output

def check_bank(text,old,R):
    bank=bank_from_text(text)
    new_places={p for menu in bank.values() for p in menu}
    require(not new_places.intersection(p for menu in old.values() for p in menu),'Old place')
    messages=[R.step_prompts(bank,m,o)[5] for m in bank for o in range(1,11)]
    require(len(set(messages))==len(messages)==800,'Duplicate displays')
    return hashlib.sha256('\n'.join(messages).encode()).hexdigest()

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('handoff',type=Path)
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args()
    sys.path.insert(0,str(Path('src').resolve()))
    from spar_dynamic.word_paths import reference as R
    source=Path('track1_self_prediction')
    text=args.handoff.read_text(encoding='utf-8').split('## Appendix A')[1].split('```text\n')[1].split('```')[0].strip()+'\n'
    old=R.read_bank((source/'107_2026-12-26_word_paths_pilot/menus_107.txt').read_text(encoding='utf-8'))
    summary={'bank_sha256':BANK_SHA,'prompt_set_sha256':check_bank(text,old,R)}
    for ans in ('a','b','x',None):
        require(pair('a','b',ans,ans)[0]==0,'Identical forecasts must cancel')
    require(pair('a','b','a','b')==(1,1,1),'Perfect')
    require(pair('a','b','b','a')==(-1,-1,-1),'Swapped')
    require(pair('a','b','a','x')==(.5,1,0),'Asymmetry')
    with (source/'116_2026-12-30_word_paths_high_reasoning/results/e116_rows.csv').open(encoding='utf-8-sig',newline='') as f:
        summary['Exp116']=audit(csv.DictReader(f))
    args.out.mkdir(parents=True,exist_ok=True)
    for name,data in [('menus_117.txt',text),('checks.json',json.dumps(summary,indent=2)+'\n')]:
        path=args.out/name
        require(not path.exists() or path.read_bytes()==data.encode(),str(path))
        path.write_bytes(data.encode())
    print(json.dumps(summary,indent=2))

if __name__=='__main__':
    main()
