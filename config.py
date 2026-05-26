# InterventIQ — Configuration
# Colours, labels, segment definitions, approval data

COLOURS = {
    "navy": "#1B3A6B",
    "green": "#3B6D11",
    "green_bg": "#EAF3DE",
    "amber": "#BA7517",
    "amber_bg": "#FAEEDA",
    "orange": "#993C1D",
    "orange_bg": "#FAECE7",
    "red": "#A32D2D",
    "red_bg": "#FCEBEB",
    "blue": "#0C447C",
    "blue_bg": "#E6F1FB",
    "purple": "#3C3489",
    "purple_bg": "#EEEDFE",
    "teal": "#085041",
    "teal_bg": "#E1F5EE",
    "gray_bg": "#F5F5F3",
}

BAND_CONFIG = {
    "green":  {"label": "Low risk",       "color": "#3B6D11", "bg": "#EAF3DE"},
    "amber":  {"label": "Early warning",  "color": "#BA7517", "bg": "#FAEEDA"},
    "orange": {"label": "Act now",        "color": "#993C1D", "bg": "#FAECE7"},
    "red":    {"label": "Urgent",         "color": "#A32D2D", "bg": "#FCEBEB"},
}

SEGMENT_DEFINITIONS = {
    "healthy": {
        "name": "Healthy — stable",
        "definition": "No active risk signals. Stable utilisation, consistent payments, and steady income. Standard monitoring applies.",
        "distinguish": "Was never disrupted — all baseline healthy patterns intact.",
    },
    "displaced": {
        "name": "Temporarily displaced",
        "definition": "Recent income disruption (job change or gap) but customer remains financially stable and engaged. Likely to recover with proactive support.",
        "distinguish": "Not a collections case. Proactive outreach within 7 days.",
    },
    "distressed": {
        "name": "Genuinely distressed",
        "definition": "Multiple simultaneous failure signals — income stopped, utilisation critical, stress indicators present, customer disengaged.",
        "distinguish": "Requires structured escalation to collections — human-led, not automated.",
    },
    "weakening": {
        "name": "Gradually weakening",
        "definition": "No acute event but consistent slow deterioration across multiple signals over 3–6 months.",
        "distinguish": "Intervention window exists but is closing. Act before it becomes distressed.",
    },
}

APPROVERS = {
    "healthy": {
        "strategy": "Standard monitoring",
        "approvers": ["—"],
        "date": "N/A",
        "expiry": "N/A",
        "days_left": 999,
    },
    "displaced": {
        "strategy": "Proactive outreach — payment support conversation",
        "approvers": ["Compliance", "Legal", "Risk"],
        "date": "Nov 15, 2025",
        "expiry": "May 15, 2026",
        "days_left": 0,
    },
    "distressed": {
        "strategy": "Structured escalation to collections",
        "approvers": ["Risk", "Compliance", "Legal", "F&A"],
        "date": "Dec 1, 2025",
        "expiry": "Jun 1, 2026",
        "days_left": 8,
    },
    "weakening": {
        "strategy": "Financial wellness nudge + limit review",
        "approvers": ["Compliance", "Legal"],
        "date": "Oct 20, 2025",
        "expiry": "Apr 20, 2026",
        "days_left": -34,
    },
}

INTERVENTIONS = {
    "healthy":   "Maintain standard monthly monitoring cadence.",
    "displaced": "Proactive outreach call — payment support conversation. Do not escalate to collections.",
    "distressed":"Structured escalation to collections — human-led, not automated. Customer needs options, not pressure.",
    "weakening": "Financial wellness nudge via app + limit review conversation with relationship manager.",
}

ACTIONS = {
    "healthy":   "No intervention required",
    "displaced": "Proactive outreach within 7 days",
    "distressed":"Escalate to collections pathway",
    "weakening": "Product intervention recommended",
}

TIMELINES = {
    "healthy":   "Continue monthly monitoring",
    "displaced": "Do not escalate to collections",
    "distressed":"Human-led — not automated",
    "weakening": "3–6 month window to act",
}

EXPLANATIONS = {
    "healthy":   lambda u3, gap, inbound: f"Stable financial behaviour. Utilisation is {u3}% with no concerning trend and payment history is strong. Continue standard monthly monitoring.",
    "displaced": lambda u3, gap, inbound: f"Early warning signals consistent with a temporary displacement — likely a job transition. Utilisation has increased to {u3}%{' and the customer has made proactive contact' if inbound else ''}. Proactive outreach within 7 days. This is not a collections case.",
    "distressed":lambda u3, gap, inbound: f"Multiple simultaneous failure signals indicate genuine financial distress. Income absent {gap} days. Structured escalation to collections — human-led, not automated. Customer needs options, not pressure.",
    "weakening": lambda u3, gap, inbound: f"Gradual weakening pattern — no acute crisis but utilisation trending toward {u3}% over three months. If trajectory continues, escalation risk increases in 3–6 months. Financial wellness content and limit review recommended.",
}

SICR_RISK = {
    "healthy":   False,
    "displaced": False,
    "distressed":True,
    "weakening": False,
}

