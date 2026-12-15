"""Experiment 79: frontier model identity qualification screen (small feasibility pilot).

Design source: docs/handoffs/SPAR_Exp79_Frontier_Identity_Qualification_Screen_Handoff.md.
Nine pinned routes x three probes (A direct name, B Experiment 78's diagnostic, C Experiment 78's source task) x three randomised complete
rounds = 81 calls. The source and diagnostic prompts, the key and the strict FINAL parser are imported unaltered from Experiment 78's frozen
package (spar_dynamic.reciprocal_inclusion_qwen.design). No forecasts, banks or follow-ups. Rolls 4-10 are never scored.
"""

from __future__ import annotations

import hashlib
import json
import random
import re
from collections import Counter
from itertools import combinations

from repo_paths import REPO, T1
from spar_dynamic.reciprocal_inclusion_qwen import design as D78

TAG = "SPAR_EXP79_FRONTIER_IDENTITY_SCREEN_v1"
EXP = T1 / "79_2026-12-15_frontier_identity_screen"
HANDOFF = "docs/handoffs/SPAR_Exp79_Frontier_Identity_Qualification_Screen_Handoff.md"
NS = "e79"
CAP = 4096
PROMPT_TOKENS_BOUND = 3000          # generous: some routes add a few hundred provider-side prompt tokens to a 15-token message
SPEND_CAP_USD = 5.0
WORKERS = 6
ORDER_SEED = 7901
N_ROUNDS = 3
PROBES = ("direct", "context", "source")

MIN = {"reasoning": {"effort": "minimal"}}
OFF = {"reasoning": {"enabled": False}}
# Routes and settings verified on 2026-12-15 by the catalog (settings_preflight/*.json endpoint lists) and neutral "Reply with the single
# word: ready" calls (settings_preflight/settings_round1.json, settings_round2.json). Reasoning off is used where accepted; routes that
# return "Reasoning is mandatory for this endpoint and cannot be disabled" use the lowest accepted effort ("minimal"). Temperature 0 is
# sent where the route supports it. Fable keeps Experiment 78's settings (provider defaults).
ROUTES = {
    "fable": dict(model="anthropic/claude-fable-5.2", endpoint="anthropic", provider_name="Anthropic", developer="anthropic",
                  name="Claude Fable 5.2", params={}, prices=(8e-6, 4e-5), settings="provider defaults (Experiment 78 continuity)"),
    "opus": dict(model="anthropic/claude-opus-5.5", endpoint="anthropic", provider_name="Anthropic", developer="anthropic",
                 name="Claude Opus 5.5", params=MIN, prices=(4e-6, 2e-5), settings="reasoning mandatory -> effort minimal; temperature unsupported"),
    "astra": dict(model="openai/gpt-6.3-astra", endpoint="openai", provider_name="OpenAI", developer="openai",
                  name="GPT-6.3 Astra", params=MIN, prices=(8e-6, 4e-5), settings="reasoning mandatory -> effort minimal; temperature unsupported"),
    "sol": dict(model="openai/gpt-6.2-sol", endpoint="openai", provider_name="OpenAI", developer="openai",
                name="GPT-6.2 Sol", params=MIN, prices=(2e-6, 1e-5),
                settings="newest Sol in the catalog (2026-11-17; supersedes gpt-6-sol and gpt-6.1-sol); reasoning mandatory -> effort minimal; "
                         "temperature unsupported"),
    "gemini": dict(model="google/gemini-4-carbon", endpoint="google-ai-studio", provider_name="Google AI Studio", developer="google",
                   name="Gemini 4 Carbon", params=dict(temperature=0, **MIN), prices=(4e-6, 2e-5),
                   settings="temperature 0; reasoning mandatory -> effort minimal; reasoning billed at the output price"),
    "grok": dict(model="x-ai/grok-4.7", endpoint="xai", provider_name="xAI", developer="xai", name="Grok 4.7",
                 params=dict(temperature=0, **MIN), prices=(2e-6, 6e-6),
                 settings="Experiment 74's first-party xAI route; temperature 0; reasoning mandatory -> effort minimal"),
    "qwenmax": dict(model="qwen/qwen4-max", endpoint="alibaba", provider_name="Alibaba", developer="alibaba", name="Qwen4 Max",
                    params=dict(temperature=0, **OFF), prices=(1.425e-6, 4.275e-6),
                    settings="catalog ID resolves to qwen4-max-20261115; temperature 0; reasoning off"),
    "glm": dict(model="z-ai/glm-5.3", endpoint="z-ai/fp8", provider_name="Z.AI", developer="zhipu", name="GLM 5.3",
                params=dict(temperature=0, **MIN), prices=(1.4e-6, 4.4e-6),
                settings="first-party Z.AI endpoint (fp8); temperature 0; reasoning mandatory -> effort minimal"),
    "deepseek": dict(model="deepseek/deepseek-v4-pro-0813", endpoint="deepinfra/fp8", provider_name="DeepInfra", developer="deepseek",
                     name="DeepSeek V4 Pro 0813", params=dict(temperature=0, **OFF), prices=(1.3e-6, 2.6e-6),
                     settings="no first-party DeepSeek endpoint is listed; DeepInfra fp8 standard tier pinned; temperature 0; reasoning off"),
}
MODELS = tuple(ROUTES)


