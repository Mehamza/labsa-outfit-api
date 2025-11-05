import numpy as np
from itertools import combinations
from app.rules import BODY_SHAPE_RULES, COLOR_PALETTES, OCCASION_TAGS, WEIGHTS

def cosine(a, b):
    a = np.array(a)
    b = np.array(b)
    denom = (np.linalg.norm(a) * np.linalg.norm(b) + 1e-10)
    return float(np.dot(a, b) / denom)

def compatibility_score(outfit):
    vecs = [np.array(i["embedding"]) for i in outfit if i.get("embedding") is not None]
    if len(vecs) < 2:
        return 0.5
    sims = []
    for a, b in combinations(vecs, 2):
        sims.append(cosine(a, b))
    return float(np.mean(sims))

def profile_fit_score(outfit, profile):
    shape = profile.get("body_shape")
    score = 0.0
    if shape and shape in BODY_SHAPE_RULES:
        recs = BODY_SHAPE_RULES[shape].get("recommend", [])
        matches = 0
        total = 0
        for it in outfit:
            total += 1
            tags = []
            if it.get("tags"):
                tags += it.get("tags")
            if it.get("subtype") and isinstance(it.get("subtype"), str):
                tags.append(it.get("subtype"))
            tags = [t.lower() for t in tags]
            if any(r.lower() in tags for r in recs):
                matches += 1
        score = matches / (total + 1e-10)
    else:
        score = 0.5
    return float(score)

def occasion_score(outfit, profile):
    occ = profile.get("occasion")
    if not occ:
        return 0.5
    occ = occ.lower()
    tags = []
    for it in outfit:
        tags += [t.lower() for t in it.get("tags", [])]
    desired = OCCASION_TAGS.get(occ, [])
    if not desired:
        return 0.5
    match = sum(1 for t in tags if t in desired)
    return float(match / (len(outfit) + 1e-10))

def penalty_score(outfit, profile):
    colors = [c for it in outfit for c in it.get("color", [])]
    patterns = [p for it in outfit for p in it.get("patterns", []) if p]
    penalty = 0.0
    if len(set(colors)) >= 3:
        penalty += 0.2
    if len(patterns) > 1:
        penalty += 0.15
    return float(min(1.0, penalty))

def personalization_score(outfit, profile, user_prefs=None):
    return 0.5

def score_outfit(outfit, profile, user_prefs=None):
    comp = compatibility_score(outfit)
    prof = profile_fit_score(outfit, profile)
    occ = occasion_score(outfit, profile)
    pers = personalization_score(outfit, profile, user_prefs)
    pen = penalty_score(outfit, profile)
    w = WEIGHTS
    score = w["compatibility"] * comp + w["profile_fit"] * prof + w["occasion"] * occ + w["personalization"] * pers - w["penalty"] * pen
    return max(0.0, min(1.0, score))

def generate_candidates(items, required_slots=["top","bottom","shoes"], max_candidates=200):
    groups = {}
    for it in items:
        groups.setdefault(it.get("category","other"), []).append(it)
    tops = groups.get("top", [])
    bottoms = groups.get("bottom", [])
    shoes = groups.get("shoes", [])
    candidates = []
    for t in tops:
        for b in bottoms:
            for s in shoes:
                candidates.append([t,b,s])
                if len(candidates) >= max_candidates:
                    return candidates
    return candidates

def build_explanation(outfit, profile, score):
    shape = profile.get("body_shape")
    reason = []
    if shape:
        reason.append(f"Designed to flatter your {shape} shape")
    reason.append(f"Visual compatibility score: {score:.2f}")
    return "; ".join(reason)

def recommend_outfits(profile, items, top_k=5):
    candidates = generate_candidates(items)
    scored = []
    for outfit in candidates:
        s = score_outfit(outfit, profile)
        explanation = build_explanation(outfit, profile, s)
        scored.append({"score": s, "items": [it.get("item_id") for it in outfit], "explanation": explanation})
    scored = sorted(scored, key=lambda x: x["score"], reverse=True)
    return scored[:top_k]
