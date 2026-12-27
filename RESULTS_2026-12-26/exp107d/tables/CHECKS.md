# Experiment 107d checks

- [x] 1,920 unique completed jobs (1920)
- [x] no raw records outside the frozen schedule (0)
- [x] 240 matched rows with eight new conditions each (240)
- [x] 80 jobs per model x condition
- [x] appendix digest: bank (0608ad7157603c72656a5c77c44cfdd7685879ded3337d6286423c2061d3fec8)
- [x] appendix digest: c107 (ba70acf4a7999045eaedb4dbd2425105a1e07f212d35819ee58855929fabac68)
- [x] appendix digest: targets (c62c0ea4407f32ea0117a080c34646fb3c0ed76c2bbf981d83bb99cfcf64d59b)
- [x] appendix digest: schedule (e5f2e5a389b7196aaa59184a15e7bb130f0e9107da7747f7b5368bb83b664d71)
- [x] appendix digest: requests (ffbe76d7fecd39bb1ead1b7a37b5db1379c08d5e65b977c1b27dcc898d1df1c8)
- [x] answer-key verification ok (frozen archive_check.json) ([])
- [x] every body equals the frozen body digest
- [x] every prompt hash equals the frozen row's
- [x] G2 prompts are the 107c G prompts (Step 5 hash = base hash)
- [x] temperature 0, max_tokens 128, no seed, reasoning effort none in every request
- [x] returned model and provider are the pinned route for every reply
- [x] no reasoning tokens or reasoning text reported
- [x] provider response IDs unique
- [x] ledger billed cost equals the sum over completed calls (0.60183582 vs 0.60183582)
- [x] D1 raw mean = (parts only − T1 only) / 240 (0.08333333333333333 vs (41 − 21) / 240)
- [x] four cells sum to 240
- [x] balanced roster: menu-weighted D1 equals the raw mean
- [x] menu-weighted D1 = menu-weighted J1 − menu-weighted T1
- [x] J1 hits are H0 x T0 within rows (never a product of rates)
- [x] J2 hits are P0 x H0 x T0 within rows
- [x] interaction: both formulas agree with the within-row estimate
- [x] 107c baseline: T2 32, S 33, W 75 matches with own G of 240
- [x] non-compliant replies score 0
- [x] every hit is a compliant reply equal to the key at the requested level
- [x] G1 compliant replies are legal thing-type pairs under the supplied place
- [x] G position counts 122/61/57, 76/127/37, 68/88/84
- [x] 107c T2 leaves the first place 25/121 when G stays, 19/118 when G leaves
- [x] 54 T1 specificity pairs on 40 displays
- [x] bootstrap draws reproducible from random.Random(10704) (['30', '01', '15', '03', '15', '13', '30', '15'])

33/33 passed.
