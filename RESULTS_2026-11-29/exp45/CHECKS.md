# Experiment 45 post-run checks

| check | result |
|---|---|
| every frozen cell collected exactly once (384 + 8 REF) | pass |
| inputs equal the frozen design | pass |
| frozen files rebuild byte for byte | pass |
| G0 reproduces the archived greedy sequence (both models) | pass |
| boundary audit for every assistant prefix | pass |
| K = 7 anchors reproduce Experiment 44 (gate) | pass |
| all 120 archived counterparts reproduce Experiment 44 (inputs, output, |dp| <= 0.01) | pass |
| boundary scored twice bit-identical, generation matches boundary, full pass within 0.25 | pass |
| six candidate faces are six distinct single tokens | pass |
| Qwen prompts end with the empty think block | pass |
| Mistral prompts are one user message, no system prompt | pass |
| raw file hashes equal the host records | pass |

Information (not gates):

```json
{
 "archive_bit_identical": {
  "qwen": "60/60",
  "mistral": "60/60"
 },
 "max_floor_dp": 0.03673976569793186
}
```
