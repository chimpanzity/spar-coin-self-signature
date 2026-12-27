# 107d · Word Paths: where does the path get lost? (DeepSeek, GLM, Kimi)

| Status | Freeze | Cost |
|---|---|---:|
| **Complete, `AWAITING_107D_REVIEW`.** Given the place, two separate forecasts (thing, then type) both hit on 27.9% of rows; one forecast across the hidden thing hits on 19.6%. D1 = +8.3 pp [+2.1, +13.3], mostly GLM; not explained by position habits (positional D1 +0.7). Forecasting matches direct choice when only the type is open (T0 − S0 −2.1 pp) but falls behind when the thing is hidden (T1 − S1 −17.1 pp). Writing the thing did not help direct choice (G1 − S1 −5.0 pp). Checks 33/33 | `272201b` | $0.602 billed (107 total $1.856 committed of $16) |

**Design.** Each model's original 107c G path on each of the 80 displays is the answer key. 8 conditions × 80 displays × 3 models =
1,920 calls at temperature 0:
- P0, H0, T1, T0: forecasts of place, thing or type, given none, the place, or the place and thing;
- S1, S0: direct type choice with the place, or place and thing, fixed;
- G1: direct thing-and-type choice with the place fixed;
- G2: a fresh repeat of G.

107c T2, S and W are reused, not rerun. The 107c folder is unchanged.

[Report](REPORT.md) · [protocol](PROTOCOL.md) · [tables](results/tables.md) · [figure](figures/d_accuracy_and_d1.png).

**Commands** (with `PYTHONPATH="src;."`):

```text
python -m spar_dynamic.word_paths_hidden_step verify-key  # offline: appendix, 107c raw cross-check, pin to 54c1acf, baseline counts, scoring key
python -m spar_dynamic.word_paths_hidden_step freeze      # offline: manifest, bodies, prompts, design.csv, input hashes
python -m spar_dynamic.word_paths_hidden_step dryrun      # offline: fake run, resume, stops, refusals, quality pause, synthetic data
python -m spar_dynamic.word_paths_hidden_step validate    # offline: schedule and body digests against the manifest
python -m spar_dynamic.word_paths_hidden_step run         # paid: the 1,920 frozen rows only; read-only once complete
python -m spar_dynamic.word_paths_hidden_step analyse     # results/, figures/, run_record.json
python tests/word_paths_hidden_step_appendix.py           # the handoff appendix acceptance checks (offline)
```
