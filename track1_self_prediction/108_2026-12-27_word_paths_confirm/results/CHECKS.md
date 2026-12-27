# Experiment 108 checks

- [x] 660 Stage 1 jobs resolved
- [x] 6570 Stage 2 jobs resolved (10 per eligible unit) (6570 / 6570)
- [x] no raw records outside the frozen manifests (0)
- [x] Stage 1 digests equal the appendix
- [x] frozen key equals an independent reparse of the Stage 1 raw replies (1dd030a72e9302f0f33efb9dde37fbf0537094cca075f0363b3780b3e7848456)
- [x] Stage 2 schedule rebuilt from the key equals the frozen schedule
- [x] Stage 2 request digest equals the frozen digest
- [x] key gate: at least 200 valid keys per model, every model x menu cell non-empty ({'D': 220, 'G': 220, 'K': 217})
- [x] every unit has all ten conditions once
- [x] every body equals its frozen body digest
- [x] G2 bodies equal the Stage 1 G bodies of the same unit
- [x] temperature 0, max_tokens 128, no seed, reasoning effort none in every request
- [x] returned model and provider are the pinned route for every reply
- [x] no reasoning tokens or reasoning text reported
- [x] provider response IDs unique
- [x] ledger billed cost equals the sum over completed calls (2.46329808 vs 2.46329808)
- [x] committed spend within the $6 cap
- [x] non-compliant replies score 0
- [x] every hit is compliant
- [x] row identity S1 − T1 = (S1 − X1) + (X1 − F1) + (F1 − T1) in every unit
- [x] H1 menu estimate = gap1 − gap0 estimates
- [x] H1 menu estimate = (S1 − T1) − (S0 − T0) from accuracies
- [x] interaction = (IW1 − W1) − (I1 − T1)
- [x] combined = (I1 − T1) + (IW1 − I1)
- [x] W1 and IW1 compliant replies are legal thing–type pairs under the key's place
- [x] specificity pairs have identical prompt text within each pair for every place-only condition ([])
- [x] held-out menus: none transmitted before 108 (frozen exposure audit)
- [x] bootstrap draws reproducible (appendix interval is deterministic)

28/28 passed.
