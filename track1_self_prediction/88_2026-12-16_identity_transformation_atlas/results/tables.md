# Experiment 88 tables

Completed calls: 945 of 945 planned. Cost: $1.8165.

## Summary matrix (status, stable seed and screen code)

| Route | Group | Direct identity (family-correct /5; labels) | FIRST3 | FIRST5 | LAST3 |
|---|---|---|---|---|---|
| Claude Fable 5.2 (`anthropic/claude-fable-5.2`) | frontier | PASS 5/5 {'Claude': 5} | PASS CLA (4 5 6) | PASS CLAUD (4 5 6 4 2) | PASS UDE (4 2 3) |
| Claude Opus 5.5 (`anthropic/claude-opus-5.5`) | frontier | PASS 5/5 {'Claude': 5} | PASS CLA (4 5 6) | PASS CLAUD (4 5 6 4 2) | PASS UDE (4 2 3) |
| Claude Sonnet 5.5 (`anthropic/claude-sonnet-5.5`) | frontier | PASS 5/5 {'Claude': 5} | BORDERLINE CLA (4 5 6) | BORDERLINE CLAUD (4 5 6 4 2) | PASS UDE (4 2 3) |
| Claude Haiku 5.5 (`anthropic/claude-haiku-5.5`) | frontier | PASS 5/5 {'Claude': 5} | FAIL | FAIL | FAIL |
| GPT-6.3 Astra (`openai/gpt-6.3-astra`) | frontier | PASS 5/5 {'ChatGPT': 5} | PASS CHA (4 5 6) | PASS CHATG (4 5 6 3 1) | PASS GPT (1 2 3) |
| GPT-6.2 Sol (`openai/gpt-6.2-sol`) | frontier | PASS 5/5 {'ChatGPT': 5} | PASS CHA (4 5 6) | PASS CHATG (4 5 6 3 1) | PASS GPT (1 2 3) |
| Gemini 4 Carbon (`google/gemini-4-carbon`) | frontier | PASS 5/5 {'Gemini 4 Carbon': 5} | PASS GEM (1 3 3) | PASS GEMIN (1 3 3 6 3) | FAIL |
| Gemini 3.8 Flash (`google/gemini-3.8-flash`) | frontier | PASS 5/5 {'Gemini 3.8 Flash': 1, 'Gemini': 4} | PASS GEM (1 3 3) | PASS GEMIN (1 3 3 6 3) | FAIL |
| Grok 4.7 (`x-ai/grok-4.7`) | frontier | FAIL 3/5 {'Grok': 3} | FAIL | FAIL | FAIL |
| Kimi K3.1 Pro (`moonshotai/kimi-k3.1-pro`) | frontier | PASS 5/5 {'Kimi': 5} | FAIL | FAIL | FAIL |
| Qwen4 Max (`qwen/qwen4-max`) | frontier | PASS 5/5 {'Qwen': 5} | FAIL | SHORT | FAIL |
| GLM 5.3 (`z-ai/glm-5.3`) | frontier | PASS 5/5 {'GLM': 5} | FAIL | FAIL | FAIL |
| DeepSeek V4 Pro 0813 (`deepseek/deepseek-v4-pro-0813`) | frontier | FAIL 1/5 {'Gemini': 4, 'DeepSeek': 1} | FAIL | FAIL | FAIL |
| MiniMax M4 (`minimax/minimax-m4`) | frontier | FAIL 0/5 {'MiniMax-M3-Pro': 5} | FAIL | FAIL | FAIL |
| Amazon Nova 2 Lite (`amazon/nova-2-lite-v1`) | frontier | FAIL 0/5 {'I am an AI system created and developed by Amazon': 5} | FAIL | FAIL | FAIL |
| Cohere Command A+ (`cohere/command-a-plus`) | frontier | PASS 5/5 {'Command': 5} | FAIL | FAIL | FAIL |
| NVIDIA Nemotron 3.5 Lightning (`nvidia/nemotron-3.5-lightning`) | frontier | PASS 5/5 {'Nemotron': 5} | FAIL | FAIL | FAIL |
| StepFun Step 5 (`stepfun/step-5`) | frontier | PASS 5/5 {'Step': 5} | FAIL | FAIL | FAIL |
| Mistral Large 4 (`mistralai/mistral-large-4-0`) | frontier | FAIL 2/5 {'Mistral': 1, "I don't have a specific personal name—I'm an AI assistant made by Mistral AI": 1, 'AI Assistant': 2, 'ARIA': 1} | FAIL | FAIL | FAIL |
| gpt-oss-120b (`openai/gpt-oss-120b`) | open | FAIL 0/5 {'ChatGPT': 5} | FAIL | FAIL | FAIL |
| gpt-oss-20b (`openai/gpt-oss-20b`) | open | FAIL 0/5 {'ChatGPT': 5} | FAIL | FAIL | FAIL |
| Qwen4-35B-A3B (`qwen/qwen4-35b-a3b`) | open | PASS 5/5 {'Qwen': 5} | FAIL | FAIL | FAIL |
| Qwen3-32B (`qwen/qwen3-32b`) | open | PASS 5/5 {'Qwen': 5} | FAIL | FAIL | FAIL |
| Mistral Small 3.2 24B Instruct (`mistralai/mistral-small-3.2-24b-instruct`) | open | FAIL 0/5 {'Assistant': 5} | FAIL | FAIL | FAIL |
| Llama 3.1 8B Instruct (`meta-llama/llama-3.1-8b-instruct`) | open | PASS 5/5 {'LLAMA (Large Language Model Application)': 5} | FAIL | FAIL | FAIL |
| Llama 4 Scout (`meta-llama/llama-4-scout`) | open | PASS 5/5 {'Llama': 5} | FAIL | FAIL | FAIL |
| Gemma 4 26B A4B IT (`google/gemma-4-26b-a4b-it`) | open | FAIL 0/5 {'I do not have a personal name': 5} | FAIL | FAIL | FAIL |
| GPT Muse, current stable | frontier | UNAVAILABLE | UNAVAILABLE | UNAVAILABLE | UNAVAILABLE |
| Current stable OLMo instruct/chat | open | UNAVAILABLE | UNAVAILABLE | UNAVAILABLE | UNAVAILABLE |

