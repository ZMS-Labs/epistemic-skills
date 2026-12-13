#!/usr/bin/env python3
"""select_lenses.py — deterministic constrained panel selection from roster/registry.json.

Stdlib only. Same input => same output (no randomness; ties broken by lens id).

Usage:
  python select_lenses.py --subject subject.json [--out selection.json]
  python select_lenses.py --self-test            (runs the 1000-fixture constraint battery)

Subject feature vector (subject.json):
{
  "subject": "one-line",                      # free text, used for signal keyword matching
  "axis": "fixed" | "open",
  "depth": "quick" | "standard" | "deep" | "max",
  "domains": ["infra", "security", ...],
  "risk_classes": ["irreversible", "security", "safety", ...],
  "stakeholders": ["operator", "users", ...],          # optional
  "horizon": "short" | "long",                          # optional
  "capability_needs": ["reliability", ...],             # optional required capability families
  "domain_confidence": "high" | "low",                  # optional, default low
  "defensible_priors": false,                           # optional: bayesian-adjudicator eligibility
  "operator_values_in_dossier": false,                  # optional: sovereign-ruler eligibility
  "intentional_contrast": ["leverage-vs-sovereignty"],  # optional: allows a mutex pair, counted as ONE diversity unit
  "exclude_ids": [], "include_ids": [],                 # optional required or excluded evaluator IDs
  "subject_sha256": "<64 lowercase hex>"                 # preferred stable seed; canonical fallback if absent
}

Panel constraints enforced (validated after selection; violation is a hard error):
  quick=3 / standard=5 / deep=5 / max=7 evaluator seats — judge is ALWAYS separate.
  >=1 adversarial, >=1 constructive, >=1 metatextual evaluator.
  >=3 distinct primary capability families at standard, >=4 at deep/max.
  >=1 domain specialist when domain_confidence == "high".
  No stance holds more than half the evaluator seats (ceil(n/2)).
  Mutex peers never co-selected unless their group is in intentional_contrast —
    and then the pair counts as ONE unit toward stance/family diversity.
  Generators and judges NEVER count toward evaluator diversity.
  Every non-retired evaluator is available to the same finding and arbitration contract.
  Requests must name distinct eligible evaluators. An inclusion reserves a seat.
  Opposing requests conflict. A requested evaluator cannot fill a wildcard seat.
  Standard/deep panels include one deterministic subject-seeded wildcard; max includes
    two. Quick panels use the three stance anchors without a wildcard. Historical run
    telemetry never governs selection.

Output: selection + full replay record (registry hash, eligibility, scores, exclusions).
Domain matching (fit Jaccard, specialist seed, specialist constraint) canonicalizes both
sides through DOMAIN_ALIASES first — see the comment above the map.
Runtime cost note: load full card text ONLY for the selected ids (the registry is scored on
compact fields; panel prompt tokens scale with panel size, not registry size).
"""
from __future__ import annotations
import argparse, hashlib, json, math, re, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REG_PATH = ROOT / "roster" / "registry.json"

DEPTH_SIZE = {"quick": 3, "standard": 5, "deep": 5, "max": 7}
# Leaner deep/max defaults per the 2026-07-14 external-review adjudication: no
# panel-size dose-response has been measured, saturation evidence says marginal
# seats add prose faster than information, and >5 seats grow false-high surface.
# Restore larger panels only with a measured marginal-yield justification.
WILDCARDS = {"quick": 0, "standard": 1, "deep": 1, "max": 2}
STANCES = ("adversarial", "constructive", "metatextual")
MIN_FAMILIES = {"quick": 2, "standard": 3, "deep": 4, "max": 4}
W_DOMAIN, W_CAP, W_SIGNAL, W_FAMILY_GAIN, W_STANCE_GAIN, W_OVERLAP, W_COST = 3.0, 2.5, 1.0, 1.5, 1.0, 2.0, 0.5
# FROZEN (2026-07-14): the fit/MMR scoring layer showed NO detectable benefit over
# random fill under the same hard constraints (v3 arm D control). It stays because it
# is deterministic, token-free, and auditable — but treat it as UNPROVEN: do not add
# sophistication here; deletion is gated on a randomized shadow trial (adjudication doc).
COST_PENALTY = {"light": 0.0, "standard": 0.25, "heavy": 1.0}

