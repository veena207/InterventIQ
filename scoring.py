# InterventIQ — Scoring & Segment Classification Engine
# Transparent weighted scorecard — every weight is visible and documented

SIGNAL_WEIGHTS = {
    "util":       {"max": 25, "label": "Utilisation trend"},
    "income":     {"max": 25, "label": "Income pattern"},
    "payment":    {"max": 20, "label": "Payment behaviour"},
    "bureau":     {"max": 15, "label": "Bureau signal"},
    "stress":     {"max": 15, "label": "Account stress"},
    "engagement": {"max": 5,  "label": "Engagement"},
}


def score_signals(s: dict) -> dict:
    """
    Calculate individual signal scores from raw inputs.
    Returns dict of {signal_key: score} plus composite total.
    """
    scores = {}

    # 1. Utilisation trend (max 25)
    trend = s["util3"] - s["util1"]
    avg = (s["util1"] + s["util2"] + s["util3"]) / 3
    scores["util"] = min(25, round(trend * 0.3 + avg * 0.1))

    # 2. Income pattern (max 25)
    income = 0
    if s["income_gap"] > 35:
        income += 15
    elif s["income_gap"] > 20:
        income += 8
    if s["income_drop"] > 50:
        income += 10
    elif s["income_drop"] > 20:
        income += 5
    if s["source_change"]:
        income += 5
    scores["income"] = min(25, income)

    # 3. Payment behaviour (max 20)
    payment_map = {"missed": 20, "minimum": 12, "partial": 5, "full": 0}
    scores["payment"] = payment_map.get(s["payment"], 0)

    # 4. Bureau signal (max 15)
    bureau = 0
    if s["bureau"] == "major-decline":
        bureau += 10
    elif s["bureau"] == "minor-decline":
        bureau += 5
    if s.get("new_apps", 0) >= 3:
        bureau += 5
    elif s.get("new_apps", 0) >= 1:
        bureau += 2
    scores["bureau"] = min(15, bureau)

    # 5. Account stress (max 15)
    stress = 0
    if s["payday"]:
        stress += 12
    stress += min(5, s["nsf"] * 2)
    scores["stress"] = min(15, stress)

    # 6. Engagement (max 5 — can reduce score if inbound contact)
    eng = 0
    if s["engagement"] == "none":
        eng += 5
    elif s["engagement"] == "monthly":
        eng += 2
    if s["inbound"]:
        eng -= 5
    scores["engagement"] = max(0, eng)

    # Composite score before relationship depth adjustment
    raw = sum(scores.values())

    # Relationship depth compensating factor (Wealthy Revolver protection)
    if s["rel_depth"] == "high":
        raw = max(0, raw * 0.5)
    elif s["rel_depth"] == "medium":
        raw = max(0, raw * 0.8)

    composite = min(100, max(0, round(raw)))

    return {"signals": scores, "composite": composite}


def classify_segment(s: dict, composite: int) -> str:
    """
    Two-dimensional classification: severity × trajectory.
    Returns one of: healthy / displaced / distressed / weakening
    """
    trend = s["util3"] - s["util1"]
    recent_change = (
        (s["income_gap"] > 20 or s["source_change"])
        and (s["util3"] - s["util2"] > 5 or s["payment"] == "minimum")
    )

    # Genuinely distressed — multi-signal acute failure
    if s["payday"] or (
        s["payment"] == "missed"
        and s["income_gap"] > 35
        and s["engagement"] == "none"
    ):
        return "distressed"

    # Temporarily displaced — recent disruption, still engaged
    if recent_change and s["inbound"] and not s["payday"] and s["nsf"] <= 1:
        return "displaced"

    # Gradually weakening — slow deterioration
    if trend > 15 and not recent_change and s["payment"] != "full":
        return "weakening"

    # Healthy
    if composite < 31:
        return "healthy"

    # Secondary weakening check
    if trend > 20 and s["payment"] != "full":
        return "weakening"

    # Secondary displaced check
    if recent_change:
        return "displaced"

    return "healthy"


def get_score_band(composite: int) -> str:
    """Returns band label based on composite score."""
    if composite < 31:
        return "green"
    elif composite < 56:
        return "amber"
    elif composite < 76:
        return "orange"
    else:
        return "red"


def get_signal_status(signal_key: str, score: int) -> tuple:
    """Returns (label, color) for a signal score."""
    max_score = SIGNAL_WEIGHTS[signal_key]["max"]
    pct = score / max_score if max_score > 0 else 0
    if score == 0:
        return ("Clear", "#3B6D11")
    elif pct >= 0.7:
        return ("High", "#A32D2D")
    elif pct >= 0.4:
        return ("Moderate", "#712B13")
    else:
        return ("Low", "#BA7517")


def analyse_customer(signals: dict) -> dict:
    """
    Full analysis pipeline for a single customer.
    Returns everything needed to render the drill-down view.
    """
    result = score_signals(signals)
    composite = result["composite"]
    signal_scores = result["signals"]
    segment = classify_segment(signals, composite)
    band = get_score_band(composite)

    signal_breakdown = []
    for key, score in signal_scores.items():
        status_label, status_color = get_signal_status(key, score)
        max_score = SIGNAL_WEIGHTS[key]["max"]
        pct = round((score / max_score) * 100) if max_score > 0 else 0
        signal_breakdown.append({
            "key": key,
            "label": SIGNAL_WEIGHTS[key]["label"],
            "score": score,
            "max": max_score,
            "pct": pct,
            "status_label": status_label,
            "status_color": status_color,
        })

    return {
        "composite": composite,
        "band": band,
        "segment": segment,
        "signal_breakdown": signal_breakdown,
    }