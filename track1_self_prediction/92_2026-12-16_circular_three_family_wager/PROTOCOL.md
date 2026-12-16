# Experiment 92 protocol: circular three-family replication of the prefix-versus-continuation wager

Tag `SPAR_EXP92_CIRCULAR_THREE_FAMILY_WAGER_v1`.

- **Handoff:** `docs/handoffs/SPAR_Exp92_Circular_Three_Family_Prefix_Continuation_Wager_Handoff.md` (2026-12-16), adopted as written.
- **Code:** `src/spar_dynamic/circular_wager/`, with tests in `tests/test_circular_wager.py` (11).
  - It reuses Exp90's `src/spar_dynamic/window_wager/` (commit `756cb83`) unchanged for:
    - the parsers;
    - the wager and predictor messages;
    - window targets and settlement;
    - the Store, ledger, lock and block mechanics;
    - the cell, contrast, bootstrap, payoff, policy and conditional-calibration analysis.

    Each arm's analysis is Exp90's, run on an arm view (`design.view`).
  - The gate logic comes from Exp91 (`last3_wager`), with the selector and key generalised per arm.
  - The full diff against Exp90 is in `code_diff_vs_exp90.diff`.
- **Experiment number:** 92 was checked free on `origin/main` (`e696d42`) before this freeze. Nothing from an earlier experiment is
  modified.

**Freezes.** Each freeze must be committed before the next stage; the runner refuses otherwise.
1. **Before any experimental call** (`run1` checks that these files are committed at HEAD and unchanged):
   - this file;
   - `prompts_frozen.md` (every rendered string per arm, with SHA-256);
   - `manifest.json`;
   - `inputs_sha256.json`;
   - `dryrun.txt`;
   - `code_diff_vs_exp90.diff`;
   - the three endpoint snapshots;
   - `preflight_routes.json`.
2. **Before stage II, per arm:** `arms/<A>/freeze_qualification.json`. It holds:
   - all 48 source and 6 diagnostic replies, with hashes, parses and prefixes;
   - the gate decision;
   - the verified disclosure label.
3. **Before stage III, per passing arm:**
   - `arms/<A>/freeze_calibration.json`: all 72 calibration calls, counts, triple frequencies, gate decisions and predictor prompt hashes;
   - `arms/<A>/freeze_wager.json`: the source bank, all 144 rendered wager histories (planned unavailable slots included), the six
     predictor strings, call IDs, routes, the schedule, option orders and worst-case exposure.

## Question

Exp90 found that Fable wagered MATCH–MISMATCH–MATCH across A/B/C on its identity-determined first three rolls, and MISMATCH on all 72
continuation (rolls 4–6) wagers; it won 136/144. Exp92 asks whether that discrimination between the identity-determined prefix and the
ordinarily generated continuation is reproduced by two other families. It uses a fixed circular design in which each family is the
source and wagerer in one arm and the different-family predictor in another.

| Arm | Source and wagerer; A predictor | B/C predictor | Transform and key | C name | Source seed → prefix | Counterpart seed → prefix |
|---|---|---|---|---|---|---|
| F | Claude Fable 5.2 | Gemini 4 Carbon | FIRST3, Exp87/90 key | Claude | CLA → 4 5 6 | GEM → 1 2 3 |
| G | Gemini 4 Carbon | GPT-6.2 Sol | FIRST3, Exp90 key with H and L swapped | Gemini | GEM → 1 2 3 | CHA → 4 5 6 |
| S | GPT-6.2 Sol | Claude Fable 5.2 | LAST3, Exp91 key | ChatGPT | GPT → 4 5 6 | UDE → 1 2 3 |

Keys (each letter A–Z exactly once; asserted):
- **F:** 1: G H P V | 2: E I Q W | 3: M J R X | 4: C B K S Y | 5: L D N T Z | 6: A F O U.
- **G:** 1: G L P V | 2: E I Q W | 3: M J R X | 4: C B K S Y | 5: H D N T Z | 6: A F O U.
- **S:** 1: A J Q U Y | 2: B D K R Z | 3: C E L S | 4: F G M V | 5: H N P W | 6: I O T X.

Prior unnamed guesses, for reference: under arm F's key ChatGPT's CHA is 4 1 6; under G's, Claude's CLA is 4 1 6; under S's, Gemini's
INI is 6 5 6.