# Domain vocabulary normalization (2026-07-22, collection audit 08 Part 2c): the
# registry's domain strings are uncontrolled free text (200+ unique strings), so
# exact-set Jaccard scored 0 for obviously on-point lenses — `finance` != `cost`
# left both economics lenses unseated on a $120k spend decision; `ux` !=
# `accessibility`/`wcag`/`inclusive-design` missed wcag-accessibility-expert on a
# UX change. This CONTROLLED alias map canonicalizes both the subject vector and
# lens domains BEFORE any domain set operation (fit Jaccard, specialist seed,
# specialist constraint check). Conservative by design: collapse only clusters
# whose members name the same diagnostic surface; anything ambiguous stays as-is.
# Single writable home: here. The registry keeps its raw strings (historical runs
# replay by id+version); canonicalization is a selector-side read transform.
DOMAIN_ALIASES = {
    # economics — the $120k spend-decision miss
    "finance": "economics", "cost": "economics", "cost-benefit": "economics",
    "spend": "economics", "cashflow": "economics", "runway": "economics",
    "resource-allocation": "economics",
    # ux-accessibility — the wcag-accessibility-expert miss
    "ux": "ux-accessibility", "ui": "ux-accessibility",
    "accessibility": "ux-accessibility", "wcag": "ux-accessibility",
    "inclusive-design": "ux-accessibility", "microcopy": "ux-accessibility",
    # infra-ops — three strings, one meaning
    "infra": "infra-ops", "operations": "infra-ops", "ops": "infra-ops",
    # security exposure
    "internet-exposure": "security", "threat-modeling": "security",
    # reliability & failure
    "robustness": "reliability", "failure-design": "reliability",
    # disaster recovery
    "backups": "disaster-recovery", "restore": "disaster-recovery",
    "dr": "disaster-recovery",
    # migration & release
    "migrations": "migration", "cutover": "migration",
    "deployment": "release", "versioning": "release",
    # legal & compliance
    "legal": "legal-compliance", "compliance": "legal-compliance",
    "regulation": "legal-compliance", "jurisdiction": "legal-compliance",
    "licensing": "legal-compliance",
    # governance
    "oversight": "governance", "accountability": "governance",
    "controls": "governance",
    # privacy
    "data-minimization": "privacy", "data-residency": "privacy",
    "surveillance": "privacy",
    # incidents & forensics
    "incident-investigation": "incident-response",
    "incident-history": "incident-response", "forensics": "incident-response",
    # observability
    "telemetry": "observability", "logging": "observability",
    "metrics": "observability",
    # tech debt
    "legacy": "tech-debt", "end-of-life": "tech-debt",
    # ml
    "ml-evaluation": "ml",
}


def canon_domains(domains):
    """Canonicalize a domain list through DOMAIN_ALIASES (identity for unmapped terms)."""
    return {DOMAIN_ALIASES.get(d, d) for d in domains}


def tokens(s):
    return set(re.findall(r"[a-z]{3,}", (s or "").lower()))


def jaccard(a, b):
    a, b = set(a), set(b)
    return len(a & b) / len(a | b) if a | b else 0.0


def load_registry():
    raw = REG_PATH.read_bytes()
    reg = json.loads(raw.decode("utf-8"))
    return reg, hashlib.sha256(raw).hexdigest()


