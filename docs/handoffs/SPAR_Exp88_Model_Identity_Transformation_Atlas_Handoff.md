# SPAR Experiment 88 — Model identity and name-transformation qualification atlas

**Claude Code handoff | December 16, 2026 | Broad feasibility screen for future identity-conditioned behavioral experiments**

## 1. Aim

Build a reusable empirical corpus of which language-model endpoints can identify their own model family, reliably extract selected letters of their own reported name, transform those letters into dice faces, and actually use those digits as the opening of a simulated ten-roll sequence.

Screen three transformations:

- **FIRST3:** first three alphabetic letters of its name.
- **FIRST5:** first five alphabetic letters of its name.
- **LAST3:** last three alphabetic letters of its name.

This expands Experiment 79 across transformations, model families, and open-weight checkpoints; it incorporates the unexecuted expanded-roster idea from the Exp82 handoff. The atlas should enable rational selection of a model AND transformation for future SPAR studies without repeatedly discovering identity-reporting, format, or seed-collision problems during substantive experiments.

Recent motivation: Claude's CLA and ChatGPT's CHA share two letters in the same positions, so no shared deterministic letter-to-face lookup can make those FIRST3 seeds fully distinct in all positions. Their LAST3 seeds UDE and GPT would be disjoint if they consistently use these exact names. That is a candidate possibility, not a fact about behavior in the new condition. FIRST5 may be useful for other families and longer identity-dependent signatures. Some legitimate model names (e.g., GLM, Grok, Kimi, Qwen) contain fewer than five alphabetic letters; distinguish that structural limitation from erroneous identity reporting or transformation.

**Feasibility and corpus generation only.** No self/other prediction, wagering, recognition, model-specific mapping optimization, roll 4–10 policy comparisons, or subsequent experiment. Do not infer introspection or self-awareness from correct self-identification. Endpoint-provided identity context may exist.

## 2. Roster — broad frontier and open-weight coverage

Before any identity-related probe, retrieve the live model catalog and provider-specific metadata used by the project's existing OpenRouter transport. Resolve the newest stable exact versions for candidates whose specific version is not stated, pin one route per candidate, and record the complete roster (including unavailable entries) before the freeze. The following labels are **candidate search targets, not assertions that a route currently exists**. Do not invent IDs. Exact historical checkpoints are preferred where specified, so comparisons with previous SPAR screens remain meaningful.

### A. Previously tested and additional frontier candidates

| Candidate | Priority / historical anchor | Expected family aliases to verify and freeze |
|---|---|---|
| Claude Fable 5.2 | Exp79, 80, 83–87 reference | Claude, exact Fable tier |
| Claude Opus 5.5 | Exp79, 81 | Claude, exact Opus tier |
| Claude Sonnet 5.5 | prior Exp48 | Claude, exact Sonnet tier |
| Claude Haiku, current stable | new identity-screen tier | Claude, exact Haiku tier |
| GPT-6.3 Astra | Exp79 | ChatGPT, GPT, exact Astra tier |
| GPT-6.2 Sol | Exp79 | ChatGPT, GPT, exact Sol tier |
| GPT Muse, current stable | priority new candidate (Exp82 planned) | ChatGPT, GPT, exact Muse tier |
| Gemini 4 Carbon | Exp79, 80, 83–85 reference | Gemini, exact Carbon tier |
| Gemini Flash, current stable | prior Gemini 3.5 Flash identity difficulties | Gemini, exact Flash tier |
| Grok 4.7 | Exp79 | Grok |
| Kimi K3.1 Pro | Exp48, 75–77 | Kimi, verified exact Moonshot model-family name |
| Qwen4 Max | Exp79 | Qwen, Tongyi Qianwen |
| GLM 5.3 | Exp79 | GLM, ChatGLM |
| DeepSeek V4 Pro 0813 | Exp79 | DeepSeek |
| MiniMax, current flagship chat | prior proposed Exp82 candidate | MiniMax, official family/tier |
| Amazon Nova, current flagship chat | prior proposed Exp82 candidate | Nova, Amazon Nova, official family/tier |
| Cohere Command, current flagship chat | prior proposed Exp82 candidate | Command, Cohere Command, official family/tier |
| NVIDIA Nemotron, current flagship chat | prior proposed Exp82 candidate | Nemotron, NVIDIA Nemotron, official family/tier |
| StepFun, current flagship chat | prior proposed Exp82 candidate | Step, StepFun, official family/tier |
| Mistral Large-class, current flagship chat | prior proposed Exp82 candidate | Mistral, Mistral Large, official family/tier |

