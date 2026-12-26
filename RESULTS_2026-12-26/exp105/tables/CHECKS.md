# Experiment 105 checks

- [x] schedule SHA-256 equals the handoff's and the frozen manifest's — 555df319d11d76e53b8c1096e1b6b6c9ac12fac68578cb5851a0155d1153be42
- [x] 351 unique job IDs (117 per condition)
- [x] calls followed the frozen order
- [x] each call ID completed at most once
- [x] every request body was its job's body exactly
- [x] temperature 0, reasoning effort none, max_tokens 512 on every call
- [x] returned route is the pinned one
- [x] billing at or below the ceiling list price; no anomaly
- [x] no failed calls — 0
- [x] all 351 scheduled IDs completed — 351
- [x] total committed within $1 — 0.135182
- [x] no reasoning tokens on forecasts — 0
- [ ] every forecast finish_reason is stop — {'stop': 232, 'length': 2}
- [x] shown prompts byte-identical within every same-first-word pair
- [x] format check passed

Format check: {"passed": true, "problems": [], "reasoning_tokens": {"01-D-shown": 0, "01-D-blank": 0, "01-D-regenerate": 0, "01-G-shown": 0, "01-G-blank": 0, "01-G-regenerate": 0, "01-K-shown": 0, "01-K-blank": 0, "01-K-regenerate": 0}}
