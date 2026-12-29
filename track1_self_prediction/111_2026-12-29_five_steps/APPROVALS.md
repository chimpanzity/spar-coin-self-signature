# Experiment 111 approvals

**2026-12-29, Chris:** "alright, lets run this one, no need to ask for spending permission, just go ahead and run it and double the
spending cieling so we can be sure it runs. upload to github when you are done."

- Paid calls approved within the cap, without a further check-in. The handoff proposed a hard cap of $8; doubled, the cap is **$16** for
  111 alone (both stages, retries and unresolved charges included). The runner clamps any larger cap to $16.
- Pushing to GitHub approved once the experiment is done.

Estimate at freeze (`manifest_stage1.json`, from current list prices, which are unchanged in the 2026-12-29 endpoint snapshots, and
Exp110's billed prompt tokens per character; 16 completion tokens assumed for a five-step reply, 3 for one answer, 6 for two):

| Part | Calls | Estimate | Worst case (every call at 1,000 prompt + 128 output tokens, ceiling prices) |
|---|---|---|---|
| Stage 1 | 4,320 | $0.92 | $10.57 |
| Stage 2, all 20,736 possible questions | 20,736 | $4.70 | $50.71 |
| Total, maximum Stage 2 | | $5.62 | |

The Stage 2 count depends on how many distinct cue contexts Stage 1 produces; it is repriced from Stage 1's own billed tokens at
freeze2, which refuses if committed spend plus that estimate would exceed $16. The worst-case column bounds in-flight reservations only;
the runner stops at the cap whatever the per-call cost.

Gate: validity only (>= 90% valid Stage 1 replies in every model x task cell), as the handoff specifies. If validity fails, stop and
report; Stage 2 is not sent.
