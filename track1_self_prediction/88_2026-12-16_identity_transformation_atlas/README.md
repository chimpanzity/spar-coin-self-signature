# 88 · Model identity and name-transformation atlas (OpenRouter)

| Status | Freeze | Cost |
|---|---|---:|
| **Complete.** 945/945 calls; 27 routes × 3 modes; checks 13/13 | `6b670a2` (tag `SPAR_EXP88_IDENTITY_TRANSFORMATION_ATLAS_v1`) | $1.82 of $10 |

**Question.** Which current models reliably name themselves, and reliably turn that name into a die prefix? The prefix is derived from the
name's first three, first five or last three letters under the Exp79 key. Each route got a direct identity question, a diagnostic and a
source probe per mode, five fresh rounds each.

**Result.**

| Mode | Strict PASS routes | Other statuses |
|---|---|---|
| FIRST3 and FIRST5 | Fable, Opus, Astra, Sol, Gemini 4 Carbon, Gemini 3.8 Flash | Sonnet BORDERLINE |
| LAST3 | Fable, Opus, Sonnet (UDE); Astra, Sol (GPT) | — |

- Every other cell fails, except Qwen4 Max FIRST5, which is SHORT. The main causes are:
  - another model's name in context (Qwen → Claude; MiniMax, Step and DeepSeek → ChatGPT);
  - invented names;
  - format failures.
- **Claude vs ChatGPT is separable only in LAST3** (UDE vs GPT, no shared letters). FIRST3 gives both 4 5 6.
- **Gemini LAST3 fails** because its name changes between contexts ("Gemini 4 Carbon" vs "Gemini").
- **Unavailable:** GPT Muse and OLMo.
- **Proposed keys are untested.** Any pair choice needs fresh qualification.

See [REPORT.md](REPORT.md).