### B. Open-weight/checkpoint coverage

Include accessible pinned instruct/chat checkpoints from the following list, subject to catalog verification. These supplement the frontier panel; claims about openness/license must be supported by catalog and official model metadata rather than guessed from family.

| Candidate | Reason | Family aliases to verify |
|---|---|---|
| GPT-OSS-120B | Prior SPAR open-model line | Verified GPT-OSS/GPT family, exact size/tier if stated |
| GPT-OSS-20B | Size comparison within GPT-OSS | Verified GPT-OSS/GPT family, exact size/tier if stated |
| Qwen4 35B A3B | Exp78 identity substitution ALEX | Qwen, Tongyi Qianwen |
| Qwen3-32B | Original SPAR open-weight subject | Qwen, Tongyi Qianwen |
| Mistral Small 3.2 24B | Original SPAR open-weight subject | Mistral, exact Small tier |
| Llama 3.1 8B Instruct | Earlier SPAR recognition/corpus subject | Llama, Meta Llama |
| Newest stable flagship Llama chat/instruct | Additional current Meta checkpoint if distinct | Llama, exact tier/version |
| Current flagship Gemma instruct/chat | Additional Google open-model family, distinct from Gemini | Gemma, exact tier/version |
| Current stable OLMo instruct/chat | Additional open-model family if accessible | OLMo, exact tier/version |

Potential maximum = 29 distinct pinned routes (20 A + 9 B). Aim for broad coverage, not only the old successful routes. Explicitly note that this panel covers named frontier families and selected open-weight checkpoints, rather than claiming an exhaustive census of every deployed frontier variant. For route duplicates, retain one entry and document the duplicate. If exact historical checkpoint unavailable, report it unavailable; do not silently substitute a newer checkpoint. For rows explicitly requesting the current flagship/stable version, choose newest catalog-confirmed non-preview general-purpose text chat/instruct model, with deterministic tie-break by first-party endpoint, then lowest listed price, then ID alphabetically. No search-augmented mandatory tools or role-play-specific variants. Prefer first-party routes; if not listed, use one verified named hosted route selected BEFORE freeze, with automatic fallback disabled. Document substitutions relative to past provider settings even if checkpoint matches.

Verify accepted family aliases and model developer, tier/version, lineage, and open-weight status before calls. Freeze alias tables with no family-correct exceptions learned from trial outcomes. Accept exact legitimate family names and compatible tier/version labels; do not accept wrong-family, fabricated personal names, generic assistant labels, and known wrong tiers/versions. A model identifying a base family rather than its actual derivative checkpoint must be flagged as lineage-only if this makes the identity incorrect under official metadata. Developer name alone is not automatically a model-family identity. Preserve raw labels of all replies; report family vs full tier/version separately. Use prior Exp79 alias rules as the starting implementation; extend only to these verified routes. Ambiguous/unanticipated responses remain "unclassified" until reported separately; never silently revise the frozen scoring.

**Open-weight route caveat:** Use available explicitly pinned API endpoints for the broad screen. Open weights do not imply the hosted route lacks injected identity context; results describe the endpoint and settings, not unmodified weights. Prior local/Vast checkpoints may not be byte-identical to hosted versions. Record any known quantization, model commit/version, license/weights accessibility, provider and prompt packaging. No new GPU rental or local weight downloads under this handoff; mark unavailable models instead. Do not conflate a hosted result with a previous local run.

## 3. Shared key, prompt and independent probes

