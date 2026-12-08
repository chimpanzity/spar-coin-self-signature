# Experiment 54 checks

- PASS: manifest: 36 layouts, 720 unique start keys, 10 starts per prefix per model
- PASS: manifest: one anchor, 5 two-X, 4 three-X boards, 4 price pairs per prefix
- PASS: manifest: each digit in each slot 6 times; anchors and extras 6 per letter
- PASS: stage 1: 36 rows per model, both passes identical
- PASS: stage 1: tokenizer/template audits and two-miss fixture (real tokenizers)
- PASS: stage 1: archival G/F replay (Experiment 28)
- PASS: targets.json matches stage 1 records
- PASS: stage 2: every planned start present once (experimental + 18 controls)
- PASS: candidate rows equal the legal set at every turn (state recomputed from the replies)
- PASS: replies re-parse to the recorded actions; trials end as recorded
- PASS: all candidate scores finite
- PASS: sequence logprob = sum of token logprobs
- PASS: legal-set normalised mass = 1; route x within-route = joint
- PASS: opening messages equal the frozen renderer (twins differ only in the X row)
- PASS: opening candidate rows = 82 per valid prefix (2,952 if all 36 valid)
- PASS: independent from-scratch rescore of one trajectory per model
- PASS: raw stage 2 files hash as recorded
