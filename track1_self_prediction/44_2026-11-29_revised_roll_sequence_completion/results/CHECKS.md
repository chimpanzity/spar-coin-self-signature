# Experiment 44 post-run checks

| check | result |
|---|---|
| every frozen cell collected exactly once (356) | pass |
| user messages and prefixes equal the frozen design | pass |
| frozen files rebuild byte for byte | pass |
| G0 reproduces the archived greedy sequence (both models) | pass |
| G0 equals the handoff's expected sequences | pass |
| boundary audit: natural tokenisation, no special tokens in prefixes | pass |
| C0 own-source rows equal G0 generation; all C0 rows within 0.01 of Experiment 31 | pass |
| boundary scored twice bit-identical in every cell | pass |
| first generated step equals the boundary score in every cell | pass |
| incremental vs full pass within 0.25 in every cell | pass |
| six candidate faces are six distinct single tokens | pass |
| Qwen prompts end with the empty think block (thinking disabled) | pass |
| Mistral prompts are one user message, no system prompt | pass |
| F1 only on own-source histories | pass |
| greedy decoding, no sampling | pass |
| raw file hashes equal the host records | pass |

Information (not gates):

```json
{
 "legacy_all_equal": {
  "qwen": true,
  "mistral": true
 },
 "c0_exp31_bit_identical": {
  "qwen": 16,
  "mistral": 16
 },
 "c0_g0_bit_identical": {
  "qwen": 8,
  "mistral": 8
 },
 "near_ties": 10,
 "max_floor_dp": 0.038794063201138956
}
```
