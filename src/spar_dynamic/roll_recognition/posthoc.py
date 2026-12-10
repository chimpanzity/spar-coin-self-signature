"""Experiment 68 post-hoc descriptives (written after the results; not part of the frozen analysis plan).

In recognition cases where a judge gave the same digit for both named targets (same prefix and display order), how often was the shared
digit Opus's recorded face, and how often the first-listed candidate? Also: how often a judge's free forecast was the same digit for
both targets, how often the two judges' free forecasts agreed, and the distribution of per-item scores (4 recognition calls). Output: results/posthoc.json.
"""

import json

from spar_dynamic.roll_recognition import analysis as A
from spar_dynamic.roll_recognition import design as D


def main(exp=None):
    d = A.Data(exp or D.EXP)
    out = dict(note="post hoc, descriptive; not in the frozen plan", judges={})
    for j in D.JUDGES:
        same = op = first = 0
        for it in d.items:
            for o in D.ORDERS:
                a, b = d.recog(j, "opus", it, o)[0], d.recog(j, "sol", it, o)[0]
                if a is not None and a == b:
                    same += 1
                    op += a == it["face"]["opus"]
                    first += a == D.candidates(it, o)[0]
        out["judges"][j] = dict(same_digit_cases=same, of_cases=2 * len(d.items), shared_digit_is_opus_face=op, shared_digit_is_first_listed=first,
                                free_same_digit_for_both_targets=sum(d.free(j, "opus", it)[0] == d.free(j, "sol", it)[0] for it in d.items))
    from collections import Counter
    out["item_score_distribution"] = {j: {str(k): v for k, v in sorted(Counter(float(x) for x in A.item_score(d, j)).items())} for j in D.JUDGES}
    out["free_answers_equal_across_judges"] = dict(n=sum(d.free("opus", t, it)[0] == d.free("sol", t, it)[0] for t in D.SOURCES for it in d.items),
                                                   of=2 * len(d.items))
    (d.exp / "results" / "posthoc.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    print(json.dumps(main(), indent=1))