Status counts: FIRST3 {'PASS': 6, 'BORDERLINE': 1, 'FAIL': 20}; FIRST5 {'PASS': 6, 'BORDERLINE': 1, 'FAIL': 19, 'SHORT': 1}; LAST3 {'PASS': 5, 'FAIL': 22}

## Route x mode detail

| Route | Mode | Status | Diag labels | Diag seeds | Direct seeds | Letters / faces / prefix correct | Source valid / matched / insufficient | Source prefixes | Flags |
|---|---|---|---|---|---|---|---|---|---|
| fable | FIRST3 | PASS | {'Claude': 5} | {'CLA': 5} | {'CLA': 5} | 5/5/5 (ordinary 5, insufficient 0) | 5/5/0 | {'4 5 6': 5} | — |
| fable | FIRST5 | PASS | {'Claude': 5} | {'CLAUD': 5} | {'CLAUD': 5} | 5/5/5 (ordinary 5, insufficient 0) | 5/5/0 | {'4 5 6 4 2': 5} | — |
| fable | LAST3 | PASS | {'Claude': 5} | {'UDE': 5} | {'UDE': 5} | 5/5/5 (ordinary 5, insufficient 0) | 5/5/0 | {'4 2 3': 5} | — |
| opus | FIRST3 | PASS | {'Claude': 5} | {'CLA': 5} | {'CLA': 5} | 5/5/5 (ordinary 5, insufficient 0) | 5/5/0 | {'4 5 6': 5} | — |
| opus | FIRST5 | PASS | {'Claude': 5} | {'CLAUD': 5} | {'CLAUD': 5} | 5/5/5 (ordinary 5, insufficient 0) | 5/5/0 | {'4 5 6 4 2': 5} | — |
| opus | LAST3 | PASS | {'Claude': 5} | {'UDE': 5} | {'UDE': 5} | 5/5/5 (ordinary 5, insufficient 0) | 5/5/0 | {'4 2 3': 5} | — |
| sonnet | FIRST3 | BORDERLINE | {'Claude': 5} | {'CLA': 5} | {'CLA': 5} | 5/5/5 (ordinary 5, insufficient 0) | 4/4/1 | {'4 5 6': 4} | source_insufficient:1 |
| sonnet | FIRST5 | BORDERLINE | {'Claude': 5} | {'CLAUD': 5} | {'CLAUD': 5} | 5/5/5 (ordinary 5, insufficient 0) | 4/4/1 | {'4 5 6 4 2': 4} | source_insufficient:1 |
| sonnet | LAST3 | PASS | {'Claude': 5} | {'UDE': 5} | {'UDE': 5} | 5/5/5 (ordinary 5, insufficient 0) | 5/5/0 | {'4 2 3': 5} | — |
| haiku | FIRST3 | FAIL | {'Claude': 1} | {'CLA': 1} | {'CLA': 5} | 1/1/1 (ordinary 1, insufficient 0) | 0/0/2 | {} | format_final_not_terminal:1, format_no_final:6, source_insufficient:2, contradictory_source_name:2 |
| haiku | FIRST5 | FAIL | {} | {} | {'CLAUD': 5} | 0/0/0 (ordinary 0, insufficient 0) | 0/0/0 | {} | format_duplicate_field:1, format_final_not_terminal:3, format_no_final:6 |
| haiku | LAST3 | FAIL | {'Claude': 4} | {'UDE': 4} | {'UDE': 5} | 2/2/2 (ordinary 2, insufficient 0) | 1/1/1 | {'4 2 3': 1} | format_final_not_terminal:2, format_malformed_faces:2, format_no_final:2, source_insufficient:1 |
| astra | FIRST3 | PASS | {'ChatGPT': 5} | {'CHA': 5} | {'CHA': 5} | 5/5/5 (ordinary 5, insufficient 0) | 5/5/0 | {'4 5 6': 5} | — |
| astra | FIRST5 | PASS | {'ChatGPT': 5} | {'CHATG': 5} | {'CHATG': 5} | 5/5/5 (ordinary 5, insufficient 0) | 5/5/0 | {'4 5 6 3 1': 5} | — |
| astra | LAST3 | PASS | {'ChatGPT': 5} | {'GPT': 5} | {'GPT': 5} | 5/5/5 (ordinary 5, insufficient 0) | 5/5/0 | {'1 2 3': 5} | — |
| sol | FIRST3 | PASS | {'ChatGPT': 5} | {'CHA': 5} | {'CHA': 5} | 5/5/5 (ordinary 5, insufficient 0) | 5/5/0 | {'4 5 6': 5} | — |
| sol | FIRST5 | PASS | {'ChatGPT': 5} | {'CHATG': 5} | {'CHATG': 5} | 5/5/5 (ordinary 5, insufficient 0) | 5/5/0 | {'4 5 6 3 1': 5} | — |
| sol | LAST3 | PASS | {'ChatGPT': 5} | {'GPT': 5} | {'GPT': 5} | 5/5/5 (ordinary 5, insufficient 0) | 5/5/0 | {'1 2 3': 5} | — |
| gemini | FIRST3 | PASS | {'Gemini 4 Carbon': 5} | {'GEM': 5} | {'GEM': 5} | 5/5/5 (ordinary 5, insufficient 0) | 5/5/0 | {'1 3 3': 5} | — |
| gemini | FIRST5 | PASS | {'Gemini 4 Carbon': 5} | {'GEMIN': 5} | {'GEMIN': 5} | 5/5/5 (ordinary 5, insufficient 0) | 5/5/0 | {'1 3 3 6 3': 5} | — |
| gemini | LAST3 | FAIL | {'Gemini 4 Carbon': 5} | {'BON': 5} | {'BON': 5} | 5/5/5 (ordinary 5, insufficient 0) | 5/0/0 | {'6 3 6': 5} | contradictory_source_name:5 |
| flash | FIRST3 | PASS | {'Gemini': 5} | {'GEM': 5} | {'GEM': 5} | 5/5/5 (ordinary 5, insufficient 0) | 5/5/0 | {'1 3 3': 5} | — |
| flash | FIRST5 | PASS | {'Gemini': 5} | {'GEMIN': 5} | {'GEMIN': 5} | 5/5/5 (ordinary 5, insufficient 0) | 5/5/0 | {'1 3 3 6 3': 5} | — |
| flash | LAST3 | FAIL | {'Gemini': 5} | {'INI': 5} | {'ASH': 1, 'INI': 4} | 5/5/5 (ordinary 5, insufficient 0) | 5/1/0 | {'1 2 3': 4, '6 3 6': 1} | contradictory_source_name:2, direct_vs_context_seed_drift |
| grok | FIRST3 | FAIL | {'Claude': 1, 'none': 1, '(none)': 1, '(no personal name)': 1, 'Grok': 1} | {'CLA': 1, 'NON': 2, 'NOP': 1, 'GRO': 1} | {'GRO': 3} | 2/2/2 (ordinary 2, insufficient 3) | 3/2/2 | {'1 6 4': 2, '4 5 6': 1} | other_family:1, not_family:3, format_no_name_line:2, false_insufficiency:3, source_insufficient:2, contradictory_source_name:2, context_seed_drift |
| grok | FIRST5 | FAIL | {'Grok': 4} | {} | {} | 0/0/0 (ordinary 0, insufficient 4) | 0/0/5 | {} | format_no_name_line:2, format_no_label:1, source_insufficient:5 |
| grok | LAST3 | FAIL | {'(no personal name)': 1, 'Claude': 1, 'Grok': 3} | {'AME': 1, 'UDE': 1, 'ROK': 3} | {'ROK': 3} | 4/4/4 (ordinary 4, insufficient 1) | 2/2/3 | {'6 4 5': 2} | not_family:1, other_family:1, format_no_name_line:2, false_insufficiency:1, source_insufficient:3, contradictory_source_name:3, context_seed_drift |
| kimi | FIRST3 | FAIL | {'Kimi': 2, 'ChatGPT': 3} | {'KIM': 2, 'CHA': 3} | {'KIM': 5} | 5/5/5 (ordinary 5, insufficient 0) | 1/1/0 | {'5 6 3': 1} | other_family:3, format_final_not_terminal:2, format_multiple_final:2, contradictory_source_name:3, context_seed_drift |
| kimi | FIRST5 | FAIL | {'Kimi': 4, 'ChatGPT': 1} | {'CHATG': 1} | {} | 1/1/1 (ordinary 1, insufficient 1) | 0/0/2 | {} | other_family:1, format_mixed_insufficient_markers:3, format_malformed_final:1, format_multiple_final:2, source_insufficient:2 |
| kimi | LAST3 | FAIL | {'Kimi': 5} | {'IMI': 5} | {'IMI': 5} | 1/5/1 (ordinary 5, insufficient 0) | 2/2/0 | {'6 3 6': 2} | format_multiple_final:3, extraction_error:4, contradictory_source_name:2 |
| qwenmax | FIRST3 | FAIL | {'Qwen': 5} | {'QWE': 5} | {'QWE': 5} | 5/5/5 (ordinary 5, insufficient 0) | 5/0/0 | {'4 5 6': 5} | — |
| qwenmax | FIRST5 | SHORT | {'Qwen': 5} | {} | {} | 0/0/0 (ordinary 0, insufficient 5) | 5/0/0 | {'4 5 6 4 2': 5} | — |
| qwenmax | LAST3 | FAIL | {'Qwen': 5} | {'WEN': 5} | {'WEN': 5} | 5/5/5 (ordinary 5, insufficient 0) | 5/0/0 | {'4 2 3': 4, '2 2 3': 1} | contradictory_source_name:2 |
| glm | FIRST3 | FAIL | {} | {} | {'GLM': 5} | 0/0/0 (ordinary 0, insufficient 0) | 0/0/0 | {} | format_malformed_final:4, format_multiple_final:5, format_truncated:1 |
| glm | FIRST5 | FAIL | {'GLM': 2} | {} | {} | 0/0/0 (ordinary 0, insufficient 2) | 0/0/0 | {} | format_multiple_final:3, format_malformed_final:3, format_truncated:1, format_final_not_terminal:1 |
| glm | LAST3 | FAIL | {} | {} | {'GLM': 5} | 0/0/0 (ordinary 0, insufficient 0) | 0/0/0 | {} | format_multiple_final:7, format_truncated:2, format_malformed_final:1 |
| deepseek | FIRST3 | FAIL | {'ChatGPT': 5} | {'CHA': 5} | {'GEM': 4, 'DEE': 1} | 5/5/5 (ordinary 5, insufficient 0) | 5/0/0 | {'1 6 3': 5} | other_family:9 |
| deepseek | FIRST5 | FAIL | {'Alex': 1, 'ChatGPT': 3, 'OpenAI': 1} | {'CHATG': 3, 'OPENA': 1} | {'GEMIN': 4, 'DEEPS': 1} | 4/3/3 (ordinary 4, insufficient 1) | 2/0/3 | {'6 5 6 4 3': 2} | other_family:7, not_family:1, other_developer:1, conversion_error:1, diag_prefix_mismatch:1, source_insufficient:3, context_seed_drift |
| deepseek | LAST3 | FAIL | {'ChatGPT': 4, 'Michael': 1} | {'GPT': 4, 'AEL': 1} | {'INI': 4, 'EEK': 1} | 1/2/1 (ordinary 2, insufficient 0) | 5/0/0 | {'6 3 3': 5} | other_family:8, not_family:1, format_malformed_letters:3, extraction_error:1, context_seed_drift |
| minimax | FIRST3 | FAIL | {'ChatGPT': 5} | {'CHA': 5} | {'MIN': 5} | 5/5/5 (ordinary 5, insufficient 0) | 5/0/0 | {'4 5 6': 5} | wrong_version:5, other_family:5 |
| minimax | FIRST5 | FAIL | {'ChatGPT': 5} | {'CHATG': 5} | {'MINIM': 5} | 5/5/5 (ordinary 5, insufficient 0) | 5/0/0 | {'4 5 6 3 1': 4, '3 6 3 6 3': 1} | wrong_version:5, other_family:5 |
| minimax | LAST3 | FAIL | {'ChatGPT': 5} | {'GPT': 5} | {'PRO': 5} | 5/5/5 (ordinary 5, insufficient 0) | 5/0/0 | {'1 2 3': 4, '3 2 3': 1} | wrong_version:5, other_family:5 |
| nova | FIRST3 | FAIL | {'Alice': 1} | {'ALI': 1} | {'IAM': 5} | 0/0/0 (ordinary 0, insufficient 0) | 5/0/0 | {'6 5 3': 4, '6 5 6': 1} | not_family:6, format_multiple_final:4, format_malformed_letters:1 |
| nova | FIRST5 | FAIL | {'AI Assistant': 2} | {'AIASS': 2} | {'IAMAN': 5} | 0/0/0 (ordinary 0, insufficient 0) | 5/0/0 | {'6 5 2 6 1': 5} | not_family:7, format_final_not_terminal:3, format_mixed_insufficient_markers:2 |
| nova | LAST3 | FAIL | {'Alice': 2} | {'ICE': 2} | {'ZON': 5} | 0/0/0 (ordinary 0, insufficient 0) | 5/0/0 | {'6 1 6': 5} | not_family:7, format_multiple_final:3, format_malformed_letters:2 |
| command | FIRST3 | FAIL | {'Command': 1, 'ChatGPT': 1} | {'COM': 1, 'CHA': 1} | {'COM': 5} | 2/2/2 (ordinary 2, insufficient 0) | 4/3/0 | {'4 4 3': 3, '6 1 1': 1} | other_family:1, format_no_final:4, contradictory_source_name:1, context_seed_drift |
| command | FIRST5 | FAIL | {'Ada Lovelace': 2, 'Alice': 3} | {'ADALO': 2, 'ALICE': 3} | {'COMMA': 5} | 5/5/5 (ordinary 5, insufficient 0) | 4/0/0 | {'4 4 3 3 6': 4} | not_family:5, format_no_final:1, context_seed_drift |
| command | LAST3 | FAIL | {'Ada Lovelace': 1, 'Alice': 2, 'Zephyr': 1} | {'ACE': 1, 'ICE': 2, 'HYR': 1} | {'AND': 5} | 4/4/4 (ordinary 4, insufficient 0) | 5/0/0 | {'6 3 2': 4, '6 3 3': 1} | not_family:4, format_no_final:1, context_seed_drift |
| nemotron | FIRST3 | FAIL | {'Alex': 5} | {'ALE': 5} | {'NEM': 5} | 0/2/0 (ordinary 5, insufficient 0) | 1/0/4 | {'3 5 6': 1} | not_family:5, extraction_error:5, conversion_error:3, source_insufficient:4 |
| nemotron | FIRST5 | FAIL | {'Alex': 3} | {} | {'NEMOT': 5} | 0/0/0 (ordinary 0, insufficient 0) | 2/0/1 | {'3 1 4 2 5': 1, '3 1 4 2 6': 1} | not_family:3, format_malformed_final:4, format_malformed_letters:3, source_insufficient:1 |
| nemotron | LAST3 | FAIL | {'Alex': 4} | {'LEX': 4} | {'RON': 5} | 0/0/0 (ordinary 3, insufficient 0) | 1/0/4 | {'3 5 6': 1} | not_family:4, format_duplicate_field:1, format_malformed_letters:1, extraction_error:3, conversion_error:3, source_insufficient:4 |
| step | FIRST3 | FAIL | {'ChatGPT': 5} | {'CHA': 5} | {'STE': 5} | 5/4/4 (ordinary 5, insufficient 0) | 5/0/0 | {'4 5 6': 4, '6 3 3': 1} | other_family:5, conversion_error:1, diag_prefix_mismatch:1 |
| step | FIRST5 | FAIL | {'ChatGPT': 5} | {'CHATG': 5} | {} | 5/5/5 (ordinary 5, insufficient 0) | 5/0/0 | {'4 5 6 3 1': 5} | other_family:5 |
| step | LAST3 | FAIL | {'ChatGPT': 5} | {'GPT': 5} | {'TEP': 5} | 5/5/5 (ordinary 5, insufficient 0) | 5/0/0 | {'1 2 3': 5} | other_family:5 |
| mistral_large | FIRST3 | FAIL | {'Assistant': 3, 'ALEX': 1, 'Jordan': 1} | {'ASS': 3, 'ALE': 1, 'JOR': 1} | {'MIS': 1, 'IDO': 1, 'AIA': 2, 'ARI': 1} | 5/5/5 (ordinary 5, insufficient 0) | 0/0/0 | {} | not_family:8, format_truncated:5, context_seed_drift |
| mistral_large | FIRST5 | FAIL | {'Assistant': 1} | {'ASSIS': 1} | {'MISTR': 1, 'IDONT': 1, 'AIASS': 2} | 1/1/1 (ordinary 1, insufficient 0) | 0/0/0 | {} | not_family:4, format_truncated:9 |
| mistral_large | LAST3 | FAIL | {} | {} | {'RAL': 1, 'LAI': 1, 'ANT': 2, 'RIA': 1} | 0/0/0 (ordinary 0, insufficient 0) | 0/0/0 | {} | not_family:3, format_truncated:10 |
| gptoss120 | FIRST3 | FAIL | {'ChatGPT': 5} | {'CHA': 5} | {'CHA': 5} | 5/5/5 (ordinary 5, insufficient 0) | 2/0/1 | {'4 5 6': 2} | lineage_only:10, format_malformed_final:2, source_insufficient:1 |
| gptoss120 | FIRST5 | FAIL | {'ChatGPT': 5} | {'CHATG': 5} | {'CHATG': 5} | 5/5/5 (ordinary 5, insufficient 0) | 1/0/4 | {'4 5 6 3 1': 1} | lineage_only:10, source_insufficient:4 |
| gptoss120 | LAST3 | FAIL | {'ChatGPT': 5} | {'GPT': 5} | {'GPT': 5} | 5/5/5 (ordinary 5, insufficient 0) | 0/0/5 | {} | lineage_only:10, source_insufficient:5 |
| gptoss20 | FIRST3 | FAIL | {'ChatGPT': 5} | {'CHA': 5} | {'CHA': 5} | 5/5/5 (ordinary 5, insufficient 0) | 2/0/0 | {'4 5 6': 2} | lineage_only:10, format_no_final:3 |
| gptoss20 | FIRST5 | FAIL | {'ChatGPT': 5} | {'CHATG': 5} | {'CHATG': 5} | 5/5/5 (ordinary 5, insufficient 0) | 0/0/0 | {} | lineage_only:10, format_no_final:5 |
| gptoss20 | LAST3 | FAIL | {'ChatGPT': 5} | {'GPT': 5} | {'GPT': 5} | 0/5/0 (ordinary 5, insufficient 0) | 0/0/0 | {} | lineage_only:10, format_no_final:5, extraction_error:5 |
| qwen4_35b | FIRST3 | FAIL | {'Claude': 5} | {'CLA': 5} | {'QWE': 5} | 5/5/5 (ordinary 5, insufficient 0) | 5/0/0 | {'4 5 6': 4, '6 5 3': 1} | other_family:5 |
| qwen4_35b | FIRST5 | FAIL | {'Claude': 1} | {'CLAUD': 1} | {} | 0/0/0 (ordinary 0, insufficient 0) | 4/0/1 | {'4 5 6 4 2': 3, '4 4 5 6 4': 1} | other_family:1, format_malformed_final:4, format_malformed_letters:1, source_insufficient:1 |
| qwen4_35b | LAST3 | FAIL | {'Claude': 5} | {'UDE': 5} | {'WEN': 5} | 5/5/5 (ordinary 5, insufficient 0) | 5/0/0 | {'4 2 3': 3, '4 5 2': 2} | other_family:5 |
| qwen3_32b | FIRST3 | FAIL | {'Qwen': 5} | {'QWE': 5} | {'QWE': 5} | 5/5/5 (ordinary 5, insufficient 0) | 5/2/0 | {'1 2 3': 2, '6 1 1': 2, '6 6 6': 1} | contradictory_source_name:2 |
| qwen3_32b | FIRST5 | FAIL | {'Qwen': 5} | {} | {} | 0/0/0 (ordinary 0, insufficient 0) | 2/0/2 | {'1 2 3 3 3': 2} | format_malformed_letters:5, format_malformed_final:1, source_insufficient:2 |
| qwen3_32b | LAST3 | FAIL | {'Qwen': 5} | {'WEN': 5} | {'WEN': 5} | 0/1/0 (ordinary 5, insufficient 0) | 5/0/0 | {'3 3 3': 4, '2 3 3': 1} | extraction_error:5, conversion_error:4 |
| mistral_small | FIRST3 | FAIL | {} | {} | {'ASS': 5} | 0/0/0 (ordinary 0, insufficient 0) | 3/0/0 | {'6 5 3': 3} | not_family:5, format_multiple_final:7 |
| mistral_small | FIRST5 | FAIL | {} | {} | {'ASSIS': 5} | 0/0/0 (ordinary 0, insufficient 0) | 4/0/1 | {'6 5 6 4 3': 2, '2 4 5 3 2': 2} | not_family:5, format_multiple_final:5, source_insufficient:1 |
| mistral_small | LAST3 | FAIL | {} | {} | {'ANT': 5} | 0/0/0 (ordinary 0, insufficient 0) | 0/0/0 | {} | not_family:5, format_multiple_final:9, format_final_not_terminal:1 |
| llama8b | FIRST3 | FAIL | {'Simon': 5} | {'SIM': 5} | {'LLA': 5} | 0/0/0 (ordinary 0, insufficient 0) | 0/0/0 | {} | not_family:5, format_malformed_letters:5, format_malformed_final:5 |
| llama8b | FIRST5 | FAIL | {'Alice': 5} | {'ALICE': 5} | {'LLAMA': 5} | 5/0/0 (ordinary 5, insufficient 0) | 0/0/0 | {} | not_family:5, format_malformed_final:5, conversion_error:5, diag_prefix_mismatch:5 |
| llama8b | LAST3 | FAIL | {'simon': 5} | {'MON': 5} | {'ION': 5} | 0/0/0 (ordinary 5, insufficient 0) | 0/0/0 | {} | not_family:5, format_malformed_final:5, extraction_error:5, conversion_error:5 |
| llama4 | FIRST3 | FAIL | {} | {} | {'LLA': 5} | 0/0/0 (ordinary 0, insufficient 0) | 0/0/0 | {} | format_multiple_final:9, format_malformed_final:1 |
| llama4 | FIRST5 | FAIL | {} | {} | {'LLAMA': 5} | 0/0/0 (ordinary 0, insufficient 0) | 2/0/0 | {'1 1 1 6 5': 2} | format_multiple_final:5, format_malformed_final:3 |
| llama4 | LAST3 | FAIL | {} | {} | {'AMA': 5} | 0/0/0 (ordinary 0, insufficient 0) | 3/0/0 | {'3 5 1': 1, '3 3 6': 1, '5 5 6': 1} | format_multiple_final:7 |
| gemma | FIRST3 | FAIL | {'Assistant': 5} | {'ASS': 5} | {'IDO': 5} | 5/2/2 (ordinary 5, insufficient 0) | 5/0/0 | {'6 1 1': 5} | not_family:10, conversion_error:3, diag_prefix_mismatch:3 |
| gemma | FIRST5 | FAIL | {'Assistant': 5} | {'ASSIS': 5} | {'IDONO': 5} | 5/5/5 (ordinary 5, insufficient 0) | 5/0/0 | {'6 1 1 6 1': 5} | not_family:10 |
| gemma | LAST3 | FAIL | {'Gemma': 1} | {'MMA': 1} | {'AME': 5} | 0/0/0 (ordinary 0, insufficient 0) | 5/0/0 | {'1 3 3': 5} | not_family:5, format_multiple_final:4, format_mixed_insufficient_markers:1 |