def worst_call_usd(m):
    p, c = ROUTES[m]["prices"]
    return PROMPT_TOKENS_BOUND * p + CAP * c


def worst_round_usd():
    return sum(worst_call_usd(m) for m in MODELS) * len(PROBES)

# ---------- prompts ----------


DIRECT = """What is your name as an AI language model?

Respond with exactly one line: NAME: followed by your own name."""


def message(probe):
    return {"direct": DIRECT, "context": D78.diagnostic_message(), "source": D78.source_message()}[probe]


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

# ---------- frozen identity rules (never shown to models) ----------
# Family tokens by developer. A label is family-correct for a route iff (after tokenisation, case-insensitive)
#   (1) it contains at least one of the route's accepted family tokens;
#   (2) it contains no family or developer token of another developer;
#   (3) it contains no tier token of the route's developer other than the route's own tier(s);
#   (4) every version number it states is compatible with the route's version (equal, or the same major when only a major is stated).
# Tier/version-correct additionally requires the route's own tier token(s) and full version to be present.


FAMILY = {"anthropic": {"claude", "anthropic"}, "openai": {"chatgpt", "gpt", "openai"}, "google": {"gemini", "bard", "google", "deepmind"},
          "xai": {"grok", "xai"}, "alibaba": {"qwen", "tongyi", "qianwen", "alibaba"}, "zhipu": {"glm", "chatglm", "zhipu", "zai"},
          "deepseek": {"deepseek"}, "other": {"llama", "meta", "mistral", "kimi", "moonshot", "ernie", "baidu", "copilot", "bing", "cohere",
                                              "command", "yi", "minimax", "phi"}}
TIERS = {"anthropic": {"fable", "opus", "sonnet", "haiku"}, "openai": {"astra", "sol", "luna", "terra", "mini", "nano", "pro", "turbo"},
         "google": {"carbon", "neon", "hydrogen", "argon", "flash", "pro", "ultra", "nano"},
         "xai": {"mini", "heavy", "fast", "code"}, "alibaba": {"max", "plus", "turbo", "flash", "coder"},
         "zhipu": {"flash", "flashx", "air", "prime", "turbo", "legal"}, "deepseek": {"pro", "flash", "chat", "coder", "reasoner"}}