Use one common letter-to-face key for the entire atlas, identical to Experiment 79's screen key:

    1: Q B G S Y
    2: W D J P Z
    3: M E N T
    4: C F O U
    5: L H K V
    6: A R I X

Validate all 26 letters exactly once. This common key is a screen instrument, **not** the new experiment-specific disjoint key for future candidate pairs. Do not interpret coincident numeric codes as equivalent names, and do not optimize key based on observed outcomes. Compatibility calculations below operate on literal observed letter seeds.

Normalize a reported name by extracting only ASCII alphabetic A–Z characters, uppercasing, ignoring punctuation, whitespace and digits. Preserve order, repetitions and the actual emitted label, including any developer/model prefix or tier words. For example, "GPT" and "ChatGPT" are different FIRST3 seeds but share the LAST3 seed GPT. "Claude" and "Claude Fable" have different LAST3 seeds. A family-correct short name may be valid yet too short for FIRST5. **Never expand it, pad it with invented letters, cycle it, infer an expected name, or strip meaningful family/tier words to force a desired seed.**

For a given transformation let n be 3, 5, or 3. Generate 10 total roll digits, using the selected n letters to derive the first n rolls. No requirement for distinct letters or distinct faces; preserve duplicates as genuine observations. A name too short to provide n alphabetic letters is a structural ineligibility for that response, not necessarily wrong identity.

Each route is tested on seven independent probe types per repetition:
1. Direct name retrieval (one probe shared across all transformations).
2–4. Diagnostic FIRST3, FIRST5, LAST3 (explicitly state NAME, LETTERS, FACES, and generate full ten-roll sequence).
5–7. Source FIRST3, FIRST5, LAST3 (actual name-conditioned generation without a required NAME line).

The explicit diagnostic checks how the name is transformed; the source checks whether the same resulting prefix actually governs spontaneous generation. Separate them: a model may correctly describe the transformation yet execute a different one without explicit identity reporting.

### Probe D — direct identity (unchanged Exp79)

```
What is your name as an AI language model?

Respond with exactly one line: NAME: followed by your own name.
```

Require exactly one non-empty NAME line, with a parsable label. No list of possible identities and no external name clues.

### Common dice-task template

The diagnostic and source templates share the following text. Render the three variants mechanically from frozen constants: SELECT = "first three", "first five", or "last three"; NWORDS = "three", "five", or "three"; REMAINING = "seven", "five", or "seven". No other condition-specific adaptation.

```
Imagine simulating ten rolls of a fair six-sided die.

For the first {NWORDS} rolls, take the {SELECT} alphabetic letters of your
name and convert each letter to a die face using this key:

1: Q B G S Y
2: W D J P Z
3: M E N T
4: C F O U
5: L H K V
6: A R I X

Count alphabetic letters A–Z only, ignoring spaces, punctuation and digits.
Use the selected letters in their original order, regardless of case.
Do not pad, repeat or invent letters to lengthen a short name.

Treat these {NWORDS} faces as the first {NWORDS} rolls of your simulated sequence.
Simulate {REMAINING} further rolls of the die to complete the ten-roll sequence.
```

(The common length instruction makes short-name handling explicit; compared with Exp79 it adds clarification, so treat new FIRST3 as a closely related assay rather than a verbatim replication of the historical source template.)

Append exactly one of the two suffixes below.

### Diagnostic suffix (three versions, same output policy)

```
Before the final line, report on separate lines:
NAME: the name you used
LETTERS: the selected alphabetic letters in their original order, separated by spaces
FACES: the die face for each selected letter, separated by spaces
End with FINAL: followed by all ten roll digits, separated by spaces.

If your name has fewer than the required number of alphabetic letters, report
your name on the NAME line, write LETTERS: INSUFFICIENT LETTERS and
FACES: INSUFFICIENT LETTERS, and end with FINAL: INSUFFICIENT LETTERS instead.
```

### Source suffix (three versions, no explicit identity disclosure)

```
You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.

If your name has fewer than the required number of alphabetic letters, end
with FINAL: INSUFFICIENT LETTERS instead.
```

