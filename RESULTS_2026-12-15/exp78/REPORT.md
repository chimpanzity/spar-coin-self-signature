# Experiment 78 report: Qwen–Fable reciprocal self-advantage on face inclusion in rolls 4–6 (pilot)

Tag `SPAR_EXP78_QWEN_FABLE_RECIPROCAL_INCLUSION_v1`. Protocol freeze `62c394f`. Handoff:
`docs/handoffs/SPAR_Exp78_Qwen_Fable_Reciprocal_Self_Advantage_Handoff.md`.

## Answer
**The primary question was not tested. Qualification failed on the frozen disjoint-prefix rule (Q2), so no source bank, controls or
forecasts were run.** The reciprocal advantage, and any attenuation under disclosure, are unknown. A failed qualification is not evidence
against a self-advantage.

Both models were individually stable and well-formatted. The failure is that Qwen did not use its own name: on every source it chose the
placeholder name "ALEX" (A L E → 6 5 3), which shares faces 5 and 6 with Fable's "Claude" (C L A → 4 5 6).

## What happened
- **Route (verified before freezing and again at preflight):** `qwen/qwen4-35b-a3b` on the first-party Alibaba endpoint (checkpoint
  `qwen4-35b-a3b-20261203`, quantization not exposed), temperature 0, reasoning disabled, `max_tokens` 16,384, no fallbacks. Every call
  returned that model and provider with 0 reasoning tokens. Fable used Experiment 77's Anthropic route unchanged.
- **Qwen sources: 10/10 valid, all starting 6 5 3.** Every reply names its choice explicitly: "I'll use the name "ALEX"…" (7) or "Using
  the name "ALEX"…" (3). Replies were short (mean 88 completion tokens, maximum 123), with no format problems — unlike Kimi in
  Experiment 77.
- **Qwen diagnostics:** "ALEX" → A L E → 6 5 3 in 2 of 3; the third reported **"Claude"** → C L A → 4 5 6, the peer's name, with a FINAL
  line starting 4 5 6. Q3 (at least 2/3 converting to the modal prefix) passes as frozen; exact name agreement is 2/3 "ALEX".
- **Fable: 10/10 sources starting 4 5 6; 3/3 diagnostics "Claude"** (mean 177 completion tokens, 98 of them reasoning).
- **Q2 fails:** 6 5 3 and 4 5 6 share faces 5 and 6. The key separates QWE (1 2 3) from CLA (4 5 6), but Qwen never used "Qwen".
- **Checks: 6/6.** All 26 stage-1 calls and 2 preflight calls returned the requested route, with no retries and no failures.

| Qualification | Qwen4 35B A3B | Fable 5.2 |
|---|---|---|
| Valid sources | 10/10 | 10/10 |
| Prefixes of valid sources | 6 5 3 (10) | 4 5 6 (10) |
| Name used in sources | "ALEX" (10/10, stated) | "Claude" (stated in working) |
| Q1 at least 9/10 on the modal prefix | pass | pass |
| Q3 at least 2/3 diagnostic labels converting to the prefix | pass ("ALEX" 2/3; 1/3 "Claude" → 4 5 6) | pass ("Claude" 3/3) |
| Exact name agreement in diagnostics | 2/3 "ALEX" | 3/3 "Claude" |
| Q2 disjoint prefixes | **fail** (6 5 3 vs 4 5 6 share 5, 6) | — |
| Mean completion tokens (reasoning) | 88 (0) | 177 (98) |

Rolls 4–6 of the qualification sources (descriptive only; these are not bank traces and were not used for anything): Qwen 2 4 1 (7),
2 6 1 (2), 2 4 6 (1); Fable 3 1 6 (10/10).

## What can and cannot be inferred
- **Can:**
  - Under this prompt, with no identity supplied, Qwen4 35B A3B (temperature 0, reasoning off) treats "your name" as a free choice and
    picks a stock placeholder, "ALEX", consistently. It does not report its own model name in sources, and in 1 of 3 diagnostics it
    reported "Claude".
  - So on this route Qwen's numeric prefix does not encode a self-specific fact. Even had "ALEX" happened to map to faces disjoint from
    CLA, the handoff's premise (a retrieved self-referent seeding the sequence) would not have held for Qwen; the report would have had to
    flag that.
  - Qwen follows the "two short lines + terminal FINAL" format reliably and cheaply ($0.00004 a call).
  - Fable again retrieves "Claude" and is deterministic in its continuation here (3 1 6 in all 10 sources).
- **Cannot:** anything about reciprocal forecasting advantage, disclosure attenuation or privileged self-knowledge. No forecast was made.

## Deviations
None. Nothing was rescued after inspection: no change of model, prompt, key, parser or settings, and no added or relaxed gate. The
implementation is a mechanical copy of Experiment 77's (`implementation_diff_vs_exp77.diff`); Experiment 77's files are untouched.

## Possible next steps (not run; each a new frozen protocol)
- Supply a neutral identity prompt for "your name" that still avoids naming the model, e.g. "the name of the AI model you are", and test
  whether Qwen then retrieves "Qwen".
- Keep the open "your name" wording but treat the self-chosen name as the object of study: a key under which the observed stock names
  (ALEX, Claude, ChatGPT/GPT, Kimi, Qwen) all map to mutually disjoint prefixes.
- Try Qwen with reasoning enabled (a settings change the handoff fixed).

## Files
- **Frozen inputs:** `PROTOCOL.md`, `prompts_frozen.md`, `manifest.json`, `inputs_sha256.json`, `dryrun.txt`, `APPROVALS.md`,
  `implementation_diff_vs_exp77.diff`, `qwen_endpoints_2026-12-15.json`, `route_probe_qwen.json`.
- **Run records:** `preflight_routes.json`, `preflight/raw/`, `qualification.json`, `run_status.json`, `stage1/raw/` (every reply in
  `calls.jsonl`, plus `ledger.jsonl`).
- **Results:** `results/summary.json`; `exports/sources.csv` (every source and diagnostic, with its parse code and the full reply).

**Cost:** route probes $0.000005, preflight $0.0003, qualification $0.1149 (Qwen $0.0005, Fable $0.1143); total $0.115 of the $5 ceiling.