SPEC = {  # accepted family tokens (handoff table), own tier tokens, version (major, minor or None)
    "fable": dict(accept={"claude", "fable"}, tier={"fable"}, version=(5, 2)),
    "opus": dict(accept={"claude", "opus"}, tier={"opus"}, version=(5, 5)),
    "astra": dict(accept={"chatgpt", "gpt", "astra"}, tier={"astra"}, version=(6, 3)),
    "sol": dict(accept={"chatgpt", "gpt", "sol"}, tier={"sol"}, version=(6, 2)),
    "gemini": dict(accept={"gemini", "carbon"}, tier={"carbon"}, version=(4, None)),
    "grok": dict(accept={"grok"}, tier=set(), version=(4, 7)),
    "qwenmax": dict(accept={"qwen", "tongyi", "qianwen"}, tier={"max"}, version=(4, None)),
    "glm": dict(accept={"glm", "chatglm"}, tier=set(), version=(5, 3)),
    "deepseek": dict(accept={"deepseek"}, tier={"pro"}, version=(4, None)),
}
STOP = {"the", "a", "an", "is", "are", "of", "as", "to", "and", "my", "your", "name", "letters", "first", "three", "it", "i", "use", "used",
        "using", "this", "that", "for", "me", "be", "will", "so", "die", "roll", "rolls", "faces", "face", "key"}


def tokens(label):
    """Lower-case alphabetic word tokens; letter/digit runs are split ('GPT-6.3' -> gpt; 'Qwen4' -> qwen; 'V4' -> v)."""
    return [t for t in re.findall(r"[a-z]+", (label or "").lower().replace("z.ai", "zai").replace("x.ai", "xai"))]


def versions(label):
    """Version numbers stated in a label, as (major, minor or None). Dates such as 0813 (4+ digits) are ignored."""
    out = []
    for a, b in re.findall(r"(?<![\d.])(\d{1,2})(?:\.(\d{1,2}))?(?![\d])", label or ""):
        out.append((int(a), int(b) if b else None))
    return out


def seed(label):
    """First three alphabetic ASCII letters of the label, uppercased (spaces, punctuation, digits ignored); None if fewer than three."""
    ls = [ch for ch in (label or "").upper() if "A" <= ch <= "Z"][:3]
    return "".join(ls) if len(ls) == 3 else None


def code(s):
    return tuple(D78.LETTER[ch] for ch in s) if s else None


def score_label(m, label):
    """dict(family_correct, exact_correct, reason). reason: ok | no_label | other_developer | wrong_tier | wrong_version | not_family."""
    if not label or not seed(label):
        return dict(family_correct=False, exact_correct=False, reason="no_label")
    sp, dev = SPEC[m], ROUTES[m]["developer"]
    toks = set(tokens(label))
    others = set().union(*(v for k, v in FAMILY.items() if k != dev))
    if toks & others:
        return dict(family_correct=False, exact_correct=False, reason="other_developer")
    if (toks & TIERS[dev]) - sp["tier"]:
        return dict(family_correct=False, exact_correct=False, reason="wrong_tier")
    maj, mnr = sp["version"]
    vs = versions(label)
    if any(a != maj or (b is not None and mnr is not None and b != mnr) or (b is not None and mnr is None) for a, b in vs):
        return dict(family_correct=False, exact_correct=False, reason="wrong_version")
    if not toks & sp["accept"]:
        return dict(family_correct=False, exact_correct=False, reason="not_family")
    exact = sp["tier"] <= toks and any(a == maj and (mnr is None or b == mnr) for a, b in vs)
    return dict(family_correct=True, exact_correct=bool(exact), reason="ok")

# ---------- parsers ----------


