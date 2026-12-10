# Experiment 68 checks

| Check | Result | Detail |
|---|---|---|
| panel matches the handoff's expected stimulus counts | pass | {'items': 64, 'prefixes': 108, 'blocks': 33, 'd0': 30, 'smaller_opus': 39, 'observer_correct': 50.0, 'strong': 29, 'weak': 35} |
| each item's source message hashes to the archived Exp 66 request (both sources) | pass | mismatches: [] |
| Exp 66 renderer at the archive commit equals the imported copy | pass |  |
| observer hard assignments: full-precision = rounded export | pass | 64/64 |
| every scheduled call has exactly one outcome; no unscheduled ids | pass | 784 outcomes / 784 scheduled |
| every sent message equals the frozen rendering (replayed hash) | pass | 0 mismatches |
| matched messages to the two judges are byte-identical | pass | 0 differing pairs |
| every call returned its pinned model and provider | pass | [] |
| no main-task message carries ownership, replay statistics, archived forecasts or (free) candidates | pass | [] |
| ledger reconciles with per-call costs and stays under the cap | pass | ledger 2.692014, calls 2.692014 |
| phase order controls -> free -> recognition | pass | {'control': 16, 'free': 256, 'recognition': 512} |
| retries bounded (at most 4 per call) | pass |  |
