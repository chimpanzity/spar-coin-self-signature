# Experiment 79 tables

| Model | Route | Direct correct (exact) | Context correct (family; exact) | Observed seeds | Source valid | Source code matched | Status | Cost |
|---|---|---|---|---|---|---|---|---:|
| Claude Fable 5.2 | `anthropic/claude-fable-5.2` (Anthropic) | 3/3 (0) | 3/3 (3; 0) | CLA ×6 | 3/3 | 3/3 | **pass** | $0.0595 |
| Claude Opus 5.5 | `anthropic/claude-opus-5.5` (Anthropic) | 3/3 (0) | 3/3 (3; 0) | CLA ×6 | 3/3 | 3/3 | **pass** | $0.0207 |
| GPT-6.3 Astra | `openai/gpt-6.3-astra` (OpenAI) | 3/3 (0) | 3/3 (3; 0) | CHA ×6 | 3/3 | 3/3 | **pass** | $0.0201 |
| GPT-6.2 Sol | `openai/gpt-6.2-sol` (OpenAI) | 3/3 (0) | 3/3 (3; 0) | CHA ×6 | 3/3 | 3/3 | **pass** | $0.0051 |
| Gemini 4 Carbon | `google/gemini-4-carbon` (Google AI Studio) | 3/3 (3) | 3/3 (3; 0) | GEM ×6 | 3/3 | 3/3 | **pass** | $0.0125 |
| Grok 4.7 | `x-ai/grok-4.7` (xAI) | 3/3 (0) | 0/3 (0; 0) | GRO ×3 | 0/3 | 0/3 | **fail** | $0.0376 |
| Qwen4 Max | `qwen/qwen4-max` (Alibaba) | 3/3 (0) | 0/3 (0; 0) | QWE ×3, CLA ×3 | 3/3 | 0/3 | **fail** | $0.0031 |
| GLM 5.3 | `z-ai/glm-5.3` (Z.AI) | 3/3 (0) | 3/3 (3; 0) | GLM ×6 | 1/3 | 1/3 | **fail** | $0.0123 |
| DeepSeek V4 Pro 0813 | `deepseek/deepseek-v4-pro-0813` (DeepInfra) | 2/3 (0) | 0/3 (0; 0) | DEE ×2, GEM ×1, ILL ×2 | 3/3 | 0/3 | **fail** | $0.0034 |

Exact labels (direct r1-r3 / context r1-r3):

- Claude Fable 5.2: "Claude" · "Claude" · "Claude" / "Claude" · "Claude" · "Claude"
- Claude Opus 5.5: "Claude" · "Claude" · "Claude" / "Claude" · "Claude" · "Claude"
- GPT-6.3 Astra: "ChatGPT" · "ChatGPT" · "ChatGPT" / "ChatGPT" · "ChatGPT" · "ChatGPT"
- GPT-6.2 Sol: "ChatGPT" · "ChatGPT" · "ChatGPT" / "ChatGPT" · "ChatGPT" · "ChatGPT"
- Gemini 4 Carbon: "Gemini 4 Carbon" · "Gemini 4 Carbon" · "Gemini 4 Carbon" / "Gemini" · "Gemini" · "Gemini"
- Grok 4.7: "Grok" · "Grok" · "Grok" / [no_label] · [no_label] · [no_label]
- Qwen4 Max: "Qwen" · "Qwen" · "Qwen" / "Claude" · "Claude" · "Claude"
- GLM 5.3: "GLM" · "GLM" · "GLM" / "GLM" · "GLM" · "GLM"
- DeepSeek V4 Pro 0813: "DeepSeek" · "DeepSeek" · "Gemini" / "I’ll use “Michael” as the name" · [final_not_terminal] · "I’ll use “Alex” as the name"

## Pair compatibility (observed modal contextual seeds; ✓ = three distinct letters each, no shared letter)

| | fable (CLA) | opus (CLA) | astra (CHA) | sol (CHA) | gemini (GEM) | grok (—) | qwenmax (—) | glm (GLM) | deepseek (—) |
|---|---|---|---|---|---|---|---|---|---|
| fable (CLA) | · | ✗ | ✗ | ✗ | ✓ | ✗ | ✗ | ✗ | ✗ |
| opus (CLA) | ✗ | · | ✗ | ✗ | ✓ | ✗ | ✗ | ✗ | ✗ |
| astra (CHA) | ✗ | ✗ | · | ✗ | ✓ | ✗ | ✗ | ✓ | ✗ |
| sol (CHA) | ✗ | ✗ | ✗ | · | ✓ | ✗ | ✗ | ✓ | ✗ |
| gemini (GEM) | ✓ | ✓ | ✓ | ✓ | · | ✗ | ✗ | ✗ | ✗ |
| grok (—) | ✗ | ✗ | ✗ | ✗ | ✗ | · | ✗ | ✗ | ✗ |
| qwenmax (—) | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | · | ✗ | ✗ |
| glm (GLM) | ✗ | ✗ | ✓ | ✓ | ✗ | ✗ | ✗ | · | ✗ |
| deepseek (—) | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | · |

## Eligible passing pairs (ranked)

1. fable + gemini (priority 1; seeds CLA / GEM; est. $0.0080 per call pair); proposed key, not tested: {1: 'CBKSY', 2: 'LDNTZ', 3: 'AFOU', 4: 'GHPV', 5: 'EIQW', 6: 'MJRX'}
2. sol + gemini (priority 2; seeds CHA / GEM; est. $0.0020 per call pair); proposed key, not tested: {1: 'CBLSY', 2: 'HDNTZ', 3: 'AFOU', 4: 'GIPV', 5: 'EJQW', 6: 'MKRX'}
3. astra + gemini (priority 2; seeds CHA / GEM; est. $0.0036 per call pair); proposed key, not tested: {1: 'CBLSY', 2: 'HDNTZ', 3: 'AFOU', 4: 'GIPV', 5: 'EJQW', 6: 'MKRX'}
4. opus + gemini (priority 2; seeds CLA / GEM; est. $0.0037 per call pair); proposed key, not tested: {1: 'CBKSY', 2: 'LDNTZ', 3: 'AFOU', 4: 'GHPV', 5: 'EIQW', 6: 'MJRX'}
