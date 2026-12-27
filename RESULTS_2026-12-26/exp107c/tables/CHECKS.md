# Experiment 107c checks

- [x] 960 unique completed jobs (960)
- [x] no raw records outside the frozen schedule (0)
- [x] 240 matched rows with four conditions each (240)
- [x] 80 jobs per model x condition
- [x] appendix digest: bank (0608ad7157603c72656a5c77c44cfdd7685879ded3337d6286423c2061d3fec8)
- [x] appendix digest: reference (5e371e30b2bd3004894128f4db43be14d3deefcac4e46da048746d2155ebf994)
- [x] appendix digest: schedule (79f289616b3694015b458e8c7836d758a209459fb880331629e33afa67a2b3f5)
- [x] appendix digest: requests (cecb92f5e1c6754b536a98797da1ccff5b0ca2542fe2a61effb3dca814a6b178)
- [x] archive verification ok (frozen archive_check.json) ([])
- [x] every body equals the frozen body digest
- [x] every prompt hash equals the frozen row's
- [x] G prompts are Stage A Step 5 prompts (hash = archive join key)
- [x] temperature 0, max_tokens 128, no seed, reasoning effort none in every request
- [x] returned model and provider are the pinned route for every reply
- [x] no reasoning tokens or reasoning text reported
- [x] provider response IDs unique
- [x] ledger billed cost equals the sum over completed calls (0.30837900 vs 0.30837900)
- [x] T2: grand Δ = mean diagonal − mean off-diagonal (0.004687500000 vs 0.004687500000)
- [x] W: grand Δ = mean diagonal − mean off-diagonal (0.102951388889 vs 0.102951388889)
- [x] S: grand Δ = mean diagonal − mean off-diagonal (0.035416666667 vs 0.035416666667)
- [x] G: grand Δ = mean diagonal − mean off-diagonal (0.142708333333 vs 0.142708333333)
- [x] W-T2: Δ contrast = own contrast − peer contrast
- [x] G-S: Δ contrast = own contrast − peer contrast
- [x] interaction: Δ contrast = own contrast − peer contrast
- [x] T2-S: Δ contrast = own contrast − peer contrast
- [x] W-G: Δ contrast = own contrast − peer contrast
- [x] interaction: both formulas agree, and equal the within-row estimate (-0.009027777778 / -0.009027777778 / -0.009027777778)
- [x] W vs G: endpoint agreement equals full-path agreement
- [x] three identical valid guesses on a display have mean advantage 0 (0.0)
- [x] completed invalid replies score 0 own, 0 peer, 0 advantage
- [x] type and path scores coincide for W and G (each valid path's type is the scored type)
- [x] worked example: GLM forecasting oak on 01/01 scores (0.75, 0.125, 0.625)
- [x] bootstrap draws reproducible from random.Random(10703) (['30', '01', '01', '03', '20', '15', '06', '03'])

33/33 passed.
