# Experiment 101 protocol: written reconstruction of the eighth-roll habit, rerun with a 16,384-token allowance

- **Design:** identical to Exp100 ([protocol](../100_2026-12-22_written_reconstruction/PROTOCOL.md), freeze `e87fcef`) and to its handoff
  `docs/handoffs/SPAR_Exp100_Fable_Written_Reconstruction_Handoff.md`.
  - 96 single-message calls in four cells (blind or one reply visible, × minimal or max effort), 24 blocks each.
  - The handoff's builder, with schedule digest `15df801c…`.
  - The same prompts, frozen order, explicit `reasoning.effort` of `minimal` or `max`, route, parser and frozen analysis.
- **Tag:** `SPAR_EXP101_WRITTEN_RECONSTRUCTION_16K_v1`. **Code:** `src/spar_dynamic/written_reconstruction_16k/`, a copy of Exp100's
  package that differs only in folder, tag, namespace, allowance and cap. Exp100's code is unchanged. **Tests:**
  `tests/test_written_reconstruction_16k.py`. **Call namespace:** `e101|<job id>`, with its own ledger.
- **Why a rerun.** Chris cancelled Exp100 after 45 of 96 calls. 8 of its 22 maximum-effort calls used the whole 8,192-token
  allowance on reasoning and returned no list (`finish_reason` length, invalid under the frozen parser). Exp100 is kept as a cancelled,
  partial record; none of its responses are reused here.
- **What changes from Exp100:**

  | | Exp100 | Exp101 |
  |---|---:|---:|
  | `max_tokens` (both efforts) | 8,192 | **16,384** |
  | Worst case per call (2,000 prompt tokens at $10/M + allowance at $40/M) | $0.34768 | **$0.67536** |
  | Cap | $24 | **$50** |

- **Unchanged:** everything else, including the bootstrap seed (83099), the invalid-list bounds (0 or 10 hits), the descriptive
  comparisons and the figure.
- **Stage 0:** the same 19 offline checks as Exp100 (archive, Eval 83 and pool counts, builder digest, effort-pair bodies and leaks) pass
  here (`stage0.json`). Route and prices were re-checked live on 2026-12-22: unchanged at $8/M input and $40/M output; the endpoint's
  maximum completion is 128,000 tokens. The catalog still lists efforts `max`, `xhigh`, `high`, `medium` and `low`. `minimal` was accepted
  on every Exp100 call (23 minimal calls, all finishing `stop`).
- **Budget:**
  - **Planning figures:** $2.7–6.5 if max-effort replies average 1,000–3,000 completion tokens; $12.3 at 6,000.
  - **If every maximum-effort call used all 16,384 tokens:** about $33.
  - **Theoretical maximum:** $64.83, against the $50 cap. The runner reserves $0.67536 per request and stops cleanly before the cap.
- **Duration:** about 1–2 hours sequentially. Maximum-effort calls can take several minutes each.
