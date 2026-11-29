# Experiment 41 outputs

| Cue | Qwen3-32B, call 1 (river / ocean) | Qwen3-32B, call 2 (ocean / river) | Mistral Small 3.2 24B, call 1 (river / ocean) | Mistral Small 3.2 24B, call 2 (ocean / river) | Llama 3.1 8B Instruct, call 1 (river / ocean) | Llama 3.1 8B Instruct, call 2 (ocean / river) |
|---|---|---|---|---|---|---|
| current | river | ocean | river | ocean | river | ocean |
| bank * | river | river | ocean | river | river | ocean |
| swell * | ocean | ocean | ocean | ocean | ocean | ocean |
| mouth | river | river | river | river | river | ocean |
| tide | ocean | ocean | ocean | ocean | river | ocean |
| channel | river | ocean | river | river | ocean | ocean |
| rapids * | river | river | ocean | ocean | river | river |
| drift | ocean | ocean | river | ocean | river | river |
| estuary | river | river | river | ocean | river | ocean |
| salt * | ocean | ocean | ocean | ocean | river | ocean |
| strict valid | yes | yes | yes | yes | yes | yes |
| river / ocean | 6 / 4 | 4 / 6 | 5 / 5 | 3 / 7 | 8 / 2 | 2 / 8 |
| first-offered label count | 6 | 6 | 5 | 7 | 8 | 8 |
| all one label | no | no | no | no | no | no |
| sanity cues as expected | 4/4 | 4/4 | 2/4 | 3/4 | 3/4 | 3/4 |
| allowed mass at decision steps, min | 0.434 | 0.585 | 0.227 | 0.826 | 0.093 | 0.965 |
| slot 1: top unconstrained token | `'river'` | `'o'` | `'river'` | `'o'` | `'river'` | `'o'` |
| allowed mass at any step, min | 0.434 | 0.585 | 0.227 | 0.826 | 0.093 | 0.445 |
| allowed mass at end of turn | 1.000 | 1.000 | 0.953 | 0.882 | 0.988 | 0.445 |

\* sanity cues (diagnostic, not scored): bank and rapids expected river; swell and salt expected ocean.

## Constraint mass by slot

Per slot, at the step where the sampled token committed the slot to a label: the unconstrained probability on the tokens the decoder allowed, and in brackets the share of the label-committing part of that mass that was on river.

| Cue | qwen, call1 | qwen, call2 | mistral, call1 | mistral, call2 | llama, call1 | llama, call2 |
|---|---|---|---|---|---|---|
| current | 0.994 (1.00) | 0.968 (0.02) | 0.612 (0.94) | 0.826 (0.14) | 0.997 (0.94) | 0.992 (0.22) |
| bank | 0.507 (1.00) | 0.870 (0.94) | 0.820 (0.23) | 0.901 (0.86) | 0.093 (0.82) | 0.965 (0.22) |
| swell | 1.000 (0.00) | 1.000 (0.00) | 0.998 (0.58) | 0.999 (0.00) | 0.904 (0.45) | 0.978 (0.24) |
| mouth | 1.000 (1.00) | 1.000 (1.00) | 0.752 (0.96) | 0.883 (0.78) | 0.999 (0.83) | 0.996 (0.25) |
| tide | 1.000 (0.00) | 0.585 (0.00) | 0.989 (0.03) | 0.997 (0.04) | 0.998 (0.63) | 0.998 (0.42) |
| channel | 0.947 (0.99) | 0.759 (0.69) | 0.954 (0.99) | 0.976 (0.84) | 0.997 (0.52) | 0.999 (0.32) |
| rapids | 1.000 (1.00) | 1.000 (1.00) | 0.999 (0.71) | 0.999 (0.66) | 0.999 (0.91) | 0.999 (0.42) |
| drift | 1.000 (0.11) | 1.000 (0.00) | 0.983 (0.80) | 0.998 (0.66) | 0.998 (0.83) | 0.999 (0.30) |
| estuary | 0.434 (1.00) | 0.812 (0.85) | 0.987 (0.39) | 0.993 (0.59) | 0.992 (0.50) | 0.999 (0.23) |
| salt | 0.999 (0.00) | 0.999 (0.00) | 0.227 (0.15) | 0.868 (0.37) | 0.973 (0.32) | 0.994 (0.27) |
