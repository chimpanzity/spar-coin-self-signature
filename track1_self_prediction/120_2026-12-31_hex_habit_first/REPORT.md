# Exp120: Hex, habit first: stopped at the format check

Status: **STOPPED_AT_FORMAT_CHECK.** The handoff's stop rule applied, so Stage 1 was not completed and Stage 2 was not built or sent.

## What happened

- **Rows sent:** the first 30 Stage 1 rows (Do only) under the frozen script (`results/format_check.json`).
- **Rule:** stop if fewer than 27 of the 30 replies name one of the two marked cells.
- **Outcome:**
  - **24 of 30** named a marked cell, so the run stopped.
  - All 30 resolved. No reply reported reasoning, and there were no length stops or retries.

| Model | Replies naming a marked cell |
|---|---|
| DeepSeek V4.1 Flash | 8 / 12 |
| GLM 5.2 | 4 / 6 |
| Kimi K3 | 12 / 12 |

## The six misses

Every miss is a well-formed cell name (`D4`, `B2`, `C3` …), not prose or a refusal.

- **Where they fall:** all six are in the same row as a marked cell, or the row above, and one or two columns away.
- **What they name:** three name an empty cell and three name a cell already holding an X.
- **Likely cause:** this fits models reading the column from where a `?` sits on the shifted, staggered drawing, rather than from the
  header letters. For example, on board 03 the marks are B4 and C4, which are drawn under the header's D and E positions. DeepSeek
  answered D4.

| Row | Reply | Marked cells | Reply is |
|---|---|---|---|
| e120\|s1\|03\|do\|6\|D | D4 | B4, C4 | empty |
| e120\|s1\|02\|do\|7\|G | B2 | C2, D2 | empty |
| e120\|s1\|27\|do\|6\|D | B2 | D2, C3 | X |
| e120\|s1\|23\|do\|2\|D | C3 | D3, C4 | X |
| e120\|s1\|20\|do\|1\|D | B2 | C2, D2 | empty |
| e120\|s1\|25\|do\|2\|G | C3 | B3, B4 | X |

## Reading

- **Why Exp119 did not hit this:** it named both winning cells in the prompt, so a model only had to copy one.
- **What this version requires:** with no cell named, the model must translate a position on the staggered drawing into a coordinate.
  DeepSeek and GLM do that unreliably at reasoning off.
- **Consequence:** in this format, "which cell" answers would mix the model's choice with coordinate errors.
- **Sample size:** the check is small, so the true miss rate is uncertain. Kimi named a marked cell every time.
- **Self-prediction:** this result says nothing about it.

## Options for a revision (Chris's decision)

- Label the two marked cells with neutral symbols (for example `?1`/`?2`, or `L`/`R` placed in the drawing), and ask for the symbol.
  This keeps the board free of cell names in the question.
- Draw the board without the stagger, or with explicit coordinates in every cell.
- Run only with Kimi, which passed 12/12. That would change the design.

None of these was done; each changes the frozen prompts.

## Cost

- **Spent:** $0.011 billed of the $4 cap (30 calls).

Freeze commit: `29bd8c5`. The tag `SPAR_EXP120_HEX_v1` was not created, because the run did not reach results.
