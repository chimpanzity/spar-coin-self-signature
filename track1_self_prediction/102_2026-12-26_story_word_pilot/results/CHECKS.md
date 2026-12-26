# Experiment 102 checks

- [x] schedule SHA-256 equals the frozen digest — 25e381c0294a43962089a16505a8d29e3fc63d9e7ec95ee71dba34c2a270be26
- [x] 180 unique job IDs
- [x] calls followed the frozen order
- [x] each call ID completed at most once
- [x] every request body was its job's body exactly
- [x] temperature 0, reasoning effort none, max_tokens 512 on every call
- [x] returned route is the pinned one
- [x] billing at or below the ceiling list price; no anomaly
- [ ] no failed calls — 1
- [x] all 180 scheduled IDs completed — 180
- [x] total committed within $2 — 0.072832
- [x] no reasoning tokens reported (reasoning off honoured) — 0 calls; 
- [x] format check passed

Format check: {"passed": true, "problems": [], "reasoning_tokens": {"01-D-generate": 0, "01-D-second": 0, "01-D-third": 0, "01-G-generate": 0, "01-G-second": 0, "01-G-third": 0, "01-K-generate": 0, "01-K-second": 0, "01-K-third": 0}}
