# Experiment 110 report: stopped at the gate after Stage 1

Protocol `SPAR_EXP110_TWO_WAY_ROLL_GAP_v1` · Stage 1 freeze `c015d44` · 4,680 Stage 1 calls, 2026-12-29 · status
**`STOPPED_AT_GATE_AWAITING_CHRIS`**. No Stage 2 call was sent. Every number below comes from
[`results/gate_report.md`](results/gate_report.md) and [`results/gate_report.json`](results/gate_report.json).

## What happened

Stage 1 ran in full: 2,880 walk picks and 1,800 dice sequences at temperature 1, with walk and dice blocks alternating. The
handoff's gate then failed for both tasks, on the benchmark-gap rule only.

| Task | Valid D / G / K | Benchmark gap, forward | Benchmark gap, backward | Needed |
|---|---|---|---|---|
| Walks | 874 / 902 / 935 of 960 | +11.8 [+9.8, +13.8] | **+7.4 [+5.7, +9.1]** | 10 each way |
| Dice | 598 / 600 / 598 of 600 | **+4.9 [+2.7, +7.4]** | **+5.0 [+2.6, +7.7]** (0.0499) | 5 each way |

Validity passed everywhere, with the lowest at 91% (DeepSeek walks). The frozen reading of "if a task fails, stop and report" is that
no Stage 2 call is sent for either task. No map, opening or model was dropped, and no threshold was rounded. The dice gaps miss by
about a tenth of a point, but both intervals span roughly 3 to 8 points, so the gate's outcome there is close to chance.

## Why the gap is small

The benchmark is an observer that predicts each pick from the same model's other picks. It is already right most of the time with
the middle hidden, so showing the middle has little left to add.

| Task | Direction | Observer, middle shown | Observer, middle hidden |
|---|---|---|---|
| Walks | Forward | 83.4% | 71.7% |
| Walks | Backward | 85.8% | 78.4% |
| Dice | Forward | 88.9% | 84.0% |
| Dice | Backward | 94.1% | 89.1% |

At temperature 1, the models' picks are concentrated:

| Task | Model | Distinct paths in 20 requests | Share of the most common path |
|---|---|---:|---:|
| Walks | DeepSeek | 4.9 | 65% |
| Walks | GLM | 6.5 | 48% |
| Walks | Kimi | 3.4 | 80% |
| Dice (rolls 3–5) | DeepSeek | 3.7 | 65% |
| Dice (rolls 3–5) | GLM | 4.4 | 64% |
| Dice (rolls 3–5) | Kimi | 3.1 | 74% |

- On a walk map, a typical model uses only 2 to 3 of the 4 stops.
- Kimi's walk benchmark gap is the smallest (+4.7 forward, +5.5 backward). GLM's forward gap is the largest (+16.7).
- The handoff's planning simulation assumed more spread than this. Its expected +17 to +21 points for an ideal predictor on the map
  is not what these models' choices allow.

## Invalid Stage 1 replies (excluded and counted)

- **Walks, 169 in total:**

  | Model | Invalid | Main causes |
  |---|---:|---|
  | DeepSeek | 86 | 75 used a word from the wrong level or not on the map (for example "station or school, planetarium, temple or barn"); 9 paths did not connect; 1 gave two words; 1 was cut off at 128 tokens |
  | GLM | 58 | 27 listed 4 to 15 places instead of three; 23 used a wrong-level word; 8 paths did not connect |
  | Kimi | 25 | 22 used a wrong-level word; 3 paths did not connect |

- **Dice, 4 in total:** Kimi twice gave the digits of pi ("3 1 4 1 5 9 2 6 5 3", which contains a 9). DeepSeek once gave a sequence
  with the wrong opening and once answered in prose.

## Run and spend

- **Calls:** 4,680 of 4,680 completed, with 7 technical retries and no failures. One reply was cut off at the token limit and
  counted invalid.
- **Spend:** billed $1.151; with $0.021 of unknown bills held at worst case, $1.172 committed of the $8 cap.
  The estimate was $1.10 for Stage 1.
- **Halts:** none.

## Deviations

- **No Stage 2**, as the frozen gate requires.
- **Gate report command added after the freeze:** I added `gatereport` to `src/spar_dynamic/two_way/__main__.py` once the gate had
  failed. It only reads Stage 1 and writes the gate report and `stage1_paths.csv`. The frozen run, freeze and analysis code is
  unchanged.
- **Status:** the experiment ends at `STOPPED_AT_GATE_AWAITING_CHRIS`, not `AWAITING_110_REVIEW`.
- **Files not produced:** the main four-panel figure, the full `analyse` output and the release tag, because Stage 2 did not run.

## For Chris to decide

Nothing further runs without your decision. The options I see:

1. **Stop here.** The result itself is informative: on these tasks, these models choose so predictably that hiding the middle step
   costs an outside observer only 5 to 12 points.
2. **Waive the gate and run Stage 2 as frozen.** The walk questions are fixed, and the dice questions would be built from these Stage 1
   rolls. That would cost about $2.9 more, within the $8 cap. The excess-gap measure would still subtract the benchmark, but with a
   small benchmark gap there is little room to find a gap beyond it.
3. **Change the design to produce more spread in the picks,** such as more maps, or prompts that make the middle choice matter more.
   That would be a new protocol, and it may not raise the spread.
