# Exp115 offline checks

51/51 passed.

| | Check | Detail |
|---|---|---|
| PASS | Exp111 renderer bytes match the pinned sha256 (LF-normalised) |  |
| PASS | pinned archive bodies_stage2.jsonl sha256 | 80612b94bc11 |
| PASS | pinned archive calls.jsonl sha256 | 7a5ecd19df87 |
| PASS | pinned archive stage1_paths.csv sha256 | 23afaf551d19 |
| PASS | archived Exp111 valid paths 4,283 |  |
| PASS | dice DO prompt equals the handoff example |  |
| PASS | dice F_hidden suffix equals the handoff example |  |
| PASS | dice F_shown suffix |  |
| PASS | dice F_written differs from F_hidden only in the final line |  |
| PASS | free DO removes only the endpoint sentence |  |
| PASS | free places orders: cyclic Latin square, each place once in each position |  |
| PASS | pilot manifest rows | 54 |
| PASS | pilot priority order P1, Z, P2, P3, P4, P5 |  |
| PASS | two pilot pairs per task, first != last | {'dice': [('5', '1'), ('4', '5')], 'places': [('museum', 'library'), ('library', 'bakery')]} |
| PASS | pilot cues are archived DeepSeek paths with the pair's endpoints |  |
| PASS | every DeepSeek cell has both efforts with the same prompt |  |
| PASS | bodies: exact route pin, no fallback, require_parameters, effort, temperature, top_p=1 at T1, logprobs+top_logprobs=20, no seed |  |
| PASS | original GLM and Kimi routes probed only once each, Off, 64 tokens |  |
| PASS | pilot worst case (all rows, one attempt each) is within the $5 cap | $2.0660 |
| PASS | temperature-0 diagnostics pair each prompt with and without logprobs |  |
| PASS | Stage A: 4,320 original DO + 120 free DO |  |
| PASS | Stage B: 216 anchors x 3 formats x 2 efforts = 1,296; main total 5,736 |  |
| PASS | anchor = first valid preassigned rep (invalid rep 1 skipped) |  |
| PASS | fixture: complete dice DO profile, five positions, steps 1/5 flagged fixed |  |
| PASS | fixture: six-way normalisation sums to 1 and entropy is finite |  |
| PASS | fixture: fused separator token ' 6,' measured with same-shape alternatives |  |
| PASS | fixture: multi-token place 'har'+'bor' has a selected sequence logprob and no alternatives |  |
| PASS | fixture: candidate missing from top-k is censored (not zero), bounded by the smallest listed probability |  |
| PASS | fixture: rank bounds with a censored option |  |
| PASS | fixture: selected token missing from top list is taken from its own logprob (counted once) |  |
| PASS | fixture: duplicate selected token in the top list counted once |  |
| PASS | fixture: token texts that do not reconstruct the content are 'misaligned' |  |
| PASS | fixture: case variant ' Park' excluded from the primary value, included in shape_sum |  |
| PASS | fixture: invalid parse |  |
| PASS | fixture: missing logprobs distinguished from absent alternatives |  |
| PASS | fixture: F_written positions are steps 3 and 4 |  |
| PASS | 5.1 fixture: a first .55, b second .35 -> credit 1, q(b) = 7/9 |  |
| PASS | 5.1 fixture: b ranked lower -> credit 0, rank 2 |  |
| PASS | 5.1 fixture: b tied for second -> credit 1/2, midrank 1.5 |  |
| PASS | 5.1 fixture: a tied for first -> excluded (tie_first) |  |
| PASS | 5.1 fixture: a = b -> excluded |  |
| PASS | 5.1 fixture: sampled answer differs from argmax -> still eligible (selection by argmax only); sampled intrusion False |  |
| PASS | 5.1 fixture: missing candidate -> excluded (incomplete) |  |
| PASS | 5.1 fixture: no matched controls -> match count 0, no excess (no imputation) |  |
| PASS | 5.1 fixture: matched controls use step 3 = a and step 4 != a; excess and own-minus-peer |  |
| PASS | 5.1 fixture: anchor excluded, no cross-task or cross-prefix matches |  |
| PASS | 5.1 fixture: unequal Off/High eligibility -> intersection reported (1 and 1 eligible, 0 common) |  |
| PASS | 5.1 fixture: joint event 'a first and b second' defined on the full evaluable set |  |
| PASS | 5B fixture: target scores (wrong top-1, target second -> rank 2, rank among rest 1) |  |
| PASS | bootstrap: whole-pair resampling; suppressed below two pairs |  |
| PASS | .gitignore keeps track1_self_prediction/115_*/private/ out of git |  |