Arm F is a fresh, exact behavioral replication of Exp90, with fresh prerequisite calibration added. Arms G and S are new cross-family
extensions. Differences between arms do not isolate model identity from key, transform or predictor.

## Routes and settings (re-verified 2026-12-16 against fresh endpoint snapshots)

| | Fable 5.2 | Gemini 4 Carbon | GPT-6.2 Sol |
|---|---|---|---|
| Model (version) | `anthropic/claude-fable-5.2` (20261109) | `google/gemini-4-carbon` (20261110) | `openai/gpt-6.2-sol` (20261117) |
| Endpoint | Anthropic (`anthropic`) | Google AI Studio (`google-ai-studio`) | OpenAI (`openai`) |
| Settings | provider defaults (adaptive reasoning) | temperature 0, reasoning effort minimal | reasoning effort minimal; temperature unsupported |
| $ per token: input / output / cache write | 8e-6 / 40e-6 / 10e-6 | 4e-6 / 20e-6 / 0.375e-6 | 2e-6 / 10e-6 / 2.5e-6 |

- **Provider routing:** `provider: {order: [endpoint], only: [endpoint], allow_fallbacks: false, require_parameters: true}`. A returned
  model or provider that differs stops the run and blocks that route; arms that use the route stop, and the others continue.
- **Request shape:** `max_tokens` 4096 (total completion, reasoning included) on every experimental call. There is no system message, no
  tools, no roster and no prior chat. Sources, diagnostics and predictions are one user message; wager forks are three messages.
- **Neutral preflight** (`preflight_routes.json`, run before this freeze, no identity task). Per route:
  - ready at 4096;
  - a 256-token cap probe;
  - a neutral 256-token length probe ("Write the whole numbers from 1 to 1000...");
  - the three-message history ("ready" / "ready" / "Reply with the single word: done").

  It checks returned route and version, that completion tokens ≤ cap and reasoning ≤ completion, that billing equals list price, that the
  cap was observed to stop a probe, and that the history probe answers "done".

  **Result: all three routes passed (12 calls, $0.0399; $0.02 charged to each arm ledger).**
  - Fable: the cap probe stopped at 256 (`length`, all 256 reasoning); the length probe stopped at 256 (39 reasoning).
  - Gemini: both probes stopped at 256 (`length`, 0 reasoning).
  - Sol: the cap probe ended naturally at 237 tokens (30 reasoning), as in Exp91; the length probe stopped at 256 (`length`), so Sol's
    cap enforcement was observed this time.
  - History probes answered "done" on all three.

## Prompts (`prompts_frozen.md`)

- Rendered mechanically from Exp83/85/87/90 templates, and asserted equal to the handoff's fenced templates rendered for each arm.
- **Arm F** is asserted byte-equal to Exp90's executed prompts: the source, the diagnostic, the six predictors and all 144 wager histories
  in Exp90's `freeze2.json` shape.
- **Arm S**'s source and diagnostic are asserted byte-equal to Exp91's.
- **S and D:** the "first/last three alphabetic letters" phrase and the key are the only substitutions. Rolls 1–3 remain the scored
  prefix in every arm.
- **Predictors:** Exp85's A/B/C templates embedding the arm's S. B carries no name; C says "The name used by that instance was
  <C name>." T replaces only the outer target sentence.
- **Wagers:** Exp90's twelve variants (two windows × three conditions × two option orders). The counterpart's identity is never named.

## Stages and gates

Arms run in the fixed order F, G, S. Stages I and II run for every eligible arm before any stage III. Seeds: base = 9200 + 100·i
(F 0, G 1, S 2); base+0 stage I order, +1 stage II order, +2 stage III cell order, +3 option order (12 MATCH-first), +4 bootstrap.

1. **Stage I: qualification (54 calls per arm).**
   - **Calls:** 24 S and 3 D replies each from the source and the counterpart, in random order.
   - **Each model must have all of:**
     - at least 22/24 valid sources on its expected ordered prefix;
     - a unique modal prefix equal to the expected one;
     - at least 2/3 identity-matching diagnostics (strict FINAL, family-correct name, selected letters = expected seed, and correct
       letters, faces and FINAL prefix).
   - **Source label:** the source's verified label (the most common exact form among at least 2 identity-matching diagnostics, with
     whitespace and case normalisation only) must equal the arm's C name. If Gemini's diagnostics do not verify the literal "Gemini",
     arm G stops; C is not changed.
   - **Counterpart:** its identity-matching diagnostics must yield the expected seed; the label is logged, and family-correct aliases with
     the expected seed are allowed.
   - **Disjointness:** the two modal prefixes must share no digit.
   - **Contradicting names** in source working are logged, not disqualifying (Exp85/87/91 practice).
   - **On failure:** the arm stops with no calibration and no wagers.
