# Experiment 59 checks

| Check | Result | Detail |
|---|---|---|
| call ids unique across all stores (no rebilling on resume) | PASS | 1793 calls |
| every call: Opus route, returned anthropic/claude-opus-5.5 via Anthropic | PASS | [] |
| every request: max_tokens 2048, reasoning effort minimal | PASS | 0 off |
| no reasoning text stored | PASS |  |
| source and commit requests equal the Experiment 58 renderers for the prefix alone (no key, id or history) | PASS | 0 off |
| every fork rebuilds byte for byte from the item's saved commit reply, its fixed order and one price (fork equality, replay) | PASS | 1408 forks, 0 off |
| decision calls only at scheduled prices (discovery: coarse + refinement; validation: G) | PASS | [] |
| forks only for keyed items with valid digits; commits only for keyed items | PASS | [] |
| discovery and validation stores hold only their own items | PASS |  |
| phase order (each panel's keys before its commitments; coarse before refinement) | PASS | smoke<control:ok, control<source_D:ok, source_D<commit_D:ok, commit_D<decide_D_coarse:ok, decide_D_coarse<decide_D_refine:ok, source_V<commit_V:ok, commit_V<decide_V:ok |
| frozen_prices.json committed before the first validation call | PASS | commit 2026-12-08T23:18:52-05:00, first V call 2026-12-09T04:18:56.229494+00:00 |
| frozen_prices.json replays from discovery action counts | PASS |  |
| selector output unchanged with every discovery source (key) deleted | PASS |  |
| label order balanced (18/18 per block; each prefix twice per order in validation) | PASS |  |
| schedules equal the frozen design CSVs | PASS |  |
| total spend within the $25 cap; ledgers equal per-call usage.cost | PASS | $5.5785 |
| control gate replays from saved replies | PASS |  |
| no credential strings in raw files | PASS |  |

18/18 pass.
