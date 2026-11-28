# Experiment 39 checks

- PASS: numeric replay (Exp 28 generation, Exp 31 scoring, Exp 29 completion, Exp 38 SLOT and policy)
- PASS: letter token preflight
- PASS: archival replay at phase B
- PASS: manifest hashes unchanged at phase B
- PASS: stage 1 replicates identical
- PASS: bank seed repeat identical
- PASS: stage 2 incremental replicates bit-identical
- PASS: stage 2: 16 streams
- PASS: stage 3 cells complete
- PASS: stage 4: first-answer replicate bit-identical, equals generation step
- PASS: stage 5: policy copies identical
- PASS: stage 5: prompts complete, first-answer replicate bit-identical
- PASS: stage 5 k = 5 anchors equal stage 4 prompts
- PASS: stage 5 anchors give the stage 4 answer distributions
- PASS: raw file hashes

Full-pass floor (stage 3 and 5): max |dp| = 0.0351
