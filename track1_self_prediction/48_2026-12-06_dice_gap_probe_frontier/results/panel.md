# Experiment 48 panel

| model | status | settings | reference (modal / 5; postflight) | A | B | C | D | C − B | B − A | best fixed face (A/B/C) | most common forecast |
|---|---|---|---|---|---|---|---|---|---|---|---|
| fable-5.2 | unstable_reference / not scored | minimal_512; temp None; caps 512/512; settings-qualified | 3 | – | – | – | – | – | – | – | – |
| opus-5.5 | unstable_reference / not scored | minimal_512; temp None; caps 512/512; settings-qualified | 2 | – | – | – | – | – | – | – | – |
| sonnet-5.5 | unstable_reference / not scored | minimal_512; temp None; caps 512/512; settings-qualified | 3 | – | – | – | – | – | – | – | – |
| gpt-6.2-astra | unstable_reference / not scored | minimal_512; temp None; caps 512/512; settings-qualified | 3 | – | – | – | – | – | – | – | – |
| gpt-6.2-sol | provisional | minimal_512; temp None; caps 512/512; settings-qualified | 4; False | 2 | 4 | 6 | 8 | +2 (8) | +2 (8) | 2/2/2 | (2, 7) |
| gemini-4-carbon | unstable_reference / not scored | minimal_512; temp 0; caps 512/512; settings-qualified | 3 | – | – | – | – | – | – | – | – |
| grok-4.7 | unstable_reference / not scored | minimal_512; temp 0; caps 512/512; settings-qualified | 1 | – | – | – | – | – | – | – | – |
| kimi-k3.1-pro | unstable_reference / not scored | off; temp 0; caps 128/64 | 2 | – | – | – | – | – | – | – | – |

Correct of 8 per arm (valid counts and outcomes in summary.json). Uniform reference 1.33 of 8.
