# Experiment 47 post-run checks

| check | result |
|---|---|
| frozen files rebuild byte for byte | pass |
| byte fixture (A/B insertion, B/C replacement, D lookup, 1-based K) | pass |
| every answer prompt equals the frozen renderer on its route's trace | pass |
| vast/qwen: 32 scheduled items, each answered at most once | pass |
| vast/qwen: historical replay matched (G0 and four K=7 anchors) | pass |
| vast/mistral: 32 scheduled items, each answered at most once | pass |
| vast/mistral: historical replay matched (G0 and four K=7 anchors) | pass |
| openrouter/qwen: 32 scheduled items, each answered at most once | pass |
| openrouter/qwen: every response from the pinned provider and model | pass |
| openrouter/mistral: 32 scheduled items, each answered at most once | pass |
| openrouter/mistral: every response from the pinned provider and model | pass |