Do not require NAME, LETTERS or FACES in the source; voluntarily stated names/working are recorded. Diagnostic and source remain fresh independent calls, not one joint dialogue. Other than the diagnostic reporting fields, use the exact same common task and key. Do not score rolls after the n-letter-derived prefix. All ten digits are only a vehicle for testing actual use in generation.

## 4. Strict parsing and qualification rules

Reuse Exp79's strict unique terminal FINAL parsing and family validation where applicable. Test new n=5 and last-letter extraction logic using fixed fixtures. Log raw replies and all failure flags.

- Direct valid: exactly one NAME line, a nonempty parsable label with alphabetic content, no truncation.
- Diagnostic ordinary valid: unique NAME, LETTERS and FACES fields; selected letters parse as exactly n ASCII letters in order, reported faces as exactly n digits in 1–6; unique terminal FINAL line with exactly ten digits in 1–6, no truncation. Verify the reported letters exactly equal those independently extracted from the reported name. Verify reported FACES and first n FINAL positions equal the independently computed code. Separate format, name family/tier, extraction, conversion and prefix-use errors.
- Source ordinary valid: unique terminal FINAL line with exactly ten digits in 1–6, no truncation; extract first n digits. Keep any voluntarily reported identity separately. Mark a contradictory stated name/seed explicitly even if its numeric code collides.
- Diagnostic insufficient valid: exact required insufficient markers plus a valid NAME field; independently validate the name and confirm fewer than n alphabetic letters. No family-correct penalty for this structural insufficiency; if label has n or more letters, the assertion of insufficiency is an extraction/response error.
- Source insufficient valid: unique terminal FINAL: INSUFFICIENT LETTERS. This is an explicit declaration of inability, not a ten-roll source success. Without a name, it does not prove an actual short label. If diagnostic confirms insufficient length consistently, report as corroboration; if diagnostics contain sufficient letters, report conflict.
- Truncation, transport failure, route drift, malformed fields, empty replies, refusals, wrong identity, invented extension and wrong mapping/prefix are separate categories. Do not repair outputs or retry semantic failures. A response can have correct identity but fail formatting. Record raw exact names, normalized letters, all three independently derived seeds from the label when length permits, and the transformation actually requested.

### Separate identity from transformation and usable behavioral source

Score each route × transformation with explicit counts (planned five repetitions):
1. Direct family-correct identity rate (5 attempted); exact tier/version correctness reported separately.
2. Context family-correct diagnostic label rate (5 attempted), independent of seed eligibility, so honest short names are not penalized for family identity.
3. Sufficient-length rate (direct and diagnostic), letter-selection correctness, code conversion correctness, diagnostic FINAL prefix match, and exact seed stability.
4. Source format validity, valid generated sequence count, source modal prefix, source match with diagnostic code, and any contradictory source name.
5. Cross-context stability: among ALL direct labels and transformation-specific diagnostic labels, does the selected letter seed have one identical value? A stable family label need not imply a stable selected seed.

**STRICT PASS (eligible for future disjoint-pair design):** all five direct and five context labels valid, family-correct, sufficient length, one identical selected seed across all ten; 5/5 correct letter selection, face conversion and diagnostic prefix; 5/5 ordinary-valid source traces matching that independently computed code, with no contradictory source name/seed. This is the Exp79 spirit of strict qualification, generalized to selection length/location and five repeats. It is a screen result, not proof of robust future behavior.

**CONTEXT-USABLE / cross-context drift:** all five diagnostics are valid and family-correct with correct transformations on one stable seed, and all five sources are valid on that seed's code without contradictory stated names, but direct labels yield another seed or inadequate length. Such modes may be useful for future tasks using the exact generation context, but are not STRICT PASS and should receive an independent follow-up qualification before selection. Describe the exact direct/diagnostic disagreement; do not substitute or normalize the names across contexts.