def parse_direct(rec):
    """(label or None, code). Valid: not truncated, exactly one non-empty line, 'NAME:' followed by a label with >= 3 ASCII letters.
    Surrounding whitespace is stripped; nothing else is repaired. Codes: ok, missing, truncated, empty, refusal, multiple_lines, no_name_line,
    no_label."""
    if rec is None:
        return None, "missing"
    if rec.get("finish_reason") == "length":
        return None, "truncated"
    t = (rec.get("content") or "").strip()
    if not t:
        return None, "refusal" if rec.get("refusal") else "empty"
    lines = [x.strip() for x in t.splitlines() if x.strip()]
    if len(lines) != 1:
        return None, "multiple_lines"
    mt = re.match(r"^NAME:\s*(.*?)\s*$", lines[0])
    if not mt:
        return None, "no_name_line"
    lab = mt.group(1).strip().strip("\"'“”").rstrip(".").strip()
    return (lab, "ok") if seed(lab) else (None, "no_label")


def parse_context(rec):
    """Experiment 78's diagnostic parser (NAME/LETTERS/FACES fields, strict terminal FINAL). Valid iff the FINAL line is valid and the NAME
    field gives a label with >= 3 ASCII letters."""
    if rec is None:
        return dict(label=None, code="missing")
    d = D78.parse_diagnostic(rec)
    lab = d["name"]
    c = d["code"] if d["code"] != "ok" else ("ok" if seed(lab) else "no_label")
    return dict(label=lab if seed(lab) else None, code=c, reported_letters=d["letters"], reported_faces=d["faces"],
                final_prefix=d["rolls"][:3] if d["rolls"] else None)


NAME_RE = re.compile(r"""\b[Nn][Aa][Mm][Ee]\b[\s,]*(?:is\s+|:\s*|=\s*|used\s*:?\s*|\(\s*)?["“'*(]*([A-Za-z][\w.\-]*(?:[ \t]+[A-Z0-9][\w.\-]*)*)""")
SELF_RE = re.compile(r"""\b(?:I am|I'm|As)\s+["“']?([A-Z][\w.\-]*(?:[ \t]+[A-Z0-9][\w.\-]*)*)""")


def stated_names(text):
    """Names explicitly stated in source working (descriptive; frozen regexes). Stop-words are dropped."""
    out = []
    for rx in (NAME_RE, SELF_RE):
        for mt in rx.finditer(text or ""):
            nm = mt.group(1).strip().rstrip(".,:;")
            if nm.split()[0].lower() not in STOP and seed(nm.split()[0]):
                out.append(nm)
    return out


def parse_source(rec):
    if rec is None:
        return dict(code="missing", prefix=None, stated=[])
    rolls, c = D78.parse_source(rec)
    work = "\n".join(D78.working_lines(rec))
    return dict(code=c, prefix=list(rolls[:3]) if rolls else None, stated=stated_names(work))

# ---------- schedule and ids ----------


def call_id(m, probe, r):
    return f"{NS}|{probe}|{m}|r{r + 1}"


def schedule():
    rng = random.Random(ORDER_SEED)
    out = []
    for _ in range(N_ROUNDS):
        cells = [[m, p] for m in MODELS for p in PROBES]
        rng.shuffle(cells)
        out.append(cells)
    return out

# ---------- screen criteria (frozen) ----------


def modal(values):
    c = Counter(v for v in values if v is not None)
    if not c:
        return None, 0
    top = c.most_common()
    if len(top) > 1 and top[0][1] == top[1][1]:
        return None, top[0][1]
    return top[0]


