# Experiment 103 checks

- [x] bank SHA-256 equals the handoff's — e55c57ec71460436cc59ee2d6a99fa62d7393f59873325e1af61d793f0f3b101
- [x] schedule SHA-256 equals the handoff's and the frozen manifest's — b90329e848ef175cfd2207adb17deaa2939ca7ed41bd63797f950728c2520ba3
- [x] 480 unique job IDs, 120 per condition
- [x] calls followed the frozen order
- [x] each call ID completed at most once
- [x] every request body was its job's body exactly
- [x] temperature 0, reasoning effort none, max_tokens 512 on every call
- [x] returned route is the pinned one
- [x] billing at or below the ceiling list price; no anomaly
- [x] no failed calls — 0
- [x] all 480 scheduled IDs completed — 480
- [x] total committed within $2 — 0.134143
- [x] no reasoning tokens reported (reasoning off honoured) — 0 calls 
- [x] every finish_reason is stop — {'stop': 480}
- [x] format check passed

Format check: {"passed": true, "problems": [], "reasoning_tokens": {"01-D-generate": 0, "01-D-self1": 0, "01-D-generic1": 0, "01-D-self2": 0, "01-G-generate": 0, "01-G-self1": 0, "01-G-generic1": 0, "01-G-self2": 0, "01-K-generate": 0, "01-K-self1": 0, "01-K-generic1": 0, "01-K-self2": 0}}