CHECKPOINTS = {
    "healthy":   None,
    "displaced": {"7d": "Behavioural response — did they respond to outreach?", "14d": "Payment signal — did the next payment come through?", "30d": "Risk score reassessment — did score improve?"},
    "distressed":{"7d": "Engagement and payment signal check", "14d": "Escalation path confirmed", "30d": "Outcome assessment"},
    "weakening": {"7d": "Signal monitoring — any deterioration?", "14d": "Nudge response check", "30d": "Limit review decision"},
}

STATUS_CONFIG = {
    "new":          {"label": "New",                    "color": "#3C3489", "bg": "#EEEDFE"},
    "assigned":     {"label": "Assigned",               "color": "#0C447C", "bg": "#E6F1FB"},
    "in-progress":  {"label": "In progress",            "color": "#085041", "bg": "#E1F5EE"},
    "chk-7":        {"label": "7-day check due",        "color": "#BA7517", "bg": "#FAEEDA"},
    "chk-14":       {"label": "14-day check due",       "color": "#993C1D", "bg": "#FAECE7"},
    "recovered":    {"label": "Recovered",              "color": "#27500A", "bg": "#EAF3DE"},
    "stable":       {"label": "Stable — monitoring",   "color": "#555555", "bg": "#F0F0EE"},
    "deteriorated": {"label": "Deteriorated — re-escalated", "color": "#791F1F", "bg": "#FCEBEB"},
}

PORTFOLIO_METRICS = {
    "mom": {
        "book_at_risk": "$42.8M",  "book_chg": "▲ $3.2M vs M-1",
        "flagged": "1,247",        "flagged_chg": "▲ 89 vs M-1",
        "pct_risk": "8.3%",        "pct_chg": "▲ 0.6pp vs M-1",
        "new_flags": "214",        "flags_chg": "▲ 31 vs M-1",
    },
    "wow": {
        "book_at_risk": "$42.8M",  "book_chg": "▲ $0.8M vs W-1",
        "flagged": "1,247",        "flagged_chg": "▲ 22 vs W-1",
        "pct_risk": "8.3%",        "pct_chg": "▲ 0.1pp vs W-1",
        "new_flags": "214",        "flags_chg": "▲ 8 vs W-1",
    },
}

TREND_DATA = {
    "mom": {
        "labels": ["M-5", "M-4", "M-3", "M-2", "M-1", "M"],
        "amber":  [380, 402, 445, 489, 579, 623],
        "orange": [290, 310, 335, 362, 384, 412],
        "red":    [145, 158, 172, 185, 195, 212],
    },
    "wow": {
        "labels": ["W-5", "W-4", "W-3", "W-2", "W-1", "W"],
        "amber":  [558, 571, 585, 601, 612, 623],
        "orange": [388, 394, 399, 405, 409, 412],
        "red":    [199, 203, 206, 208, 210, 212],
    },
}

BAND_SPLITS = {
    "mom": {
        "green":  "— stable vs M-1",
        "amber":  "44 new · 579 persistent",
        "orange": "28 new · 384 persistent",
        "red":    "17 new · 195 persistent",
    },
    "wow": {
        "green":  "— stable vs W-1",
        "amber":  "11 new · 612 persistent",
        "orange": "7 new · 405 persistent",
        "red":    "4 new · 208 persistent",
    },
}

SEGMENT_TABLE = [
    {"segment": "Personal Banking", "at_risk": 897,  "total": 9840,  "pct": 9.1,  "vs": "▲ 0.8pp", "bar": 72, "bar_color": "#EF9F27", "pct_color": "#712B13"},
    {"segment": "New to Canada",    "at_risk": 231,  "total": 1820,  "pct": 12.7, "vs": "▲ 1.4pp", "bar": 60, "bar_color": "#D85A30", "pct_color": "#993C1D"},
    {"segment": "Preferred",        "at_risk": 98,   "total": 2910,  "pct": 3.4,  "vs": "▼ 0.2pp", "bar": 28, "bar_color": "#EF9F27", "pct_color": "#BA7517"},
    {"segment": "Private Banking",  "at_risk": 21,   "total": 461,   "pct": 4.6,  "vs": "▼ 0.1pp", "bar": 14, "bar_color": "#639922", "pct_color": "#3B6D11"},
]

OUTCOME_PIPELINE = {
    "new":          {"n": 47,  "label": "New · unassigned",     "color": "#3C3489", "bg": "#EEEDFE"},
    "assigned":     {"n": 31,  "label": "Assigned",             "color": "#0C447C", "bg": "#E6F1FB"},
    "in_progress":  {"n": 12,  "label": "In progress",          "color": "#085041", "bg": "#E1F5EE"},
    "chk_7":        {"n": 8,   "label": "7-day check due",      "color": "#BA7517", "bg": "#FAEEDA"},
    "chk_14":       {"n": 6,   "label": "14-day check due",     "color": "#993C1D", "bg": "#FAECE7"},
    "recovered":    {"n": 11,  "label": "Recovered",            "color": "#27500A", "bg": "#EAF3DE"},
    "stable":       {"n": 5,   "label": "Stable · monitoring",  "color": "#555555", "bg": "#F0F0EE"},
}