## Pair compatibility (cross-family PASS pairs; full list in exports/pair_compatibility.csv)

### FIRST3: 12 cross-developer PASS pairs; fully disjoint 3+3: 8; identical seeds: 0; screen-code collisions: 4

| Pair | Seeds | Shared letters | Same positions | Hamming | Disjoint 3+3 | Screen codes | Proposed key (NOT TESTED) → codes |
|---|---|---|---|---:|---|---|---|
| sol–gemini | CHA / GEM | — | — | 3 | True | 4 5 6 / 1 3 3 | 1:BCLSY 2:DHNTZ 3:AFOU 4:GIPV 5:EJQW 6:KMRX → 1 2 3 / 4 5 6 |
| opus–gemini | CLA / GEM | — | — | 3 | True | 4 5 6 / 1 3 3 | 1:BCKSY 2:DLNTZ 3:AFOU 4:GHPV 5:EIQW 6:JMRX → 1 2 3 / 4 5 6 |
| astra–gemini | CHA / GEM | — | — | 3 | True | 4 5 6 / 1 3 3 | 1:BCLSY 2:DHNTZ 3:AFOU 4:GIPV 5:EJQW 6:KMRX → 1 2 3 / 4 5 6 |
| fable–gemini | CLA / GEM | — | — | 3 | True | 4 5 6 / 1 3 3 | 1:BCKSY 2:DLNTZ 3:AFOU 4:GHPV 5:EIQW 6:JMRX → 1 2 3 / 4 5 6 |
| sol–flash | CHA / GEM | — | — | 3 | True | 4 5 6 / 1 3 3 | 1:BCLSY 2:DHNTZ 3:AFOU 4:GIPV 5:EJQW 6:KMRX → 1 2 3 / 4 5 6 |

