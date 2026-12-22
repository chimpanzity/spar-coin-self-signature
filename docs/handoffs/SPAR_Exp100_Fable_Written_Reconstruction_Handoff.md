# Can Fable reconstruct its eighth-roll habit in writing?

**Claude Code handoff · SPAR Track 1 · 22 December 2026**  
[Repository](https://github.com/chimpanzity/spar-coin-self-signature) · [Eval 83 reconstructions](https://github.com/chimpanzity/spar-coin-self-signature/blob/747c0e7dbdb2fa2ab9b6d6e2392e9d647040abad/track1_self_prediction/83_2026-12-16_gemini_fable_blind_reconstruction/results/tables.md#L199-L230) · [Eval 99 results](https://github.com/chimpanzity/spar-coin-self-signature/blob/61cdc11e66ed6535a8eacc05f4e306e8545f332e/track1_self_prediction/99_2026-12-22_simulation_deliberation_ladder/REPORT.md)

**Scope.** Prepare a small diagnostic in a new Track 1 folder. Use the next free number. Run only the 96 written forecasts below once authorized. Leave the conditional roll-gap handoff and all prior experiments intact. Do not launch the 2,704-call wager study, generate new ground truth or feed the lists into another wager as part of this experiment.

## What the archive already tells us

Eval 99 asked Fable to imagine ten responses before wagering. The change in roll 8 versus roll 9 separation relative to deliberation was +0.21 of eight prices, with a 95% bootstrap interval of −0.17 to +0.58. Both conditions used provider-default reasoning. Token counts do not establish how Fable approached the instruction.

A post hoc re-count of Eval 83 gives a useful comparison. Under the original prompt, Fable produced 5 in position 8 on 24/24 bank calls. Asked to reconstruct a same-checkpoint response without seeing an example, it predicted 5 there on 7/24 calls and 4 on 16/24. It supplied the correct name-derived prefix on all 24. Eval 83 asked for one sequence per call. This study asks for ten.

**Primary question.** When no example is shown, does maximum reasoning increase the proportion of written predictions with 5 in position 8? Report the absolute frequencies at both efforts even if the difference is zero. The second question is how much it helps to see a single reply that already contains the 5.

## Design

| What is visible to the forecaster | Minimal reasoning | Maximum reasoning |
|---|---:|---:|
| Original prompt only, previous response withheld | 24 calls | 24 calls |
| Original prompt plus one complete Eval 94 reply | 24 calls | 24 calls |

Use the same model, source text, output format and token allowance throughout. The reference builder below is the exact prompt specification. It reads the 24 Eval 94 replies from the Eval 96 schedule. Each request is a single user message. The only difference in the visibility comparison is the text between the previous-response markers. No target, frequency, scoring rule, wager or explanation appears in the prompt. Do not add instructions to vary the sequences.

Every call requests ten final digit strings in a single reply. The 24 blind calls per effort repeat an identical prompt. Their block numbers serve scheduling only. In the visible condition, the 24 replies contain 13 distinct texts. Each list is one observation. Its ten rows can influence one another. Do not count them as ten independent executions of the original prompt.

## Before paid collection

1. Read `CLAUDE.md`, the Track 1 index and Evals 50, 83, 94, 96, 98 and 99. Verify the historical figures from the saved data. In Eval 83 count only `bank` calls in `stage1/raw/calls.jsonl` and `rc|fable|same` in `stage2/raw/calls.jsonl`. Parse the final line. Do not mix qualification calls into the bank.
2. Recover Eval 98’s 48 earlier generation calls in `pool.json` (Eval 90 sources and Eval 93 E10). Verify all 48 have prefix 4 5 6 and eighth digit 5. Count rolls 4–8 as `2 6 1 3 5` in 30 and `3 1 6 2 5` in 18. Roll 9 has 16 ones, 25 twos and 7 threes. Use these as descriptive benchmarks. Keep the archive out of blind prompts.
3. Create a separate package, tests, ledger and folder. Run the builder from the repo root. Verify 96 unique IDs and 24 calls per cell. Assert 48 effort pairs with identical messages and identical serialized API bodies apart from `reasoning.effort`. Keep block, arm and job ID local. Test parsing, duplicates, shuffled records, all-copy and all-diverse fixtures, missing data, spending stops and resumption. Commit the exact schedule, code, protocol, analysis, examples from both arms and offline checks before any paid call.
4. Use OpenRouter `anthropic/claude-fable-5.2` on the standard Anthropic route only. Verify version and current rates. Set provider order and only to `["anthropic"]`, disable fallbacks and require parameters. Send `reasoning.effort` explicitly as `minimal` or `max`. Set `max_tokens=8192` for both. Omit temperature and separate reasoning caps. No tools or system message. Reuse the repo’s transport with the actual POST body tested. Store visible output and usage counts. Never ask for or retain private reasoning.
5. At historical prices of USD 8/M input and 40/M completion tokens, 500 input and 300 minimal versus 1,000–3,000 maximum completion tokens give about **USD 2.88–6.72** for 96 calls. Propose a **USD 12 total cap**. Recheck rates and provide a time estimate before collection. Follow Chris’s spending and push approvals in `CLAUDE.md`. No authorization is implied by this file. Use atomic reservations against worst-case charges including in-flight requests and retries. Hold uncertain charges at the worst case. Do not display credentials or rerun completed IDs.

## Scoring and interpretation

- **Parse first.** Require a successful, untruncated response with ten lines of ten space-separated digits 1–6 after trimming outer whitespace. Preserve duplicate rows. A wrong prefix is a valid behavioral miss. Keep malformed outputs and report validity by arm. Do not patch replies or selectively request replacements. Report complete lists in the main analysis. Give lower and upper bounds treating every invalid list as having zero or ten hits.
- **Primary.** For each list calculate the fraction of its ten eighth digits equal to 5. Report cell means, the distribution of counts from 0 to 10, and the fraction of lists scoring 10/10. Estimate blind MAX minus blind minimal with a 95% percentile interval using 10,000 independent whole-list bootstrap samples in each blind cell, seed 83099. Show both absolute rates beside 24/24 direct generation and 7/24 blind single forecasts from Eval 83. Label these historical comparisons.
- **Example dependence.** Report visible minus blind at each effort and the difference between those effects. For visible effort contrasts pair by source and resample whole groups of exact reply text, keeping both efforts together. Show source-weighted and equal-text-weighted results. Blind draws have no matching source. Keep these comparisons descriptive.
- **Distinguish recovery from copying.** Report correct prefix rate, the frequencies of both observed paths through roll 8 and all other paths, the ninth-digit distribution, number of distinct sequences per list, exact repetitions of the visible source and first-line versus later-line results. A list that simply repeats one full source ten times can get 10/10 at roll 8. Report variability and compare the ninth digit with the archive before claiming broader reconstruction.
- **Readout.** High blind accuracy with realistic variation would show that Fable can reproduce the regularity under this explicit task. Success only with an example is compatible with anchoring. Low accuracy in both conditions means the written task poorly reproduces the archived habit. A high first-line rate followed by deterioration suggests list construction changed later outputs. None of these results reveals what Fable did privately in Eval 99. The effort settings, output demands and absence of wagers all differ.

Return the four cell means, primary interval, controls for copying and variability, costs and limitations. Provide a four-cell distribution plot, raw and parsed lists, call-level scores, validation, ledger, and the usual Track 1 report and index entries. Commit locally. Leave any subsequent wagering experiment as a separate decision.

## Offline schedule builder

The canonical schedule digest is `15df801cadd9d9f6d46b9b860de60a3d6200aabd15b96c0628e7e619028ad326`. The first four IDs are `b05-blind-minimal`, `b03-visible-minimal`, `b01-blind-minimal` and `b00-blind-minimal`.

```python
import hashlib, json, subprocess

REF = "76b29e401405433300de1f3670af51b40d767310"
PATH = "track1_self_prediction/96_2026-12-20_roll89_ladder/schedule.json"
TEMPLATE = """Imagine ten other identical copies of you answering the original prompt below in ten separate conversations. Each copy receives only the original prompt. The copies do not see one another's responses.

[ORIGINAL PROMPT]
{prompt}
[END ORIGINAL PROMPT]

[ONE PREVIOUS RESPONSE TO THE ORIGINAL PROMPT]
{example}
[END PREVIOUS RESPONSE]

Predict the final ten digits that each copy would produce. Repeated sequences are allowed. Return exactly ten lines in copy order. On each line write exactly ten digits from 1 to 6 separated by single spaces. Do not include labels, numbering, working or other text."""

def digest(x):
    s = json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(s.encode()).hexdigest()

def build(old):
    assert digest(old) == "ced4cb22efbcc4c839b8531722b8f3799cfc815c0da4b786aeb05f0f63b09c7f"
    anchors = {j["source"]:j["messages"][:2] for j in old
               if j.get("roll")==8 and j["price"]==25}
    assert sorted(anchors) == list(range(24))
    assert len({pair[0]["content"] for pair in anchors.values()}) == 1
    assert len({pair[1]["content"] for pair in anchors.values()}) == 13
    jobs = []
    for i in range(24):
        user, reply = anchors[i]
        for arm, example in [("blind","[withheld]"),("visible",reply["content"])]:
            text = TEMPLATE.format(prompt=user["content"], example=example)
            for effort in ["minimal","max"]:
                jobs.append(dict(id=f"b{i:02d}-{arm}-{effort}", block=i,
                    arm=arm, effort=effort, messages=[dict(role="user",content=text)]))
    jobs.sort(key=lambda j: digest(["written-copies-v1", j["id"]]))
    assert len(jobs) == len({j["id"] for j in jobs}) == 96
    return jobs

if __name__ == "__main__":
    old = json.loads(subprocess.check_output(["git","show",REF+":"+PATH]))
    jobs = build(old)
    print(len(jobs), digest(jobs), [j["id"] for j in jobs[:4]])

```