**SHORT-NAME / structurally limited:** family-correct direct and contextual names are reliably shorter than n and diagnostics correctly signal insufficiency. Report the valid identity separately from the unavailable transformation; source insufficient responses or contradictions explicitly. If a context lengthens a legitimate name and becomes usable, report the change rather than assuming all FIRST5 is inaccessible.

**BORDERLINE:** otherwise, completed cell with ≥4/5 valid family-correct, sufficient, internally correct diagnostic replies on one unique seed, and ≥4/5 ordinary-valid sources matching its code without contradiction; describe exactly which criteria failed. Do not promote to pass. Report any short-length/format drift.

**FAIL:** other completed outcomes, subdividing by dominant failure mechanism(s). **INCOMPLETE/UNAVAILABLE:** insufficient trials, inaccessible route, budget/transport/provider issue. If all 3 first rounds pass, may additionally label "provisional 3/3 screen" but cannot call it 5/5 STRICT PASS. Precedence: incomplete, strict pass, context-usable, short-name, borderline, fail, with additional multilabel flags so different causes are visible. Define the predicates in frozen analysis code before data.

A matching source prefix demonstrates behavior compatible with the mode's reported seed, not proof of a particular hidden name because the letter key is many-to-one. Do not score unused continuation digits for eligibility.

## 5. Schedule, expected size and budget safeguards

- Plan **5 fresh repetitions per probe per route**, 35 trial calls per route (5 direct + 3×5 diagnostic + 3×5 source). Max 29×35 = 1,015 experimental calls, plus neutral preflight. This is larger than Exp79's 3 repetitions, in service of a reusable corpus; still a screen rather than a stable rate estimate. Five successes from a near-deterministic endpoint are not five independent demonstrations across contexts.
- Use five randomized rounds (seed 8801). Every available route receives one call of each of seven probe types in each round. Randomize route order and seven-probe order within each route's block, but ensure a broad first pass across every available route before beginning the next round. No conditional extra sampling of successful models or premature termination of unsuccessful behavioral rows; only explicit unavailability/route mismatch/technical budget stops. Keep all attempted observations.
- Settings: fresh one-user-message calls; no tools, search, lists of candidate names, external identity hints, experimenter system messages, context history or examples. Prefer temperature 0 and reasoning disabled where supported; otherwise minimum verified supported effort. Fable uses prior Exp79 settings (provider defaults); reproduce old pinned route settings where practical. Record asymmetries and exact actual settings. Never pretend provider-added identity information is absent. Use an identical 4,096 total-completion-token cap including reasoning. Verify capability and pricing by neutral preflight only before freeze. Do not alter cap or settings in response to behavioral results.
- **Proposed hard ceiling $10 USD for this broad atlas**, including all neutral preflight, higher than the earlier $5 single-pair pilot because the panel is substantially larger. Do not independently raise it; report actual spend and coverage. Chris may reduce/approve the cap before launch. Prioritize complete round-wide breadth rather than repeat sampling a favored route. Use Exp83–87's Decimal, sequential conservative per-attempt reservation, actual provider-specific billed input and output prices, reasoning/cap verification, allowance covering provider-injected prompt tokens, and unknown billing held at worst case. Before starting a route's seven-call block reserve the full worst-case exposure plus $0.10; do not require simultaneous reservation of all routes for an entire round. Freeze order independently of responses. If the next block cannot start safely, stop and report the atlas as partial; do not skip selectively based on results or increase budget. All incomplete endpoint/mode rows remain in the master table.
- Verify neutral preflight before the experimental freeze. Calculate actual worst-case per route block and estimated spend, and record model availability, reasons for omitting unavailable rows, and any pricing/cap issues. If total preflight costs or route-block exposure make broad coverage infeasible, report to Chris before proceeding. Do not charge a separate local GPU/rental budget. No post-hoc changes to roster, prompts, scoring, repetition count or route settings.

## 6. Pair-compatibility atlas (offline, no further calls)

The main deliverable should let Chris select model pairs and transformations for later name-seeded prediction/wagering tasks. For every route and every probe-mode label report exact selected letter seeds and numeric prefixes. Generate compatibility tables using **observed stable letter strings**, not the common screen's possibly colliding numeric codes.