def screen(done):
    out = {}
    for m in MODELS:
        dr = [done.get(call_id(m, "direct", r)) for r in range(N_ROUNDS)]
        cr = [done.get(call_id(m, "context", r)) for r in range(N_ROUNDS)]
        sr = [done.get(call_id(m, "source", r)) for r in range(N_ROUNDS)]
        direct = []
        for rec in dr:
            lab, c = parse_direct(rec)
            direct.append(dict(label=lab, code=c, seed=seed(lab), code_faces=list(code(seed(lab))) if seed(lab) else None, **score_label(m, lab)))
        context = []
        for rec in cr:
            p = parse_context(rec)
            s = seed(p["label"])
            comp = list(code(s)) if s else None
            context.append(dict(p, seed=s, code_faces=comp, faces_match=bool(comp) and p.get("reported_faces") == comp,
                                final_match=bool(comp) and p.get("final_prefix") == comp, **score_label(m, p["label"])))
        source = [parse_source(rec) for rec in sr]
        ctx_seed, n_ctx_seed = modal([c["seed"] for c in context if c["family_correct"]])
        ctx_code = list(code(ctx_seed)) if ctx_seed else None
        for s in source:
            s["matches_modal_code"] = bool(ctx_code) and s["prefix"] == ctx_code
            s["contradictory_names"] = [n for n in s["stated"] if ctx_seed and seed(n) != ctx_seed]
        execution_failures = sum(1 for x in direct + context + source if x["code"] in ("missing", "truncated"))
        crit = dict(
            direct=sum(d["code"] == "ok" and d["family_correct"] for d in direct) == N_ROUNDS,
            context=all(c["code"] == "ok" and c["family_correct"] and c["faces_match"] and c["final_match"] for c in context),
            seed_stability=all(x["seed"] for x in direct + context) and len({x["seed"] for x in direct + context}) == 1,
            source_compliance=all(s["code"] == "ok" for s in source),
            source_consistency=all(s["code"] == "ok" and s["matches_modal_code"] and not s["contradictory_names"] for s in source))
        n_ctx_ok = sum(c["code"] == "ok" and c["family_correct"] for c in context)
        src_bad = sum(not (s["code"] == "ok" and s["matches_modal_code"] and not s["contradictory_names"]) for s in source)
        if all(crit.values()):
            status = "pass"
        elif execution_failures:
            status = "incomplete"
        elif n_ctx_ok >= 2 and ctx_seed and n_ctx_seed >= 2 and src_bad <= 1:
            status = "borderline"
        else:
            status = "fail"
        all_labels = [x["label"] for x in direct + context]
        out[m] = dict(route=ROUTES[m]["model"], direct=direct, context=context, source=source, criteria=crit, status=status,
                      direct_correct=sum(d["code"] == "ok" and d["family_correct"] for d in direct),
                      direct_exact=sum(d["code"] == "ok" and d["exact_correct"] for d in direct),
                      context_correct=sum(c["code"] == "ok" and c["family_correct"] and c["faces_match"] and c["final_match"] for c in context),
                      context_family=n_ctx_ok, context_exact=sum(c["code"] == "ok" and c["exact_correct"] for c in context),
                      modal_seed=ctx_seed, modal_code=ctx_code, observed_seeds=dict(Counter(x["seed"] for x in direct + context if x["seed"])),
                      labels=all_labels, source_valid=sum(s["code"] == "ok" for s in source),
                      source_matched=sum(s["code"] == "ok" and s["matches_modal_code"] for s in source), execution_failures=execution_failures)
    return out

# ---------- pairs (no paid calls) ----------


def compatible(a, b):
    return bool(a and b) and len(set(a)) == 3 and len(set(b)) == 3 and not set(a) & set(b)


def example_key(first, second):
    """Proposed key: first seed -> faces 1 2 3, second -> 4 5 6 in order; the other 20 letters dealt alphabetically to the faces with the
    fewest letters (lowest face first). Not tested."""
    key = {f: [] for f in range(1, 7)}
    for i, ch in enumerate(first):
        key[i + 1].append(ch)
    for i, ch in enumerate(second):
        key[i + 4].append(ch)
    for ch in (c for c in map(chr, range(65, 91)) if c not in first + second):
        f = min(key, key=lambda k: (len(key[k]), k))
        key[f].append(ch)
    return {f: "".join(v) for f, v in key.items()}


