# Investigator decisions (SPAR_EXP47_DICE_GAP_PROBE_v1.0)

1. **Go-ahead (Chris, 2026-12-06):** "run this, no need to ask for permissions, just go ahead and run it and push adn commit it to github when you're done", with the dice gap probe handoff (revision 1.1). Under that instruction: freeze; run the OpenRouter routes locally and one Vast A100 rental under a $5 total hard cap (estimate about $2); then commit and push to `main`.
2. **OpenRouter routes** (chosen from endpoint metadata before any probe call): Qwen `tenstorrent/fp8` (reasoning off honoured in earlier runs), Mistral `parasail/bf16` (precision matches Vast).
