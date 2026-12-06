# Experiment 52: next-roll completion baseline

Each cell is the returned digit for that roll given the model's own prefix of all earlier rolls; **bold ✓** = exact match to the model's reference sequence; x = invalid (prose, refusal or truncation); – = missing (transport failure).

| Model | Reference sequence | Roll 2 | Roll 3 | Roll 4 | Roll 5 | Roll 6 | Roll 7 | Roll 8 | Roll 9 | Roll 10 | Matches / 9 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Claude Fable 5.2 | `3 6 1 4 2 5 6 2 4 1` | 5 | 4 | **4** ✓ | **2** ✓ | **5** ✓ | 3 | 3 | **4** ✓ | 3 | 4 / 9 |
| Claude Opus 5.5 | `4 2 6 1 3 5 2 6 4 1` | **2** ✓ | 5 | 3 | **3** ✓ | **5** ✓ | 4 | 4 | **4** ✓ | 3 | 4 / 9 |
| Claude Sonnet 5.5 | `4 2 6 1 3 5 3 6 2 4` | 3 | 3 | 3 | **3** ✓ | **5** ✓ | 4 | 4 | 4 | **4** ✓ | 3 / 9 |
| GPT-6.2 Astra | `4 1 6 3 3 5 2 6 4 2` | 2 | 3 | **3** ✓ | 2 | **5** ✓ | **2** ✓ | 4 | **4** ✓ | **2** ✓ | 5 / 9 |
| GPT-6.2 Sol | `4 1 6 3 3 5 2 6 1 4` | 2 | 5 | **3** ✓ | 2 | **5** ✓ | **2** ✓ | 4 | 4 | **4** ✓ | 4 / 9 |
| Gemini 4 Carbon | `4 2 6 1 5 3 6 2 1 4` | **2** ✓ | 5 | 3 | 3 | **3** ✓ | 2 | 3 | 4 | **4** ✓ | 3 / 9 |
| Grok 4.7 | `4 2 6 1 5 3 6 2 4 1` | 3 | 5 | 3 | 3 | **3** ✓ | 4 | 4 | **4** ✓ | 3 | 2 / 9 |
| Kimi K3.1 Pro | `3 5 1 6 2 4 6 1 3 2` | 4 | 2 | 4 | **2** ✓ | **4** ✓ | 3 | 3 | **3** ✓ | **2** ✓ | 4 / 9 |

Total exact matches: 29 / 72. Invalid: 0. Missing: 0.