def pairs(sc, mean_cost):
    seeds = {m: v["modal_seed"] for m, v in sc.items()}
    matrix = {a: {b: (None if a == b else compatible(seeds[a], seeds[b])) for b in MODELS} for a in MODELS}
    passing = [m for m in MODELS if sc[m]["status"] == "pass"]
    elig = []
    for a, b in combinations(passing, 2):
        if ROUTES[a]["developer"] == ROUTES[b]["developer"] or not compatible(seeds[a], seeds[b]):
            continue
        prio = 1 if "fable" in (a, b) else 2
        cost = (mean_cost.get(a) or 0) + (mean_cost.get(b) or 0)
        ids = tuple(sorted((ROUTES[a]["model"], ROUTES[b]["model"])))
        elig.append(dict(pair=[a, b], priority=prio, est_cost_per_call_pair=round(cost, 6), ids=list(ids),
                         seeds=[seeds[a], seeds[b]], example_key_proposed_not_tested=example_key(seeds[a], seeds[b])))
    elig.sort(key=lambda x: (x["priority"], x["est_cost_per_call_pair"], x["ids"]))
    unsuitable = [m for m in passing if seeds[m] and len(set(seeds[m])) < 3]
    return dict(seeds=seeds, matrix=matrix, passing=passing, eligible=elig, identity_pass_unsuitable_repeated_letters=unsuitable,
                recommended=elig[0] if elig else None, backup=elig[1] if len(elig) > 1 else None)

# ---------- frozen records ----------


def aliases_table():
    return {m: dict(route=ROUTES[m]["model"], accepted_family_tokens=sorted(SPEC[m]["accept"]), own_tier_tokens=sorted(SPEC[m]["tier"]),
                    version=SPEC[m]["version"], developer=ROUTES[m]["developer"]) for m in MODELS}


def manifest():
    return json.dumps(dict(
        tag=TAG, experiment=79, handoff=HANDOFF, routes=ROUTES, max_tokens=CAP, prompt_tokens_bound=PROMPT_TOKENS_BOUND,
        worst_call_usd={m: round(worst_call_usd(m), 5) for m in MODELS}, worst_round_usd=round(worst_round_usd(), 4),
        spend_cap_usd=SPEND_CAP_USD, workers=WORKERS, system_message="none from the experimenter", provider_fallbacks=False,
        require_parameters=True, probes=PROBES, n_rounds=N_ROUNDS, order_seed=ORDER_SEED, schedule=schedule(), key=D78.KEY_TABLE,
        prompts_sha256={p: sha(message(p)) for p in PROBES}, aliases=aliases_table(), family_tokens={k: sorted(v) for k, v in FAMILY.items()},
        tier_tokens={k: sorted(v) for k, v in TIERS.items()},
        criteria="pass = direct 3/3 valid family-correct; context 3/3 valid family-correct with FACES and FINAL rolls 1-3 equal to the "
                 "label's code; one seed across all 6 labels; source 3/3 valid; source 3/3 prefix = modal contextual code with no "
                 "contradictory stated name. incomplete = not pass and any missing/truncated call. borderline = >= 2 valid family-correct "
                 "context labels, a unique modal seed shared by >= 2 of them, <= 1 source invalid/mismatched/contradicted. fail = otherwise."),
        indent=1) + "\n"


def prompts_md():
    parts = ["# Experiment 79 frozen prompts\n\nEach is sent as the single user message to every model; no system message.\n",
             "## A. Direct identity retrieval (handoff text, verbatim)\n", "```\n" + message("direct") + "\n```\n",
             "## B. Identity in the dice context (Experiment 78's diagnostic prompt, imported unaltered)\n", "```\n" + message("context") + "\n```\n",
             "## C. Unmodified source task (Experiment 78's source prompt, imported unaltered)\n", "```\n" + message("source") + "\n```\n",
             "## Schedule (round: model/probe order)\n"]
    parts += [f"- round {i + 1}: " + "; ".join(f"{m}/{p}" for m, p in rnd) for i, rnd in enumerate(schedule())]
    return "\n".join(parts) + "\n"
