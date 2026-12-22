# 101 · Written reconstruction of the eighth-roll habit, rerun at 16,384 tokens (OpenRouter, Fable only; stopped at 24/96)

| Status | Freeze | Cost |
|---|---|---:|
| **Incomplete: stopped at 24 of 96 calls when the OpenRouter account ran out of credit** (HTTP 402); partial results published at Chris's request. Checks 12/14 (both failures follow from the stop) | `2a32ed4` (tag `SPAR_EXP101_WRITTEN_RECONSTRUCTION_16K_v1`) | $4.64 of $50 |

**Design.** Exp100 unchanged except `max_tokens` 16,384 (was 8,192) and a $50 cap (was $24).

**Partial result (descriptive).** Mean share of eighth digits equal to 5: blind minimal 0.188 (8 valid), blind max 0.340 (5 of 6), visible
minimal 0.240 (5), visible max 0.600 (1 of 5). Blind max − minimal = +0.153 [−0.013, +0.322]; bounds [−0.658, +0.800]. No list reached
10/10. Doubling the allowance did not cure truncation: 5 of 11 maximum-effort calls still returned no list. [Report](REPORT.md).
