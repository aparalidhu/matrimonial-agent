"""
Compatibility scoring engine for matrimonial matching.
Scores two profiles against each other on a scale of 0-100.
"""


def score_match(p1: dict, p2: dict) -> dict:
    """
    Score compatibility between two profiles.
    Returns a dict with total score and breakdown.
    """
    scores = {}

    # 1. Religion match (25 points)
    if p1["religion"] == p2["religion"]:
        scores["religion"] = 25
    else:
        scores["religion"] = 0

    # 2. Age compatibility (20 points)
    # Check if each is within the other's preferred age range
    age_score = 0
    try:
        p1_pref = p1["partner_preference"]["age_range"].split("-")
        p1_min, p1_max = int(p1_pref[0]), int(p1_pref[1])
        if p1_min <= p2["age"] <= p1_max:
            age_score += 10

        p2_pref = p2["partner_preference"]["age_range"].split("-")
        p2_min, p2_max = int(p2_pref[0]), int(p2_pref[1])
        if p2_min <= p1["age"] <= p2_max:
            age_score += 10
    except Exception:
        pass
    scores["age"] = age_score

    # 3. Location compatibility (20 points)
    location_score = 0
    p1_locs = p1["partner_preference"].get("location", [])
    p2_locs = p2["partner_preference"].get("location", [])
    if p2["location"] in p1_locs:
        location_score += 10
    if p1["location"] in p2_locs:
        location_score += 10
    scores["location"] = location_score

    # 4. Education level (15 points)
    edu_order = [
        "High School", "Diploma", "Graduate", "B.Tech", "B.Pharm",
        "LLB", "MBBS", "M.Sc", "MBA", "CA", "M.Tech",
        "B.Tech + MBA", "PhD"
    ]
    def edu_level(edu):
        for i, e in enumerate(edu_order):
            if e in edu:
                return i
        return 5  # default mid-level

    level_diff = abs(edu_level(p1["education"]) - edu_level(p2["education"]))
    if level_diff == 0:
        scores["education"] = 15
    elif level_diff <= 2:
        scores["education"] = 10
    elif level_diff <= 4:
        scores["education"] = 5
    else:
        scores["education"] = 0

    # 5. Gender compatibility (20 points — must be opposite)
    if p1["gender"] != p2["gender"]:
        scores["gender"] = 20
    else:
        scores["gender"] = 0

    total = sum(scores.values())

    # Compatibility label
    if total >= 85:
        label = "Excellent Match"
        emoji = "💚"
    elif total >= 65:
        label = "Good Match"
        emoji = "🟡"
    elif total >= 45:
        label = "Moderate Match"
        emoji = "🟠"
    else:
        label = "Low Compatibility"
        emoji = "🔴"

    return {
        "total": total,
        "label": label,
        "emoji": emoji,
        "breakdown": scores
    }


def find_top_matches(profile: dict, all_profiles: list, top_n: int = 3) -> list:
    """Find top N matches for a given profile."""
    results = []
    for other in all_profiles:
        if other["id"] == profile["id"]:
            continue
        score = score_match(profile, other)
        if score["gender"] > 0:  # only opposite gender
            results.append({"profile": other, "score": score})

    results.sort(key=lambda x: x["score"]["total"], reverse=True)
    return results[:top_n]