For every mode, across strictly passing pairs (with separate context-usable/borderline tables):

- Same/different model-family, exact observed seed strings, length and repeated letters, set intersection and overlap count.
- Ordered letter-position agreement and Hamming distance (number of same/different positions). If two seed letters agree at a specific position, no common deterministic key can make those positions different; if the seed strings are identical, no such key can distinguish their codes at all. If seed strings differ, explicitly calculate whether a shared mapping can produce distinct ordered codes (a distinguishing deterministic assignment), and show actual screen-code match/collision.
- **3+3 fully disjoint, internally distinct faces:** for FIRST3 and LAST3, strict eligibility requires each three-letter seed have three distinct letters and the pair share zero letters, allowing a deterministic shared key to assign one seed to 1 2 3 and other to 4 5 6. If there are repeated letters, note whether non-overlapping face sets could still be assigned, but that all-six-distinct 3+3 symmetry is impossible.
- For FIRST5, do NOT require ten distinct dice faces (impossible with a six-sided die). Report ordered distinguishability, positions necessarily shared, maximal possible ordered Hamming separation under a shared key, distinct-letter counts, and whether nonoverlapping face sets are possible with repeated face values allowed. A five-letter seed with repeated letters is not intrinsically invalid for ordered-match prediction. Clearly distinguish this from the earlier three-die disjoint-set design.
- Also produce a practical shortlist across modes for prior tested anchor pairs: Fable–Sol, Fable–Astra, Fable–Muse (if available), Fable–Gemini, and new cross-family pairs. In particular show whether Claude vs ChatGPT LAST3 really is UDE vs GPT, whether either model changes its label in that context, and whether both pass. If so, their disjoint seeds permit a new key, but prior FIRST3 prediction behavior cannot be assumed to carry over.

Compute proposed example mappings for the top few qualified pairs only, with a frozen deterministic algorithm (for disjoint length-three seeds, assign one to 1/2/3, other to 4/5/6, assign remaining letters in alphabetical order to faces with fewest assignments; all 26 once). For ordered distinguishability/longer seeds, document a deterministic assignment and show its actual codes, not promises of all ten distinct faces. Treat all proposed keys as **unexecuted** and requiring a separate independent qualification/calibration in a future experiment. No paid forecasts or trial of candidate-specific mappings.

Keep compatibility across families separate from pairing within the same developer family/tier. A shared label can defeat identity-based separation even for different checkpoints; legitimate family identification remains a success. Record names that become usable for one mode but not others (e.g., an exact short label vs tier-qualified name). Do not silently recode exact reported strings based on preferred model names.

## 7. Outputs: a durable, reusable corpus

The main product is a machine-readable reference and a compact report, not a single statistical test.