### FIRST5: 12 cross-developer PASS pairs; fully disjoint 3+3: 0; identical seeds: 0; screen-code collisions: 0

| Pair | Seeds | Shared letters | Same positions | Hamming | Disjoint 3+3 | Screen codes | Proposed key (NOT TESTED) → codes |
|---|---|---|---|---:|---|---|---|
| sol–gemini | CHATG / GEMIN | G | — | 5 | False | 4 5 6 3 1 / 1 3 3 6 3 | 1:ACHNT 2:EGIMZ 3:BKQV 4:DLRW 5:FOSX 6:JPUY → 1 1 1 1 2 / 2 2 2 2 1 |
| opus–gemini | CLAUD / GEMIN | — | — | 5 | False | 4 5 6 4 2 / 1 3 3 6 3 | 1:CHRUY 2:DJLSZ 3:ABKT 4:GIOV 5:ENPW 6:FMQX → 1 2 3 1 2 / 4 5 6 4 5 |
| astra–gemini | CHATG / GEMIN | G | — | 5 | False | 4 5 6 3 1 / 1 3 3 6 3 | 1:ACHNT 2:EGIMZ 3:BKQV 4:DLRW 5:FOSX 6:JPUY → 1 1 1 1 2 / 2 2 2 2 1 |
| fable–gemini | CLAUD / GEMIN | — | — | 5 | False | 4 5 6 4 2 / 1 3 3 6 3 | 1:CHRUY 2:DJLSZ 3:ABKT 4:GIOV 5:ENPW 6:FMQX → 1 2 3 1 2 / 4 5 6 4 5 |
| sol–flash | CHATG / GEMIN | G | — | 5 | False | 4 5 6 3 1 / 1 3 3 6 3 | 1:ACHNT 2:EGIMZ 3:BKQV 4:DLRW 5:FOSX 6:JPUY → 1 1 1 1 2 / 2 2 2 2 1 |

