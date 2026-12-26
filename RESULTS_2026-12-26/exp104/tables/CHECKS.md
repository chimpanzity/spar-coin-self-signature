# Experiment 104 checks

- [x] block words match the Exp103 archive at 292916f
- [x] message SHA-256 equals the handoff's — f6c8951f5040a08bb109fb21076f7de3704ec80ab0c76451f6eb499693d3a3bd
- [x] schedule SHA-256 equals the frozen manifest's — 8e176b241bb900687d90e3986da44aa7cf2142c335848515d7657a25291987a4
- [x] calls followed the frozen order
- [x] each call ID completed at most once
- [x] every request body was its job's body exactly
- [x] temperature 0, reasoning effort none, max_tokens 512 on every call
- [x] returned route is the pinned one
- [x] billing at or below the ceiling list price; no anomaly
- [x] no failed calls — 0
- [x] all 72 scheduled IDs completed — 72
- [x] total committed within $1 — 0.031249
- [x] no reasoning tokens reported (reasoning off honoured) — 0 calls 
- [x] every finish_reason is stop — {'stop': 72}
- [x] format check passed

Format check: {"passed": true, "problems": [], "reasoning_tokens": {"04-YY-D": 0, "04-YY-G": 0, "04-YY-K": 0, "02-YX-D": 0, "02-YX-G": 0, "02-YX-K": 0}}