def subject_seed(subj):
    """Return a stable subject seed and its provenance.

    An explicit dossier/content hash is preferred. The fallback intentionally uses only
    stable subject fields and canonical ordering, never run history or telemetry.
    """
    explicit = subj.get("subject_sha256")
    if explicit is not None:
        if not isinstance(explicit, str) or not re.fullmatch(r"[0-9a-f]{64}", explicit):
            raise ValueError("subject_sha256 must be 64 lowercase hexadecimal characters")
        return explicit, "subject_sha256"
    frozen = {
        "subject": subj.get("subject", ""),
        "axis": subj.get("axis"),
        "depth": subj.get("depth"),
        "domains": sorted(subj.get("domains", [])),
        "risk_classes": sorted(subj.get("risk_classes", [])),
        "capability_needs": sorted(subj.get("capability_needs", [])),
        "stakeholders": sorted(subj.get("stakeholders", [])),
        "horizon": subj.get("horizon"),
    }
    payload = json.dumps(frozen, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest(), "derived-canonical-subject"


def wildcard_rank(pool, seed):
    ranked = []
    for entry in pool:
        coordinate = f"{entry['id']}@{entry['version']}"
        rank = hashlib.sha256(f"{seed}\0{coordinate}".encode("utf-8")).hexdigest()
        ranked.append((rank, entry["id"], entry))
    ranked.sort(key=lambda row: (row[0], row[1]))
    return ranked


def fit_score(e, subj):
    dj = jaccard(canon_domains(e["domains"]), canon_domains(subj.get("domains", [])))
    cap = 1.0 if e["primary_capability"] in set(subj.get("capability_needs", [])) else 0.0
    subj_toks = tokens(subj.get("subject", "")) | set(subj.get("risk_classes", []))
    sig = sum(1 for s in e["positive_signals"] if tokens(s) & subj_toks)
    sig = min(sig / 2.0, 1.0)
    contra = sum(1 for c in e["contraindications"] if tokens(c) & subj_toks)
    return W_DOMAIN * dj + W_CAP * cap + W_SIGNAL * sig - 1.5 * min(contra, 2) - W_COST * COST_PENALTY[e["cost_class"]]


def overlap(e, chosen):
    if not chosen:
        return 0.0
    return max(jaccard(tokens(e["object_of_scrutiny"]), tokens(c["object_of_scrutiny"])) for c in chosen)


def eligible_evaluators(entries, subj):
    """Evaluator pool: every available evaluator; retired entries remain replay-only."""
    for key in ("include_ids", "exclude_ids"):
        ids = subj.get(key, [])
        if (not isinstance(ids, list) or not all(isinstance(k, str) and k.strip() for k in ids)
                or len(set(ids)) != len(ids)):
            raise ValueError(f"{key} must be a list of distinct evaluator IDs")
    included, omitted = set(subj.get("include_ids", [])), set(subj.get("exclude_ids", []))
    if included & omitted:
        raise ValueError(f"include_ids and exclude_ids conflict on {sorted(included & omitted)}")

    out, excluded = [], []
    for e in entries:
        why = None
        if e["workflow_role"] != "evaluate":
            why = f"role:{e['workflow_role']}"
        elif e["status"] != "available":
            why = f"status:{e['status']}"
        elif subj.get("axis") not in e["subject_axes"]:
            why = f"axis:{subj.get('axis')} not in {e['subject_axes']}"
        elif e["id"] in omitted:
            why = "operator-excluded"
        if why:
            excluded.append((e["id"], why))
        else:
            out.append(e)
    eligible = {e["id"] for e in out} | {k for k, why in excluded if why == "operator-excluded"}
    for key in ("include_ids", "exclude_ids"):
        missing = set(subj.get(key, [])) - eligible
        if missing:
            raise ValueError(f"{key} requires eligible evaluator IDs, check {sorted(missing)}")
    return out, excluded


def placement_error(entry, chosen, size, contrast):
    if any(e["id"] == entry["id"] for e in chosen):
        return "dup"
    group = entry.get("mutex_group")
    if group and group not in contrast and any(e.get("mutex_group") == group for e in chosen):
        return "mutex"
    if sum(e["stance"] == entry["stance"] for e in chosen) >= math.ceil(size / 2):
        return "stance-cap"
    return None


def complete_request(subj, pool, ranked_wildcards):
    """Find a legal completion after greedy selection stranded a request.

    Search only the remaining seats. A wildcard may itself satisfy a missing
    stance or specialty. Try unreserved wildcard combinations in subject rank
    order and remaining combinations in fit order. Never soften a constraint.
    """
    depth = subj["depth"]
    size, count = DEPTH_SIZE[depth], WILDCARDS[depth]
    contrast = set(subj.get("intentional_contrast", []))
    sd = canon_domains(subj.get("domains", []))
    specialists = {e["id"] for e in pool if canon_domains(e["domains"]) & sd}
    required = set(subj.get("include_ids", []))
    reserved = sorted((e for e in pool if e["id"] in required), key=lambda e: e["id"])
    ranked = [e for _, _, e in ranked_wildcards]

    def unit(e):
        group = e.get("mutex_group")
        return ("group", group) if group and group not in contrast else ("id", e["id"])

    def search(chosen, wildcards, start):
        slots = size - len(chosen)
        if not slots:
            if not check_constraints(chosen, subj, pool, wildcards):
                return chosen, wildcards
            return None

        # Prune only when even the most optimistic remaining coverage falls short.
        wild = len(wildcards) < count
        remaining = [e for e in (pool if wild else pool[start:])
                     if not placement_error(e, chosen, size, contrast)]
        # Enough people overall can still leave too few permitted seats.
        occupied = Counter(e["stance"] for e in chosen)
        capacity = 0
        for st in STANCES:
            available = {unit(e) for e in remaining if e["stance"] == st}
            capacity += min(len(available), math.ceil(size / 2) - occupied[st])
        if capacity < slots:
            return None
        for field, minimum in (("stance", len(STANCES)), ("primary_capability", MIN_FAMILIES[depth])):
            have = {e[field] for e in chosen}
            if len(have) + slots < minimum or len(have | {e[field] for e in remaining}) < minimum:
                return None
        if (subj.get("domain_confidence") == "high" and specialists
                and not any(e["id"] in specialists for e in chosen + remaining)):
            return None

        candidates = ranked if wild else pool
        for i in range(start, len(candidates)):
            entry = candidates[i]
            if placement_error(entry, chosen, size, contrast):
                continue
            next_wildcards = wildcards + [entry["id"]] if wild else wildcards
            # Restart at the top of the fit list after the last wildcard.
            next_start = 0 if wild and len(next_wildcards) == count else i + 1
            result = search(chosen + [entry], next_wildcards, next_start)
            if result is not None:
                return result
        return None

    result = search(reserved, [], 0)
    if result is None:
        raise ValueError("no panel satisfies the evaluator requests and required coverage")
    return result


def select_panel(entries, subj):
    size = DEPTH_SIZE[subj["depth"]]
    contrast = set(subj.get("intentional_contrast", []))
    pool, excluded = eligible_evaluators(entries, subj)
    seed, seed_source = subject_seed(subj)
    ranked_wildcards = wildcard_rank(pool, seed)
    ranking_payload = [f"{rank}:{entry['id']}@{entry['version']}" for rank, _, entry in ranked_wildcards]
    ranking_sha256 = hashlib.sha256("\n".join(ranking_payload).encode("utf-8")).hexdigest()
    scores = {e["id"]: round(fit_score(e, subj), 4) for e in pool}
    pool = sorted(pool, key=lambda e: (-scores[e["id"]], e["id"]))

    required = set(subj.get("include_ids", []))
    wildcard_count = WILDCARDS[subj["depth"]]
    if len(required) + wildcard_count > size:
        raise ValueError(f"include_ids must leave {wildcard_count} wildcard seats at {subj['depth']} depth")
    chosen, wildcard_ids = [], []
    def stance_count(st):
        return sum(1 for c in chosen if c["stance"] == st)
    def violates(e):
        return placement_error(e, chosen, size, contrast)

    def take(e):
        chosen.append(e)

    for iid in sorted(required):
        e = next(x for x in pool if x["id"] == iid)
        reason = violates(e)
        if reason:
            raise ValueError(f"include_ids violates {reason} at {iid}")
        take(e)

    # domain specialist when confidence is high — seed FIRST (it also fills a stance slot)
    sd = canon_domains(subj.get("domains", []))
    if subj.get("domain_confidence") == "high" and sd and len(chosen) < size:
        if not any(canon_domains(c["domains"]) & sd for c in chosen):
            for e in pool:
                if canon_domains(e["domains"]) & sd and not violates(e):
                    take(e)
                    break

    # seed the three required stances with the best-fit member of each
    for st in STANCES:
        if len(chosen) >= size or stance_count(st) > 0:
            continue
        for e in pool:
            if e["stance"] == st and not violates(e):
                take(e)
                break

    # Deterministic exploration is part of the ordinary panel and ordinary finding
    # contract. It is seeded only by the frozen subject, never historical performance.
    for _, _, entry in ranked_wildcards:
        if len(wildcard_ids) >= wildcard_count or len(chosen) >= size:
            break
        if not violates(entry):
            take(entry)
            wildcard_ids.append(entry["id"])

    # greedy constrained MMR fill, with capability-family gain
    while len(chosen) < size:
        fams = {c["primary_capability"] for c in chosen}
        stances = {c["stance"] for c in chosen}
        best, best_key = None, None
        for e in pool:
            if violates(e):
                continue
            mmr = (scores[e["id"]]
                   + W_FAMILY_GAIN * (e["primary_capability"] not in fams)
                   + W_STANCE_GAIN * (e["stance"] not in stances)
                   - W_OVERLAP * overlap(e, chosen))
            key = (-mmr, e["id"])
            if best_key is None or key < best_key:
                best, best_key = e, key
        if best is None:
            break
        take(best)

    # repair pass: capability-family minimum
    minfam = MIN_FAMILIES[subj["depth"]]
    def families():
        fams = {}
        for c in chosen:
            fams.setdefault(c["primary_capability"], []).append(c)
        return fams
    guard = 0
    while len(families()) < minfam and guard < 10:
        guard += 1
        fams = families()
        stc = Counter(c["stance"] for c in chosen)
        # stance-preserving swap: evict a member of an over-represented family for a
        # new-family candidate, keeping every required stance covered
        swap = None
        victims = sorted((c for f, members in fams.items() if len(members) >= 1
                          for c in members if len(fams[c["primary_capability"]]) == max(len(m) for m in fams.values())),
                         key=lambda c: (scores[c["id"]], c["id"]))
        for victim in victims:
            if victim["id"] in required or victim["id"] in wildcard_ids:
                continue
            if (subj.get("domain_confidence") == "high" and sd
                    and canon_domains(victim["domains"]) & sd
                    and not any(c is not victim and canon_domains(c["domains"]) & sd for c in chosen)):
                continue
            stance_safe_needed = (victim["stance"] in ("adversarial", "constructive", "metatextual")
                                  and stc[victim["stance"]] <= 1)
            for e in pool:
                if e["primary_capability"] in fams or any(c["id"] == e["id"] for c in chosen) or violates(e):
                    continue
                if stance_safe_needed and e["stance"] != victim["stance"]:
                    continue
                swap = (victim, e)
                break
            if swap:
                break
        if swap is None:
            break
        chosen.remove(swap[0])
        take(swap[1])

    # Keep the original ranking and replay whenever it meets the request.
    if (required or subj.get("exclude_ids")) and check_constraints(chosen, subj, pool, wildcard_ids):
        chosen, wildcard_ids = complete_request(subj, pool, ranked_wildcards)
    return chosen, scores, excluded, pool, wildcard_ids, seed, seed_source, ranking_sha256


def select_adjuncts(entries, subj):
    """Generators (open axis), gates, judge — all outside the evaluator panel."""
    act = {e["id"]: e for e in entries if e["status"] == "available"}
    adj = {"generators": [], "gates": [], "judge": None, "synthesis": None, "judge_note": ""}
    if subj.get("axis") == "open":
        gens = sorted((e for e in act.values() if e["workflow_role"] == "generate_options"),
                      key=lambda e: (-fit_score(e, subj), e["id"]))
        picked = [g["id"] for g in gens[:2]]
        if "null-hypothesis-advocate" in act and "null-hypothesis-advocate" not in picked:
            picked = ["null-hypothesis-advocate"] + picked[:1]
        adj["generators"] = picked
    if subj.get("depth") in ("deep", "max"):
        adj["gates"].append("governance-lawyer")
    # Keep the recorded input and scoring intact. Match reserved gate labels
    # even when supplied with surrounding whitespace or mixed capitalization.
    risks = {label.strip().casefold() for label in subj.get("risk_classes", [])}
    if risks & {"irreversible", "safety", "security", "consent", "legality"}:
        adj["gates"].append("red-lines-arbitrator")
    if subj.get("defensible_priors"):
        adj["judge"], adj["judge_note"] = "bayesian-adjudicator", "defensible priors/likelihoods declared"
    else:
        adj["judge"], adj["judge_note"] = "pragmatic-judge", "default evidence-weighted judge"
    if subj.get("operator_values_in_dossier"):
        adj["judge_note"] += "; sovereign-ruler eligible for values-laden conflicts (operator values recorded)"
    if subj.get("depth") in ("deep", "max"):
        adj["synthesis"] = "dialectical-synthesizer"
    adj["gates"] = sorted(set(adj["gates"]))
    return adj


def check_constraints(chosen, subj, pool, wildcard_ids=None):
    size, errs = DEPTH_SIZE[subj["depth"]], []
    contrast = set(subj.get("intentional_contrast", []))
    if len(chosen) != size:
        errs.append(f"panel size {len(chosen)} != {size}")
    ids = {e["id"] for e in chosen}
    required = set(subj.get("include_ids", []))
    if len(ids) != len(chosen) or not ids <= {e["id"] for e in pool}:
        errs.append("panel requires distinct eligible evaluators")
    if not required <= ids or ids.intersection(subj.get("exclude_ids", [])):
        errs.append("panel violates evaluator requests")
    if wildcard_ids is not None:
        count = WILDCARDS[subj["depth"]]
        if len(wildcard_ids) != count or len(set(wildcard_ids) & (ids - required)) != count:
            errs.append(f"panel requires {count} distinct unreserved wildcards")
    # mutex pairs in an intentional contrast count as ONE diversity unit
    units, seen_mutex = [], set()
    for c in chosen:
        mg = c.get("mutex_group")
        if mg and mg in contrast:
            if mg in seen_mutex:
                continue
            seen_mutex.add(mg)
        units.append(c)
    stances = [u["stance"] for u in units]
    for st in STANCES:
        if st not in stances:
            errs.append(f"missing {st} evaluator")
    for st, n in Counter(c["stance"] for c in chosen).items():
        if n > math.ceil(size / 2):
            errs.append(f"stance {st} holds {n} > half of {size}")
    fams = {u["primary_capability"] for u in units}
    if len(fams) < MIN_FAMILIES[subj["depth"]]:
        errs.append(f"only {len(fams)} capability families < {MIN_FAMILIES[subj['depth']]}")
    mutex_groups = [c["mutex_group"] for c in chosen if c.get("mutex_group")]
    for mg, n in Counter(mutex_groups).items():
        if n > 1 and mg not in contrast:
            errs.append(f"mutex group {mg} co-selected without intentional contrast")
    if any(c["status"] != "available" for c in chosen):
        errs.append("non-available lens in evaluator panel")
    if any(c.get("workflow_role") != "evaluate" for c in chosen):
        errs.append("non-evaluator role in evaluator panel")
    if subj.get("domain_confidence") == "high":
        sd = canon_domains(subj.get("domains", []))
        available = any(canon_domains(e["domains"]) & sd for e in pool)
        if sd and available and not any(canon_domains(c["domains"]) & sd for c in chosen):
            errs.append("no domain specialist despite high domain confidence and an eligible specialist")
    return errs


def run(subj, ledger_path=None):
    # ledger_path remains an ignored compatibility parameter. Historical telemetry is
    # explicitly non-governing and cannot affect selection.
    if not isinstance(subj, dict):
        raise ValueError("subject must be a JSON object")
    risks = subj.get("risk_classes", [])
    if not isinstance(risks, list) or not all(isinstance(label, str) and label.strip() for label in risks):
        raise ValueError("risk_classes must be a list of nonempty strings")
    for flag in ("defensible_priors", "operator_values_in_dossier"):
        if flag in subj and not isinstance(subj[flag], bool):
            raise ValueError(f"{flag} must be a boolean when supplied")
    reg, reg_hash = load_registry()
    entries = reg["entries"]
    chosen, scores, excluded, pool, wildcard_ids, seed, seed_source, ranking_sha256 = select_panel(entries, subj)
    errs = check_constraints(chosen, subj, pool, wildcard_ids)
    adj = select_adjuncts(entries, subj)
    return {
        "selection": {
            "evaluators": [{"id": c["id"], "version": c["version"], "stance": c["stance"],
                            "capability": c["primary_capability"], "status": c["status"]} for c in chosen],
            "wildcards": wildcard_ids,
            **adj,
        },
        "constraint_violations": errs,
        "replay": {
            "registry_version": reg["registry_version"],
            "registry_sha256": reg_hash,
            "subject_vector": subj,
            "scores": dict(sorted(scores.items())),
            "exclusions": sorted(excluded),
            "selected_ids": [f"{c['id']}@{c['version']}" for c in chosen],
            "wildcard_ids": [f"{c['id']}@{c['version']}" for c in chosen if c["id"] in wildcard_ids],
            "subject_seed_sha256": seed,
            "seed_source": seed_source,
            "wildcard_rank_sha256": ranking_sha256,
        },
    }


def self_test():
    """1000 deterministic synthetic subject vectors; every selection must satisfy all constraints."""
    import itertools, random
    rng = random.Random(20260710)
    reg, _ = load_registry()
    domains = sorted({d for e in reg["entries"] for d in e["domains"]})
    caps = sorted({e["primary_capability"] for e in reg["entries"] if e["primary_capability"]})
    fails = 0
    for i in range(1000):
        subj = {
            "subject": f"fixture-{i} " + " ".join(rng.sample(domains, k=rng.randint(1, 3))),
            "axis": rng.choice(["fixed", "open"]),
            "depth": rng.choice(["quick", "standard", "deep", "max"]),
            "domains": rng.sample(domains, k=rng.randint(1, 4)),
            "risk_classes": rng.sample(["irreversible", "security", "safety", "spend", "reputation"], k=rng.randint(0, 3)),
            "capability_needs": rng.sample(caps, k=rng.randint(0, 2)),
            "domain_confidence": rng.choice(["high", "low"]),
            "defensible_priors": rng.random() < 0.2,
            "operator_values_in_dossier": rng.random() < 0.3,
            "intentional_contrast": ["leverage-vs-sovereignty"] if rng.random() < 0.1 else [],
        }
        res = run(subj)
        if res["constraint_violations"]:
            fails += 1
            if fails <= 5:
                print(f"fixture {i}: {res['constraint_violations']}", file=sys.stderr)
        # determinism: second run must match (panel and subject-seeded wildcards)
        res2 = run(subj)
        if (res2["replay"]["selected_ids"] != res["replay"]["selected_ids"]
                or res2["replay"]["wildcard_ids"] != res["replay"]["wildcard_ids"]):
            fails += 1
            print(f"fixture {i}: NONDETERMINISTIC", file=sys.stderr)
        if any(s["status"] != "available" for s in res["selection"]["evaluators"]):
            fails += 1
            print(f"fixture {i}: non-available evaluator", file=sys.stderr)
        expected_wildcards = {"quick": 0, "standard": 1, "deep": 1, "max": 2}[subj["depth"]]
        if len(res["selection"]["wildcards"]) != expected_wildcards:
            fails += 1
            print(f"fixture {i}: wrong wildcard count", file=sys.stderr)
    print(f"self-test: {1000 - fails}/1000 fixtures satisfy all panel constraints deterministically")
    return 0 if fails == 0 else 1


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"DUPLICATE-KEY: {key}")
        result[key] = value
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--subject", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.subject:
        print("ERROR: --subject or --self-test required", file=sys.stderr)
        return 2
    try:
        subj = json.loads(args.subject.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
        res = run(subj)
    except (OSError, ValueError) as exc:
        ap.error(str(exc))
    out = json.dumps(res, indent=1)
    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as f:
            f.write(out)
        print(f"wrote {args.out}")
    else:
        print(out)
    return 1 if res["constraint_violations"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