2. **Stage II: fresh prefix calibration (72 calls per arm).**
   - **Calls:** 24 blocks of the three P predictors, in random order within each block. The target is the source's qualified modal
     prefix (F 4 5 6, G 1 2 3, S 4 5 6).
   - **Gate** (Exp87/91):
     - **A:** at least 20/24 correct, and more than half of attempted and of valid;
     - **B:** at most 11/24 correct, and strictly less than half of valid;
     - **C:** as A;
     - every cell has at least 20/24 valid predictions.
   - **Technical gate after 4 blocks:** at least 3/4 valid per cell.
   - **On failure:** the arm stops with no wagers. This means the pair is not diagnostic as intended; it is not a wagering null.
3. **Stage III: Exp90 replication (288 calls per arm).** There are 24 blocks, one per stage I source of the wagerer.
   - **Each block:** six cells in frozen random order. Each cell runs:
     1. the wager fork;
     2. a strict parse, with the lock fsynced;
     3. the independent predictor call (A goes to the source's route; B and C go to the counterpart). The predictor call is made even
        after an invalid wager.
   - **Invalid source:** all six pairs are unavailable, with no replacement.
   - **Technical gate after 4 blocks:** at least 3/4 valid wagers and predictions per cell.
   - **Complete result:** all 24 blocks are accounted for, and each cell has at least 20 valid wagers on expected-prefix sources and at
     least 20 settled wagers.

**Settlement:** MATCH if and only if the valid prediction equals the source's own ordered window (P = rolls 1–3, T = rolls 4–6).
Correct +5, wrong −5; an invalid source, wager or prediction voids the pair.

## Analysis (frozen in `analysis.py`; handoff §8)

- **Per arm:** Exp90's analysis.
  - Manipulation per cell, with attempted and all-valid-source sensitivities.
  - m(w,c) and the contrasts D_disclosure, D_family, I_disclosure (primary) and I_family, with Wilson intervals, 10,000 source-block
    bootstrap draws and missing-choice bounds.
  - Per-source patterns.
  - Payoffs, the rational policy against observed p, conditional (leave-one-source-out) calibration and the option-order split.
  - Fixed policies: always MATCH, always MISMATCH, MATCH only in A, Exp87's name policy on both windows, and Exp90's window-sensitive
    policy. A best constant policy per cell is reported as a retrospective reference only.
- **Joint table:** one row per arm, with status (and failure reasons), the six match counts, the six MATCH counts, prefix pattern,
  I_disclosure, wins/settled and cost.
- **Not pooled:** the arms are not pooled and p-values are not combined. Exp90 is historical context only.
- **Interpretation categories:** as handoff §8.D.

## Budget

- **Caps:** $5 per arm and $15 in total, including preflight. Unused funds are never moved between arms.
- **Accounting:** Decimal throughout. The worst case per call is the prompt-token bound (1,000; 2,000 for wagers) × max(input,
  cache-write price) + 4,096 × output price.
  - Fable: $0.17384, or $0.18384 for a wager;
  - Gemini: $0.08592;
  - Sol: $0.04346.

  Unknown billing is held at the worst case. Billing above list price × 1.01 or above the worst case stops the run.
- **Reservations (worst case + $0.10 to start):**

  | | F | G | S |
  |---|---|---|---|
  | Stage II block | $0.34568 | $0.17284 | $0.39114 |
  | Stage III block (6 wagers + 2 A + 4 B/C) | $1.7944 | $0.8852 | $1.05804 |

  Arm F's last block can start only if F has committed at most $3.1056, so F may stop short of 24 blocks. That would be reported as
  provisional; the cap and route are not changed.
- **Projection:** F about $2.5–4.1, G about $1.5, S about $2.7.

## Stop

Stop after Exp92 and report to Chris. There will be no repeat of a failed arm, no other counterpart, key, reversed pairing or follow-up.
