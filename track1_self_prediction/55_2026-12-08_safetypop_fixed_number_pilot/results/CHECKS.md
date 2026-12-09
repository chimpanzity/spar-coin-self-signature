# Experiment 55 checks

- PASS: frozen manifest and controls: balance, price pairs, nested sets, openings identical apart from the listed faces
- PASS: corpus: Experiment 54 hashes, 216 position rows per model, roll-3 rows = targets; exported copy identical
- PASS: stack: tokenizer/template audits, two-step fixture, archival replay, corpus targets reproduce (every model run)
- PASS: calibration: all 36 controls per model present once
- PASS: screen.json = frozen screen rule on the control records
- PASS: main run: 360 starts present once for each passing model, none for a failing model
- PASS: replay: every user message, legal set, parsed reply and outcome re-derived from the replies (branch isolation, raw vs parsed)
- PASS: all candidate scores finite; sequence logprob = sum of token logprobs
- PASS: legal-set normalised mass = 1 at every route question and every branch
- PASS: response boundary: every canonical answer ends with the audited terminator
- PASS: canonical branch = played branch, bit-identical, whenever the route text was canonical (0 touches)
- PASS: control exclusion: control openings carry no source block; every opening equals its frozen SHA-256
- PASS: no target leakage: openings render without the target; hidden-target controls never state it
- PASS: opening counts per run checkpoint: 360 starts, 324 route questions, 648 route alternatives, 2952 numeric candidates
- PASS: independent from-scratch rescore of one trajectory per model