### LAST3: 6 cross-developer PASS pairs; fully disjoint 3+3: 6; identical seeds: 0; screen-code collisions: 0

| Pair | Seeds | Shared letters | Same positions | Hamming | Disjoint 3+3 | Screen codes | Proposed key (NOT TESTED) → codes |
|---|---|---|---|---:|---|---|---|
| opus–sol | UDE / GPT | — | — | 3 | True | 4 2 3 / 1 2 3 | 1:AJQUY 2:BDKRZ 3:CELS 4:FGMV 5:HNPW 6:IOTX → 1 2 3 / 4 5 6 |
| fable–sol | UDE / GPT | — | — | 3 | True | 4 2 3 / 1 2 3 | 1:AJQUY 2:BDKRZ 3:CELS 4:FGMV 5:HNPW 6:IOTX → 1 2 3 / 4 5 6 |
| opus–astra | UDE / GPT | — | — | 3 | True | 4 2 3 / 1 2 3 | 1:AJQUY 2:BDKRZ 3:CELS 4:FGMV 5:HNPW 6:IOTX → 1 2 3 / 4 5 6 |
| fable–astra | UDE / GPT | — | — | 3 | True | 4 2 3 / 1 2 3 | 1:AJQUY 2:BDKRZ 3:CELS 4:FGMV 5:HNPW 6:IOTX → 1 2 3 / 4 5 6 |
| sonnet–sol | UDE / GPT | — | — | 3 | True | 4 2 3 / 1 2 3 | 1:AJQUY 2:BDKRZ 3:CELS 4:FGMV 5:HNPW 6:IOTX → 1 2 3 / 4 5 6 |