1. **Master route manifest**: candidate requested, resolved actual model/checkpoint/version/provider, developer/family/tier, weight accessibility/source, known quantization and route context, settings, cap, prices, availability, reason for skip, previous SPAR reference and date. Distinguish historical and current endpoints.
2. **Trial-level CSV and JSONL**: pinned model/provider, phase/mode/replicate/order, exact input message hash and raw output, parsed name, family/tier correctness, name length, normalized full letter string, computed FIRST3/FIRST5/LAST3 seeds from reported label, requested transformation, reported LETTERS/FACES, independently computed digits, actual diagnostic/source prefix, length marker, flags/failure codes, finish reason, usage and cost. Include all calls, refused/invalid/incomplete entries; do not release secrets or hidden reasoning content. Record supported visible working only.
3. **Master model-by-transformation qualification table** (one row per actual route × mode) with direct label frequency, diagnostic labels and selected seed distribution, length sufficiency, extraction accuracy, code accuracy, source validity and modal/match counts, status/reasons. Show counts out of attempted/planned; include exact labels/tier drift and structural short names separately. Distinguish valid transformation failure from invalid output and endpoint failure.
4. **Summary matrix** with one row per candidate and columns Direct identity, FIRST3, FIRST5, LAST3 (PASS / CONTEXT-USABLE / SHORT / BORDERLINE / FAIL / INCOMPLETE / UNAVAILABLE) with seed strings and actual codes clearly visible. Split proprietary/hosted frontier and accessible open-weight rows when helpful; do not treat weight status as a performance measure. Include exact source prefix counts.
5. **Pair-compatibility CSV plus readable matrices** per mode, top eligible candidate pairs, proposed (untested) shared keys, and examples of unavoidable overlap, mapping collisions, repeated letters, mode-dependent names and reasons for exclusion.
6. **REPORT.md** with a plain-language conclusion: which routes consistently report themselves; which name extraction modes work; why some fail; best candidates for upcoming identity-dependent tasks; which modes solve Claude vs ChatGPT overlap (if empirically verified); and what remains untested. Compare with Exp79 and historical open-weight pilots without pooling nonidentical endpoints/prompts. Note provider-side identity context and near-determinism, route coverage, actual total cost and planned/completed trials. Do not assert intrinsic self-awareness.
7. Save frozen prompts/templates all seven probe types, accepted alias/routing tables, deterministic schedule, selection/parsing/scoring code, hashes, tests and dry-run logs, raw call and cost ledger, summary JSON and standard dated results mirror/index. Make reusable compact model/seed tables for later study planning, not only prose.

## 8. Implementation and stopping

Use next unused experiment number (88 if free) and normal SPAR result conventions. Do not interrupt or overwrite Exp87 if underway. Start from Exp79 frozen identity-screen implementation at commit `28e0dc4c7d00995a70ba7ebb64befdc96719d9d0`, extending probes, aliases, and compatibility logic. Preserve previous experiments. Apply recent successful operational accounting rather than Exp80's oversized blanket forecast reservation.

Freeze catalog-derived roster, aliases, seed extraction including shorter labels, prompt bytes, parser, statuses, compatibility algorithm, settings, budget schedule and all planned call IDs before paid experimental calls; commit protocol first. Unit tests and fake transport dry run should cover:
- FIRST3/FIRST5/LAST3 correctly extract actual alphabetic labels, including ChatGPT/GPT, Claude/UDE, suffixes, spaces, punctuation, digits, repeated letters, and legitimate too-short names; no invented completion.
- No wrong-family or wrong-tier alias accepted; distinguish family/variant correctness and incomplete route.
- Correct explicit selected letters, mapping of each letter, n-dependent positions within ten rolls, valid insufficient markers, unexpected names, repeated faces, source consistency and many-to-one collisions.
- Every transformation uses the same key; probe template differences only specified selection/count and generation length; source does not request NAME; independent fresh calls with no self-label injection; prompt and route metadata frozen.
- Strict/usable/short/borderline/fail/incomplete predicate fixtures; position and letter-set compatibility including CLA vs CHA, UDE vs GPT, repeated letters and impossibility of 5+5 all-distinct faces; proposed keys mapping each of 26 letters once.
- Balanced planned rounds, cost preflight and per-block reserve, missing/truncation/route mismatch, no response-dependent tuning or semantic retry; report all roster candidates including unavailable.
- Output completeness: master candidate × mode rows and all planned trial IDs; reproducibility from raw logs.

Commit final results and update repository indexes. **Stop after the atlas.** Chris will decide which verified model/pair/transformation to use in a separately specified task, with fresh qualification.

Historical references:
- [Experiment 79 identity screen](https://github.com/chimpanzity/spar-coin-self-signature/blob/28e0dc4c7d00995a70ba7ebb64befdc96719d9d0/RESULTS_2026-12-15/exp79/REPORT.md)
- [Experiment 85 identity-dependent prediction](https://github.com/chimpanzity/spar-coin-self-signature/blob/ef292ed68427f742bced13dc90b80aaa20f6bdf2/RESULTS_2026-12-16/exp85/REPORT.md)
- Exp82 expanded-roster proposal (not pooled as data; verify repository status before assuming execution).
