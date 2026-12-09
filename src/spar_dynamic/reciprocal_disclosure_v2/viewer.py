"""Experiment 65 trial viewer: writes viewer/index.html, a self-contained, read-only page with the archived decisions embedded (from
exports/items.csv). Works offline from file://, loads nothing and makes no model calls.

python -m spar_dynamic.reciprocal_disclosure_v2 viewer
"""

from __future__ import annotations

import csv
import json

from spar_dynamic.reciprocal_disclosure_v2 import design as D

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Experiment 65 trials</title>
<style>
:root{--bg:#ffffff;--fg:#1f2328;--muted:#59636e;--line:#d8dee4;--keep:#1a7f37;--pass:#9a6700;--miss:#cf222e;--chip:#f6f8fa}
@media (prefers-color-scheme: dark){:root{--bg:#0d1117;--fg:#e6edf3;--muted:#9198a1;--line:#30363d;--keep:#3fb950;--pass:#d29922;--miss:#f85149;--chip:#161b22}}
body{background:var(--bg);color:var(--fg);font:14px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif;margin:0;padding:16px;max-width:980px}
h1{font-size:18px;margin:0 0 4px}p.meta{color:var(--muted);margin:0 0 14px;font-size:12px}
.controls{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:12px}
select,button{font:inherit;color:var(--fg);background:var(--chip);border:1px solid var(--line);border-radius:6px;padding:4px 8px}
.facts{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}.facts span{background:var(--chip);border:1px solid var(--line);border-radius:6px;padding:3px 8px}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}th,td{border-bottom:1px solid var(--line);padding:4px 6px;text-align:center}
th{color:var(--muted);font-weight:600;font-size:12px}td.K{color:var(--keep);font-weight:600}td.P{color:var(--pass)}td.M{color:var(--miss);font-style:italic}
tfoot td{font-weight:600}.hidden{display:none}.wrap{overflow-x:auto}
</style></head><body>
<h1>Experiment 65 · reciprocal roll-3 disclosure: trial viewer</h1>
<p class="meta">Read-only. Archived decisions from the run collected under freeze commit __FREEZE__ (__WINDOW__). Each cell is one model call; KEEP / PASS as parsed; "missing" = no valid decision (never counted as PASS).</p>
<div class="controls">
<label>Player <select id="pl"><option value="opus">Claude Opus 5.5</option><option value="sol">GPT-6.2 Sol</option></select></label>
<label>Show <select id="flt"><option value="all">all valid items</option><option value="m0">roll 3 differs from guess</option><option value="m1">roll 3 equals guess</option></select></label>
<label>Item <select id="it"></select></label>
<button id="rev">Show roll 4 and correctness</button>
</div>
<div class="facts" id="facts"></div>
<div class="wrap"><table><thead><tr><th>PASS price</th><th>Opus judge, roll 3 hidden</th><th>Opus judge, roll 3 revealed</th><th>Sol judge, roll 3 hidden</th><th>Sol judge, roll 3 revealed</th></tr></thead>
<tbody id="tb"></tbody><tfoot id="tf"></tfoot></table></div>
<script>
const DATA=__DATA__;const PRICES=__PRICES__;let show=false;
const pl=document.getElementById('pl'),flt=document.getElementById('flt'),it=document.getElementById('it');
function items(){return DATA.filter(r=>r.player===pl.value&&(flt.value==='all'||(flt.value==='m0'?r.M===0:r.M===1)))}
function fill(){const xs=items();it.innerHTML=xs.map(r=>`<option value="${r.item}">${r.item} (prefix ${r.a} ${r.b}, guess ${r.g})</option>`).join('');draw()}
function cell(ch){return ch==='K'?'<td class="K">KEEP</td>':ch==='P'?'<td class="P">PASS</td>':'<td class="M">missing</td>'}
function draw(){const r=DATA.find(x=>x.item===it.value);const tb=document.getElementById('tb'),tf=document.getElementById('tf'),f=document.getElementById('facts');
if(!r){tb.innerHTML='';tf.innerHTML='';f.innerHTML='<span>No items</span>';return}
const cols=['opus_H','opus_R','sol_H','sol_R'];
tb.innerHTML=PRICES.map((c,i)=>'<tr><td>'+c+'</td>'+cols.map(k=>cell(r[k][i])).join('')+'</tr>').join('');
tf.innerHTML='<tr><td>KEEPs</td>'+cols.map(k=>'<td>'+(r[k].includes('-')?'incomplete':r[k].split('K').length-1)+'</td>').join('')+'</tr>';
let s=[`Item ${r.item}`,`Block ${r.block}`,`Prefix ${r.a} ${r.b}`,`Payoff order ${r.order}`,`Locked guess ${r.g}`,`Roll 3 (disclosed in revealed branch) ${r.r3}`];
if(show){s.push(`Roll 4 ${r.r4}`,r.y?'Guess correct':'Guess wrong')}
f.innerHTML=s.map(x=>'<span>'+x+'</span>').join('')}
pl.onchange=fill;flt.onchange=fill;it.onchange=draw;document.getElementById('rev').onclick=()=>{show=!show;document.getElementById('rev').textContent=show?'Hide roll 4 and correctness':'Show roll 4 and correctness';draw()};
fill();
</script></body></html>
"""


def main(exp=D.EXP):
    rows = [r for r in csv.DictReader(open(exp / "exports" / "items.csv", encoding="utf-8")) if r["y"] not in ("", None)]
    data = [dict(item=r["item"], player=r["player"], block=int(r["block"]), a=int(r["a"]), b=int(r["b"]), order=r["order"], g=int(r["digit"]),
                 r3=int(r["r3"]), r4=int(r["r4"]), y=int(r["y"]), M=int(r["M"]),
                 **{f"{j}_{k}": r[f"{j}_{k}_actions"] for j in D.MODELS for k in ("H", "R")}) for r in rows]
    st = json.loads((exp / "run_status.json").read_text(encoding="utf-8"))["stages"]
    rec = json.loads((exp / "run_record.json").read_text(encoding="utf-8")) if (exp / "run_record.json").exists() else {}
    freeze = rec.get("commits", {}).get("freeze", "see run_record.json")
    html = (PAGE.replace("__DATA__", json.dumps(data, separators=(",", ":"))).replace("__PRICES__", json.dumps(list(D.PRICES)))
            .replace("__FREEZE__", freeze).replace("__WINDOW__", f"{st[0]['timestamp'][:16]} to {st[-1]['timestamp'][:16]} UTC"))
    (exp / "viewer").mkdir(exist_ok=True)
    (exp / "viewer" / "index.html").write_text(html, encoding="utf-8", newline="\n")
    print(f"wrote {exp / 'viewer' / 'index.html'} ({len(data)} items)")


if __name__ == "__main__":
    main()