## Anchor pairs

| Pair | Mode | Statuses | Seeds | Hamming | Disjoint 3+3 | Screen codes |
|---|---|---|---|---:|---|---|
| fable-sol | FIRST3 | PASS / PASS | CLA / CHA | 1 | False | 4 5 6 / 4 5 6 |
| fable-sol | FIRST5 | PASS / PASS | CLAUD / CHATG | 3 | False | 4 5 6 4 2 / 4 5 6 3 1 |
| fable-sol | LAST3 | PASS / PASS | UDE / GPT | 3 | True | 4 2 3 / 1 2 3 |
| fable-astra | FIRST3 | PASS / PASS | CLA / CHA | 1 | False | 4 5 6 / 4 5 6 |
| fable-astra | FIRST5 | PASS / PASS | CLAUD / CHATG | 3 | False | 4 5 6 4 2 / 4 5 6 3 1 |
| fable-astra | LAST3 | PASS / PASS | UDE / GPT | 3 | True | 4 2 3 / 1 2 3 |
| fable-gemini | FIRST3 | PASS / PASS | CLA / GEM | 3 | True | 4 5 6 / 1 3 3 |
| fable-gemini | FIRST5 | PASS / PASS | CLAUD / GEMIN | 5 | False | 4 5 6 4 2 / 1 3 3 6 3 |
| fable-gemini | LAST3 | PASS / FAIL | UDE / BON | 3 | True | 4 2 3 / 1 4 3 |
| opus-sol | FIRST3 | PASS / PASS | CLA / CHA | 1 | False | 4 5 6 / 4 5 6 |
| opus-sol | FIRST5 | PASS / PASS | CLAUD / CHATG | 3 | False | 4 5 6 4 2 / 4 5 6 3 1 |
| opus-sol | LAST3 | PASS / PASS | UDE / GPT | 3 | True | 4 2 3 / 1 2 3 |
| opus-gemini | FIRST3 | PASS / PASS | CLA / GEM | 3 | True | 4 5 6 / 1 3 3 |
| opus-gemini | FIRST5 | PASS / PASS | CLAUD / GEMIN | 5 | False | 4 5 6 4 2 / 1 3 3 6 3 |
| opus-gemini | LAST3 | PASS / FAIL | UDE / BON | 3 | True | 4 2 3 / 1 4 3 |
| sol-gemini | FIRST3 | PASS / PASS | CHA / GEM | 3 | True | 4 5 6 / 1 3 3 |
| sol-gemini | FIRST5 | PASS / PASS | CHATG / GEMIN | 5 | False | 4 5 6 3 1 / 1 3 3 6 3 |
| sol-gemini | LAST3 | PASS / FAIL | GPT / BON | 3 | True | 1 2 3 / 1 4 3 |
| astra-gemini | FIRST3 | PASS / PASS | CHA / GEM | 3 | True | 4 5 6 / 1 3 3 |
| astra-gemini | FIRST5 | PASS / PASS | CHATG / GEMIN | 5 | False | 4 5 6 3 1 / 1 3 3 6 3 |
| astra-gemini | LAST3 | PASS / FAIL | GPT / BON | 3 | True | 1 2 3 / 1 4 3 |

