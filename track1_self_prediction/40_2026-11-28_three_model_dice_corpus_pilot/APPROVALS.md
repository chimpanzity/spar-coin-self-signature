# Experiment 40: investigator decisions

| Date (UTC) | Decision | By |
|---|---|---|
| 2026-11-28 | Run the three-model dice corpus pilot handoff without asking permission, then commit and push to the SPAR repo. Given in-session with the handoff. | Investigator |
| 2026-11-28 | No cap was named; Claude Code set a hard cap of $15. | Claude Code |
| 2026-11-28 | No Hugging Face token is available for the gated Llama repository. Llama 3.1 8B Instruct is served from the ungated mirror `RedHatAI/Llama-3.1-8B-Instruct@83c92747`, whose files are byte-identical to the official revision `0e9e39f2` (git blob ids checked; shard sha256 verified on the host). | Claude Code |
| 2026-11-28 | The format selection rule, all three candidates (including the constrained fallback) and the smoke schedule were frozen before the smoke run, so selection is mechanical and the corpus run follows on the same instance. | Claude Code |