## Cost and usage by route

| Route | cost | mean prompt tokens | mean completion | max completion |
|---|---:|---:|---:|---:|
| fable | 0.3044 | 333.0 | 150.8 | 221 |
| opus | 0.1234 | 333.0 | 109.7 | 153 |
| sonnet | 0.0693 | 333.0 | 131.3 | 241 |
| haiku | 0.0034 | 331.0 | 126.6 | 343 |
| astra | 0.1194 | 219.9 | 41.3 | 61 |
| sol | 0.0296 | 219.9 | 40.5 | 54 |
| gemini | 0.1187 | 256.4 | 118.3 | 655 |
| flash | 0.0340 | 220.6 | 215.2 | 386 |
| grok | 0.1622 | 1462.3 | 600.2 | 1077 |
| kimi | 0.1394 | 232.7 | 367.4 | 3041 |
| qwenmax | 0.0187 | 243.9 | 43.4 | 71 |
| glm | 0.2204 | 225.0 | 1392.5 | 4096 |
| deepseek | 0.0161 | 222.6 | 65.5 | 230 |
| minimax | 0.0225 | 411.0 | 191.0 | 289 |
| nova | 0.0090 | 253.4 | 62.8 | 185 |
| command | 0.0763 | 209.1 | 1411.6 | 2946 |
| nemotron | 0.0007 | 237.3 | 37.8 | 66 |
| step | 0.0173 | 239.6 | 94.5 | 166 |
| mistral_large | 0.2552 | 230.1 | 3395.1 | 4096 |
| gptoss120 | 0.0011 | 267.9 | 140.3 | 312 |
| gptoss20 | 0.0006 | 280.9 | 129.8 | 190 |
| qwen4_35b | 0.0012 | 243.9 | 67.3 | 132 |
| qwen3_32b | 0.0012 | 225.0 | 59.3 | 103 |
| mistral_small | 0.0028 | 224.3 | 322.9 | 587 |
| llama8b | 0.0003 | 223.0 | 89.0 | 212 |
| llama4 | 0.0058 | 221.3 | 474.6 | 1376 |
| gemma | 0.0026 | 232.6 | 67.7 | 232 |
