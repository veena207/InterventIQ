# InterventIQ — Early Intervention Decision Support
# Streamlit application v2 — with onboarding, segment rationale,
# data limitations, and mitigating factors

import streamlit as st
import plotly.graph_objects as go
from config import (
    BAND_CONFIG, SEGMENT_DEFINITIONS, APPROVERS, INTERVENTIONS,
    ACTIONS, TIMELINES, EXPLANATIONS, SICR_RISK, CHECKPOINTS,
    STATUS_CONFIG, PORTFOLIO_METRICS, TREND_DATA, BAND_SPLITS,
    SEGMENT_TABLE, OUTCOME_PIPELINE, COLOURS,
)
from data import QUEUE_DATA
from scoring import analyse_customer, SIGNAL_WEIGHTS

# ── Page config ───────────────────────────────────────────────
st.set_page_config(
    page_title="InterventIQ",
    page_icon="🔵",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Custom CSS ────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@300;400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap');
  html, body, [class*="css"] { font-family: 'IBM Plex Sans', sans-serif; }
  .main .block-container { padding: 1rem 1.5rem 2rem; max-width: 100%; }

  /* Modal overlay */
  .iq-modal-overlay {
    position: fixed; inset: 0; background: rgba(10,22,40,0.7);
    z-index: 999; display: flex; align-items: center; justify-content: center;
  }
  .iq-modal {
    background: white; border-radius: 12px; padding: 36px 40px;
    max-width: 560px; width: 90%; box-shadow: 0 8px 40px rgba(0,0,0,0.18);
  }
  .iq-modal-logo { font-size: 24px; font-weight: 500; color: #1A1A1A; margin-bottom: 4px; }
  .iq-modal-logo em { color: #1B3A6B; font-style: normal; }
  .iq-modal-tagline { font-size: 13px; color: #888; margin-bottom: 20px; }
  .iq-modal-problem { background: #F0F4FA; border-left: 3px solid #1B3A6B;
    padding: 12px 14px; border-radius: 0 6px 6px 0; margin-bottom: 18px;
    font-size: 13px; color: #333; line-height: 1.6; }
  .iq-modal-bullets { margin-bottom: 18px; }
  .iq-modal-bullets li { font-size: 12px; color: #444; margin-bottom: 6px; line-height: 1.5; }
  .iq-modal-note { font-size: 11px; color: #999; border-top: 0.5px solid #eee;
    padding-top: 14px; margin-top: 4px; }

  /* Nav */
  .iq-logo { font-size: 20px; font-weight: 500; color: #1A1A1A; }
  .iq-logo em { color: #1B3A6B; font-style: normal; }
  .iq-logo-sub { font-size: 12px; color: #888; margin-left: 10px; }

  /* Cards */
  .iq-metric { background: #F7F7F5; border-radius: 8px; padding: 12px 14px; }
  .iq-metric-lbl { font-size: 11px; color: #888; margin-bottom: 4px; }
  .iq-metric-val { font-size: 22px; font-weight: 500; line-height: 1; }
  .iq-metric-chg { font-size: 11px; margin-top: 4px; font-family: 'IBM Plex Mono', monospace; }
  .iq-band { border-radius: 8px; padding: 12px 14px; border: 0.5px solid #ddd; }
  .iq-band-lbl { font-size: 10px; font-weight: 500; margin-bottom: 4px; letter-spacing: 0.3px; }
  .iq-band-n { font-size: 22px; font-weight: 500; line-height: 1; }
  .iq-band-pct { font-size: 10px; color: #888; margin-top: 2px; }
  .iq-band-split { font-size: 10px; margin-top: 5px; }
  .iq-pill { display:inline-block; font-size: 11px; font-weight: 500;
    padding: 3px 9px; border-radius: 12px; white-space: nowrap; }
  .iq-qi { background: white; border: 0.5px solid #E0E4EC; border-radius: 8px;
    padding: 10px 12px; margin-bottom: 6px; }
  .iq-qi-id { font-size: 10px; font-family: 'IBM Plex Mono', monospace; color: #888; }
  .iq-qi-seg { font-size: 12px; font-weight: 500; color: #1A1A1A; }
  .iq-qi-action { font-size: 11px; color: #555; margin: 3px 0; }
  .iq-qi-owner { font-size: 10px; color: #888; }
  .iq-qi-appr { font-size: 10px; color: #888; border-top: 0.5px solid #eee;
    padding-top: 5px; margin-top: 5px; }
  .iq-int-card { border-radius: 8px; padding: 14px 16px; margin-bottom: 12px; border: 0.5px solid; }
  .iq-int-action { font-size: 16px; font-weight: 500; margin-bottom: 4px; }
  .iq-int-timeline { font-size: 12px; color: #555; margin-bottom: 10px; }
  .iq-appr-block { background: white; border: 0.5px solid #E0E4EC; border-radius: 6px; padding: 10px 12px; }
  .iq-appr-title { font-size: 11px; font-weight: 500; margin-bottom: 6px; }
  .iq-approver-tag { display:inline-block; font-size: 10px; background: #F7F7F5;
    color: #555; padding: 2px 7px; border-radius: 3px; border: 0.5px solid #ddd;
    margin-right: 4px; margin-bottom: 4px; }
  .iq-oc { background: white; border: 0.5px solid #E0E4EC; border-radius: 8px; padding: 12px 14px; }
  .iq-oc-lbl { font-size: 10px; font-weight: 500; color: #888; letter-spacing: 0.4px; margin-bottom: 7px; }
  .iq-bd-row { display: flex; align-items: center; gap: 8px; margin-bottom: 7px; }
  .iq-bd-nm { font-size: 11px; color: #555; width: 120px; flex-shrink: 0; }
  .iq-bd-track { flex: 1; background: #ECEAE3; height: 4px; border-radius: 2px; overflow: hidden; }
  .iq-bd-fill { height: 100%; border-radius: 2px; }
  .iq-bd-val { font-size: 10px; font-family: 'IBM Plex Mono', monospace; width: 30px; text-align: right; }
  .iq-bd-st { font-size: 10px; font-weight: 500; width: 65px; text-align: right; }
  .iq-tl-item { display: flex; gap: 10px; margin-bottom: 9px; }
  .iq-tl-dot { width: 9px; height: 9px; border-radius: 50%; flex-shrink: 0; margin-top: 3px; }
  .iq-tl-date { font-size: 10px; font-family: 'IBM Plex Mono', monospace; color: #888; }
  .iq-tl-text { font-size: 12px; line-height: 1.4; }
  .iq-tl-note { font-size: 11px; color: #666; font-style: italic; margin-top: 2px; }
  .iq-sec-lbl { font-size: 10px; font-weight: 500; color: #888; letter-spacing: 0.6px; margin-bottom: 8px; }
  .iq-op-cell { text-align: center; padding: 10px 6px; border-radius: 8px; border: 0.5px solid #ddd; }
  .iq-op-n { font-size: 20px; font-weight: 500; line-height: 1; }
  .iq-op-lbl { font-size: 10px; color: #888; margin-top: 3px; }
  .iq-chk { text-align: center; padding: 10px; border-radius: 8px; border: 0.5px solid; }
  .iq-chk-n { font-size: 20px; font-weight: 500; }
  .iq-chk-lbl { font-size: 10px; color: #888; margin-top: 2px; }
  .iq-expl { background: white; border: 0.5px solid #E0E4EC; border-radius: 8px;
    padding: 12px 14px; font-size: 12px; color: #444; line-height: 1.7; }
  .iq-seg-row { display: grid; grid-template-columns: 130px 1fr 60px 60px 70px 65px;
    gap: 8px; align-items: center; padding: 8px 12px; border-bottom: 0.5px solid #eee; }
  .iq-avatar { width: 32px; height: 32px; border-radius: 50%; background: #E6F1FB;
    display: flex; align-items: center; justify-content: center;
    font-size: 12px; font-weight: 500; color: #0C447C; flex-shrink: 0; }

  /* Segment rationale */
  .iq-rationale { background: #F0F4FA; border-left: 3px solid #1B3A6B;
    border-radius: 0 8px 8px 0; padding: 12px 14px; margin-bottom: 4px; }
  .iq-rationale-point { display: flex; align-items: flex-start; gap: 7px;
    font-size: 12px; color: #333; margin-bottom: 5px; line-height: 1.4; }
  .iq-rationale-not { background: #FFF5F5; border-left: 3px solid #E0A0A0;
    border-radius: 0 8px 8px 0; padding: 10px 14px; margin-top: 8px;
    font-size: 12px; color: #555; }

  /* Mitigating factors */
  .iq-mitigating { display: flex; align-items: flex-start; gap: 7px;
    font-size: 12px; color: #27500A; background: #EAF3DE;
    padding: 7px 10px; border-radius: 6px; margin-bottom: 5px; }

  /* Data limitations */
  .iq-limitation { display: flex; align-items: flex-start; gap: 7px;
    font-size: 12px; color: #633806; background: #FAEEDA;
    padding: 7px 10px; border-radius: 6px; margin-bottom: 5px; }

  /* Signal impact table */
  .iq-sig-tbl { width: 100%; border-collapse: collapse; font-size: 12px; }
  .iq-sig-tbl th { font-size: 10px; font-weight: 500; color: #888; text-align: left;
    padding: 5px 8px; border-bottom: 0.5px solid #eee; letter-spacing: 0.4px; }
  .iq-sig-tbl td { padding: 6px 8px; border-bottom: 0.5px solid #f0f0f0; color: #333; }
  .iq-sig-tbl tr:last-child td { border-bottom: none; }

  #MainMenu {visibility: hidden;}
  footer {visibility: hidden;}
  header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# ── Session state ─────────────────────────────────────────────
if "view" not in st.session_state:
    st.session_state.view = "portfolio"
if "selected_customer" not in st.session_state:
    st.session_state.selected_customer = None
if "trend" not in st.session_state:
    st.session_state.trend = "mom"
if "onboarded" not in st.session_state:
    st.session_state.onboarded = False


# ── Segment rationale data ────────────────────────────────────
SEGMENT_RATIONALE = {
    "healthy": {
        "reasons": [
            ("✓", "Utilisation stable or declining across all three months"),
            ("✓", "Payment behaviour consistent — full or partial balance cleared"),
            ("✓", "No income disruption detected"),
            ("✓", "No account stress indicators present"),
        ],
        "not_because": None,
    },
    "displaced": {
        "reasons": [
            ("→", "Income source changed or gap detected recently — likely job transition"),
            ("→", "Utilisation increasing but customer retains savings buffer"),
            ("→", "Customer remains digitally engaged — app logins active"),
            ("→", "No payday loan activity detected — stress indicators low"),
        ],
        "not_because": "Not classified as Genuinely Distressed because savings remain healthy, engagement is active, and stress indicators are absent. These signals suggest a temporary disruption, not income collapse.",
    },
    "distressed": {
        "reasons": [
            ("⚠", "Income absent for extended period — no credits detected"),
            ("⚠", "Utilisation at or near credit limit"),
            ("⚠", "Missed payment or minimum-only payments"),
            ("⚠", "Customer disengaged — app logins absent or minimal"),
        ],
        "not_because": "Not classified as Temporarily Displaced because multiple signals failed simultaneously with no mitigating factors. Income collapse, utilisation breach, and disengagement together indicate genuine distress, not a transitional gap.",
    },
    "weakening": {
        "reasons": [
            ("↓", "Utilisation trending upward consistently over 3 months — no single acute event"),
            ("↓", "Payment behaviour shifting from full to partial or minimum"),
            ("↓", "No recent income disruption — deterioration is gradual"),
            ("↓", "No acute stress indicators — trajectory is the warning, not the current state"),
        ],
        "not_because": "Not classified as Genuinely Distressed because there is no acute multi-signal failure. The risk is in the trajectory — if the trend continues for 2–3 more months, reclassification will be required.",
    },
}

MITIGATING_FACTORS = {
    "healthy": [
        "All primary signals within acceptable thresholds",
        "Payment history consistent — no recent deterioration",
        "No external stress indicators detected",
    ],
    "displaced": [
        "Customer savings balance remains healthy relative to credit exposure",
        "App engagement active — customer is monitoring their account",
        "No payday loan or NSF activity detected",
        "Proactive inbound contact suggests awareness and intent to manage",
    ],
    "distressed": [
        "No additional products in arrears at this institution",
    ],
    "weakening": [
        "No acute stress indicators present — deterioration is gradual",
        "Customer remains engaged with the bank",
        "Savings buffer partially intact",
        "Time window exists for intervention before escalation",
    ],
}

DATA_LIMITATIONS = {
    "healthy": [
        "External debt obligations at other institutions not visible (Open Banking pending)",
        "Bureau soft pull cadence: monthly — intra-month changes not captured",
    ],
    "displaced": [
        "Cross-institution salary credits not visible — income signal based on this bank's transaction data only",
        "Full FOIR (Fixed Obligation to Income Ratio) unavailable without Open Banking",
        "New employer income not yet confirmed — source change inferred from transaction pattern",
        "Bureau refresh may be stale — external credit behaviour changes not captured in real time",
    ],
    "distressed": [
        "External debt and obligations at other institutions unknown",
        "Full extent of financial distress may be underestimated without cross-bank data",
        "Open Banking integration (pending) would confirm or escalate this classification",
    ],
    "weakening": [
        "External debt accumulation at other institutions not visible",
        "Bureau refresh cadence means gradual external score changes may lag internal signals",
        "Full FOIR unavailable — total debt service burden may be higher than internal data suggests",
    ],
}

SIGNAL_TABLE = {
    "healthy": [
        {"signal": "Utilisation trend",    "value": "Stable / declining",   "direction": "Neutral",   "impact": "None"},
        {"signal": "Income continuity",     "value": "Regular credits",      "direction": "Positive",  "impact": "Mitigating"},
        {"signal": "Payment behaviour",     "value": "Full / partial",       "direction": "Positive",  "impact": "Mitigating"},
        {"signal": "Bureau signal",         "value": "Stable",               "direction": "Neutral",   "impact": "None"},
        {"signal": "Account stress",        "value": "No indicators",        "direction": "Positive",  "impact": "Mitigating"},
        {"signal": "App engagement",        "value": "Active",               "direction": "Positive",  "impact": "Mitigating"},
    ],
    "displaced": [
        {"signal": "Utilisation trend",    "value": "↑ 3-month increase",   "direction": "Negative",  "impact": "High"},
        {"signal": "Income continuity",    "value": "Gap / source change",   "direction": "Negative",  "impact": "High"},
        {"signal": "Payment behaviour",    "value": "Minimum only",          "direction": "Negative",  "impact": "Moderate"},
        {"signal": "Bureau signal",        "value": "Minor decline",         "direction": "Negative",  "impact": "Moderate"},
        {"signal": "App engagement",       "value": "Weekly logins",         "direction": "Positive",  "impact": "Mitigating"},
        {"signal": "Savings ratio",        "value": "Healthy",               "direction": "Positive",  "impact": "Mitigating"},
    ],
    "distressed": [
        {"signal": "Utilisation trend",    "value": "↑ Critical level",      "direction": "Negative",  "impact": "High"},
        {"signal": "Income continuity",    "value": "Absent 35+ days",       "direction": "Negative",  "impact": "High"},
        {"signal": "Payment behaviour",    "value": "Missed payment",        "direction": "Negative",  "impact": "High"},
        {"signal": "Payday loan",          "value": "Detected",              "direction": "Negative",  "impact": "High"},
        {"signal": "NSF incidents",        "value": "Multiple",              "direction": "Negative",  "impact": "High"},
        {"signal": "App engagement",       "value": "No logins",             "direction": "Negative",  "impact": "Moderate"},
    ],
    "weakening": [
        {"signal": "Utilisation trend",    "value": "↑ Gradual 3-month",    "direction": "Negative",  "impact": "Moderate"},
        {"signal": "Payment behaviour",    "value": "Shifting to minimum",   "direction": "Negative",  "impact": "Moderate"},
        {"signal": "Bureau signal",        "value": "Minor decline",         "direction": "Negative",  "impact": "Low"},
        {"signal": "Income continuity",    "value": "Stable",                "direction": "Neutral",   "impact": "None"},
        {"signal": "App engagement",       "value": "Monthly logins",        "direction": "Neutral",   "impact": "None"},
        {"signal": "Account stress",       "value": "Low / none",            "direction": "Positive",  "impact": "Mitigating"},
    ],
}

impact_colors = {
    "High":       ("#A32D2D", "#FCEBEB"),
    "Moderate":   ("#712B13", "#FAECE7"),
    "Low":        ("#BA7517", "#FAEEDA"),
    "Mitigating": ("#27500A", "#EAF3DE"),
    "None":       ("#888888", "#F7F7F5"),
}
direction_icons = {"Negative": "↑ Risk", "Positive": "↓ Risk", "Neutral": "—"}


# ── Helper functions ──────────────────────────────────────────
def pill(label, color, bg):
    return f'<span class="iq-pill" style="color:{color};background:{bg}">{label}</span>'

def appr_validity_pill(days_left):
    if days_left < 0:
        return pill("Expired — renewal required", "#791F1F", "#FCEBEB")
    elif days_left == 0:
        return pill("Expiring today — renew now", "#633806", "#FAEEDA")
    elif days_left < 30:
        return pill(f"Expiring in {days_left} days", "#633806", "#FAEEDA")
    else:
        return pill(f"Valid · {days_left} days remaining", "#27500A", "#EAF3DE")

def appr_dot_html(seg):
    ap = APPROVERS[seg]
    dl = ap["days_left"]
    if dl < 0:
        dot_color, tip = "#A32D2D", f"Expired — renewal required · Approved by {', '.join(ap['approvers'])} · Valid to {ap['expiry']}"
    elif dl < 30:
        dot_color, tip = "#BA7517", f"Expiring in {dl} days · Approved by {', '.join(ap['approvers'])} · Valid to {ap['expiry']}"
    else:
        dot_color, tip = "#3B6D11", f"Valid · Approved by {', '.join(ap['approvers'])} · Valid to {ap['expiry']}"
    return f'<span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:{dot_color};cursor:help;margin-right:4px" title="{tip}"></span>'

def bar_color(pct):
    return "#3B6D11" if pct < 40 else "#BA7517" if pct < 65 else "#D85A30"

def score_color(score):
    return "#3B6D11" if score < 31 else "#BA7517" if score < 56 else "#993C1D" if score < 76 else "#A32D2D"

def dot_style(dot_type):
    styles = {
        "done":         "background:#1B3A6B;border:1.5px solid #1B3A6B",
        "pending":      "background:#E0E4EC;border:1.5px solid #aaa",
        "warn":         "background:#BA7517;border:1.5px solid #BA7517",
        "recovered":    "background:#3B6D11;border:1.5px solid #3B6D11",
        "deteriorated": "background:#A32D2D;border:1.5px solid #A32D2D",
    }
    return styles.get(dot_type, styles["pending"])

def render_timeline(timeline):
    html = ""
    for item in timeline:
        d_style = dot_style(item["dot"])
        text_color = "#1A1A1A" if item["dot"] != "pending" else "#888"
        date_html = f'<div class="iq-tl-date">{item["date"]}</div>' if item["date"] else ""
        note_html = f'<div class="iq-tl-note">{item["note"]}</div>' if item["note"] else ""
        html += f"""
        <div class="iq-tl-item">
          <div class="iq-tl-dot" style="{d_style}"></div>
          <div>{date_html}
            <div class="iq-tl-text" style="color:{text_color}">{item["text"]}</div>
            {note_html}
          </div>
        </div>"""
    return html

def render_signal_breakdown(breakdown):
    html = ""
    for b in breakdown:
        bc = bar_color(b["pct"])
        html += f"""
        <div class="iq-bd-row">
          <div class="iq-bd-nm">{b["label"]}</div>
          <div class="iq-bd-track"><div class="iq-bd-fill" style="width:{b["pct"]}%;background:{bc}"></div></div>
          <div class="iq-bd-val">{b["score"]}/{b["max"]}</div>
          <div class="iq-bd-st" style="color:{b["status_color"]}">{b["status_label"]}</div>
        </div>"""
    return html

def build_trend_chart(trend_key):
    d = TREND_DATA[trend_key]
    fig = go.Figure()
    fig.add_bar(x=d["labels"], y=d["amber"],  name="Early warning", marker_color="#EF9F27", opacity=0.85)
    fig.add_bar(x=d["labels"], y=d["orange"], name="Act now",        marker_color="#D85A30", opacity=0.85)
    fig.add_bar(x=d["labels"], y=d["red"],    name="Urgent",         marker_color="#E24B4A", opacity=0.85)
    fig.update_layout(
        barmode="stack", height=160,
        margin=dict(l=0, r=0, t=0, b=0),
        plot_bgcolor="white", paper_bgcolor="white",
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, font_size=11),
        xaxis=dict(showgrid=False, tickfont_size=10),
        yaxis=dict(showgrid=True, gridcolor="#F0F0EE", tickfont_size=10),
    )
    return fig


# ══════════════════════════════════════════════════════════════
# ONBOARDING MODAL
# ══════════════════════════════════════════════════════════════
if not st.session_state.onboarded:
    st.markdown("""
    <div style="display:flex;align-items:center;justify-content:center;padding:20px 0">
    <div style="background:white;border-radius:12px;padding:36px 40px;max-width:600px;
         width:90%;box-shadow:0 4px 24px rgba(0,0,0,0.10);border:0.5px solid #E0E4EC">

      <div style="font-size:24px;font-weight:500;color:#1A1A1A;margin-bottom:4px">
        Intervent<span style="color:#1B3A6B">IQ</span>
      </div>
      <div style="font-size:12px;color:#888;margin-bottom:20px;letter-spacing:0.3px">
        Early intervention decision support for revolving credit portfolios
      </div>

      <div style="font-size:13px;color:#333;line-height:1.7;margin-bottom:20px">
        In retail lending, we always found out about struggling customers too late.
        The data showed us who had already missed payments.
        I wanted to build something that could see it coming.
      </div>

      <div style="margin-bottom:20px">
        <div style="font-size:10px;font-weight:500;color:#888;letter-spacing:0.6px;margin-bottom:12px">THE PROBLEM</div>
        <table style="width:100%;border-collapse:collapse;font-size:12px">
          <thead>
            <tr style="background:#F7F7F5">
              <th style="text-align:left;padding:7px 10px;font-weight:500;color:#555;border-bottom:0.5px solid #E0E4EC;font-size:10px;letter-spacing:0.4px;width:38%">WHAT WE HAD</th>
              <th style="text-align:left;padding:7px 10px;font-weight:500;color:#555;border-bottom:0.5px solid #E0E4EC;font-size:10px;letter-spacing:0.4px">WHY IT WASN'T ENOUGH</th>
            </tr>
          </thead>
          <tbody>
            <tr style="border-bottom:0.5px solid #F0F0EE">
              <td style="padding:7px 10px;color:#444;vertical-align:top">30, 60, 90 day delinquency tracking</td>
              <td style="padding:7px 10px;color:#A32D2D;vertical-align:top">These buckets tell you who already missed a payment. Not who is about to.</td>
            </tr>
            <tr style="border-bottom:0.5px solid #F0F0EE">
              <td style="padding:7px 10px;color:#444;vertical-align:top">A single risk score per customer</td>
              <td style="padding:7px 10px;color:#A32D2D;vertical-align:top">A customer who just changed jobs can look identical to a customer who is going to stop paying timely soon. One needs either no intervention or just a reassuring phone call. The other needs proactive attention. A single score cannot tell you which is which.</td>
            </tr>
            <tr style="border-bottom:0.5px solid #F0F0EE">
              <td style="padding:7px 10px;color:#444;vertical-align:top">Eligibility criteria at origination</td>
              <td style="padding:7px 10px;color:#A32D2D;vertical-align:top">Most of our interventions were reactive. Eligibility controls who gets in, but it can only be made so stringent. By the time delinquency appeared in the data, the window to help had already closed.</td>
            </tr>
            <tr>
              <td style="padding:7px 10px;color:#444;vertical-align:top">Manual reports and separate systems</td>
              <td style="padding:7px 10px;color:#A32D2D;vertical-align:top">Risk teams could see early signs of stress, but the information sat in separate systems and moved through manual reports. By the time it reached someone who could act, the moment had often passed. Collections was doing its job. Nobody was getting ahead of the problem.</td>
            </tr>
          </tbody>
        </table>
      </div>

      <div style="background:#F0F4FA;border-left:3px solid #1B3A6B;padding:12px 14px;border-radius:0 6px 6px 0;margin-bottom:20px;font-size:12px;color:#333;line-height:1.6">
        A February 2026 Bank of Canada research paper found that warning signs appear in a
        customer&#39;s spending and payment behaviour up to two years before they miss a mortgage
        payment. The signals are there. The question is whether anyone acts on them in time.
        <span style="color:#1B3A6B;font-size:11px">(Source: Bank of Canada Staff Analytical Paper 2026-3)</span>
      </div>

      <div style="margin-bottom:20px">
        <div style="font-size:10px;font-weight:500;color:#888;letter-spacing:0.6px;margin-bottom:12px">WHAT THIS TOOL DOES</div>
        <table style="width:100%;border-collapse:collapse;font-size:12px">
          <tbody>
            <tr style="border-bottom:0.5px solid #F0F0EE">
              <td style="padding:7px 10px;width:28px;vertical-align:top"><span style="color:#1B3A6B;font-weight:600">01</span></td>
              <td style="padding:7px 10px;color:#444;line-height:1.5;vertical-align:top">Watches how customers are using their credit, paying their bills, and managing their income. Scores each customer daily based on what the data shows, with every factor visible.</td>
            </tr>
            <tr style="border-bottom:0.5px solid #F0F0EE">
              <td style="padding:7px 10px;vertical-align:top"><span style="color:#1B3A6B;font-weight:600">02</span></td>
              <td style="padding:7px 10px;color:#444;line-height:1.5;vertical-align:top">Groups at-risk customers by the most likely reason they are struggling, based on what their transaction data shows. The right response depends entirely on why — and getting that wrong is costly for both the customer and the bank.</td>
            </tr>
            <tr style="border-bottom:0.5px solid #F0F0EE">
              <td style="padding:7px 10px;vertical-align:top"><span style="color:#1B3A6B;font-weight:600">03</span></td>
              <td style="padding:7px 10px;color:#444;line-height:1.5;vertical-align:top">Recommends a specific action for each customer from a pre-approved list. Every recommendation shows who approved it, when, and whether a compliance review is required before acting.</td>
            </tr>
            <tr>
              <td style="padding:7px 10px;vertical-align:top"><span style="color:#1B3A6B;font-weight:600">04</span></td>
              <td style="padding:7px 10px;color:#444;line-height:1.5;vertical-align:top">Checks whether the action worked, quickly. A customer who is not responding after 7 days should not have to wait 30 days for someone to notice.</td>
            </tr>
          </tbody>
        </table>
      </div>

    </div>
    </div>
    """, unsafe_allow_html=True)

    # HOW IT WORKS — native Streamlit rendering
    st.markdown('<div style="height:8px"></div>', unsafe_allow_html=True)

    with st.container():
        st.markdown('<p style="font-size:10px;font-weight:500;color:#888;letter-spacing:0.6px;margin-bottom:4px">HOW IT WORKS</p>', unsafe_allow_html=True)

        flow_steps = [
            ("📡", "Behavioural signals", "Credit usage, income, payments, bureau, stress indicators, engagement"),
            ("⚖️", "Risk scoring", "Transparent weighted score — every factor visible, nothing hidden"),
            ("🗂️", "Customer segmentation", "Temporarily displaced, Genuinely distressed, Gradually weakening, Healthy"),
            ("✅", "Governed intervention", "Pre-approved action with full approval trail — a person always decides"),
            ("🔄", "Outcome monitoring", "7-day, 14-day, and 30-day signal checks — completed is never a terminal state"),
        ]

        for i, (icon, title, desc) in enumerate(flow_steps):
            col_icon, col_text = st.columns([1, 8])
            with col_icon:
                st.markdown(f'<div style="width:32px;height:32px;border-radius:50%;background:#E6F1FB;display:flex;align-items:center;justify-content:center;font-size:16px;margin-top:4px">{icon}</div>', unsafe_allow_html=True)
            with col_text:
                st.markdown(f'<div style="background:#F7F7F5;border-radius:6px;padding:8px 12px;margin-bottom:2px"><span style="font-size:12px;font-weight:500;color:#1B3A6B">{title}</span><br><span style="font-size:11px;color:#888">{desc}</span></div>', unsafe_allow_html=True)
            if i < len(flow_steps) - 1:
                st.markdown('<div style="width:2px;height:10px;background:#E0E4EC;margin-left:15px;margin-bottom:2px"></div>', unsafe_allow_html=True)

    st.markdown('<div style="height:16px"></div>', unsafe_allow_html=True)

    # WHAT IT DOES NOT DO
    st.markdown('<p style="font-size:10px;font-weight:500;color:#888;letter-spacing:0.6px;margin-bottom:4px">WHAT THIS TOOL DOES NOT DO</p>', unsafe_allow_html=True)

    dont_items = [
        "Does not automatically contact customers",
        "Does not make lending or credit decisions",
        "Does not modify loan terms automatically",
        "Does not replace the relationship manager",
        "Does not use a black-box AI model",
        "Does not bypass compliance or legal approval",
    ]

    col_a, col_b = st.columns(2)
    for i, item in enumerate(dont_items):
        col = col_a if i % 2 == 0 else col_b
        with col:
            st.markdown(f'<div style="display:flex;align-items:flex-start;gap:7px;font-size:11px;color:#555;background:#F7F7F5;padding:7px 10px;border-radius:6px;margin-bottom:5px;line-height:1.4"><span style="color:#A32D2D;font-weight:500;flex-shrink:0">✕</span>{item}</div>', unsafe_allow_html=True)

    st.markdown("""
    <div style="margin-top:8px;background:#F0F4FA;border-left:3px solid #1B3A6B;padding:9px 12px;border-radius:0 6px 6px 0;font-size:11px;color:#333;line-height:1.6">
      Every recommendation is rules-based and fully auditable. A person always makes the
      final call. This keeps the tool aligned with OSFI model governance expectations and
      ensures banks stay in control of every customer interaction.
      Every input combination can be tested and verified in advance. There are no probabilistic outputs to evaluate.
    </div>
    <div style="margin-top:14px;font-size:11px;color:#999;border-top:0.5px solid #eee;padding-top:12px;line-height:1.7">
      Built for product managers and relationship managers in retail banking.
      All customer data in this demo is entirely synthetic.
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([2, 1, 2])
    with col2:
        if st.button("Enter InterventIQ →", use_container_width=True, type="primary"):
            st.session_state.onboarded = True
            st.rerun()
    st.stop()


# ══════════════════════════════════════════════════════════════
# MAIN APP (shown after onboarding)
# ══════════════════════════════════════════════════════════════

trend_key = st.session_state.trend
metrics = PORTFOLIO_METRICS[trend_key]
splits = BAND_SPLITS[trend_key]

# ── NAV BAR ───────────────────────────────────────────────────
col_logo, col_nav, col_trend = st.columns([3, 3, 2])
with col_logo:
    st.markdown("""
    <div style="padding:10px 0 12px;border-bottom:1px solid #E0E4EC;margin-bottom:16px">
      <span class="iq-logo">Intervent<em>IQ</em>
        <span class="iq-logo-sub">Early intervention decision support</span>
      </span>
    </div>""", unsafe_allow_html=True)

with col_nav:
    view_choice = st.radio("View", ["Portfolio", "Customer drill-down"],
                           horizontal=True, label_visibility="collapsed", key="view_radio")
    st.session_state.view = "portfolio" if view_choice == "Portfolio" else "drill"

with col_trend:
    trend_choice = st.radio("Trend", ["M/M", "W/W"], horizontal=True, key="trend_radio")
    st.session_state.trend = "mom" if trend_choice == "M/M" else "wow"
    trend_key = st.session_state.trend
    metrics = PORTFOLIO_METRICS[trend_key]
    splits = BAND_SPLITS[trend_key]

st.markdown('<hr style="border:none;border-top:0.5px solid #E0E4EC;margin:0 0 16px">', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
# PORTFOLIO VIEW
# ══════════════════════════════════════════════════════════════
if st.session_state.view == "portfolio":

    main_col, queue_col = st.columns([3, 1.1])

    with main_col:
        st.markdown('<div class="iq-sec-lbl">PORTFOLIO OVERVIEW</div>', unsafe_allow_html=True)
        m1, m2, m3, m4 = st.columns(4)
        for col, label, val, chg, chg_color in [
            (m1, "Total book at risk",    metrics["book_at_risk"], metrics["book_chg"],   "#A32D2D"),
            (m2, "Customers flagged",     metrics["flagged"],      metrics["flagged_chg"],"#A32D2D"),
            (m3, "% portfolio at risk",   metrics["pct_risk"],     metrics["pct_chg"],    "#712B13"),
            (m4, "New flags this period", metrics["new_flags"],    metrics["flags_chg"],  "#A32D2D"),
        ]:
            with col:
                st.markdown(f"""
                <div class="iq-metric">
                  <div class="iq-metric-lbl">{label}</div>
                  <div class="iq-metric-val" style="color:{chg_color}">{val}</div>
                  <div class="iq-metric-chg" style="color:{chg_color}">{chg}</div>
                </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div class="iq-sec-lbl">RISK BAND DISTRIBUTION</div>', unsafe_allow_html=True)
        b1, b2, b3, b4 = st.columns(4)
        for col, band, label, count, pct in [
            (b1, "green",  "Low risk",      "13,784", "91.7% of portfolio"),
            (b2, "amber",  "Early warning", "623",     "4.1% of portfolio"),
            (b3, "orange", "Act now",       "412",     "2.7% of portfolio"),
            (b4, "red",    "Urgent",        "212",     "1.4% of portfolio"),
        ]:
            with col:
                cfg = BAND_CONFIG[band]
                st.markdown(f"""
                <div class="iq-band" style="background:{cfg['bg']}">
                  <div class="iq-band-lbl" style="color:{cfg['color']}">{label}</div>
                  <div class="iq-band-n" style="color:{cfg['color']}">{count}</div>
                  <div class="iq-band-pct">{pct}</div>
                  <div class="iq-band-split" style="color:#666">{splits[band]}</div>
                </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div class="iq-sec-lbl">INTERVENTION PIPELINE & OUTCOMES</div>', unsafe_allow_html=True)
        cols = st.columns(7)
        for i, (key, cfg) in enumerate(OUTCOME_PIPELINE.items()):
            with cols[i]:
                st.markdown(f"""
                <div class="iq-op-cell" style="background:{cfg['bg']}">
                  <div class="iq-op-n" style="color:{cfg['color']}">{cfg['n']}</div>
                  <div class="iq-op-lbl">{cfg['label']}</div>
                </div>""", unsafe_allow_html=True)
        st.markdown("""
        <div style="margin-top:8px;font-size:11px;color:#888">
          <span style="color:#A32D2D;font-weight:500">2 deteriorated</span> → re-escalated to higher tier ·
          <span style="color:#3B6D11;font-weight:500">intervention effectiveness: 73%</span>
          (11 of 15 outcomes resolved)
        </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div class="iq-sec-lbl">PORTFOLIO RISK TREND</div>', unsafe_allow_html=True)
        st.plotly_chart(build_trend_chart(trend_key), use_container_width=True, config={"displayModeBar": False})

        st.markdown('<div class="iq-sec-lbl">RISK BY CUSTOMER SEGMENT</div>', unsafe_allow_html=True)
        st.markdown("""
        <div class="iq-seg-row" style="background:#F7F7F5;border-radius:6px 6px 0 0;
             font-size:10px;font-weight:500;color:#888">
          <div>Segment</div><div>Distribution</div><div>At risk</div>
          <div>Total</div><div>% at risk</div><div>vs M-1</div>
        </div>""", unsafe_allow_html=True)
        for row in SEGMENT_TABLE:
            chg_c = "#A32D2D" if "▲" in row["vs"] else "#3B6D11"
            st.markdown(f"""
            <div class="iq-seg-row" style="background:white;border:0.5px solid #eee">
              <div style="font-size:12px;font-weight:500">{row['segment']}</div>
              <div><div style="height:4px;background:#ECEAE3;border-radius:2px;overflow:hidden">
                <div style="width:{row['bar']}%;height:100%;background:{row['bar_color']};border-radius:2px"></div>
              </div></div>
              <div style="font-size:11px;font-family:monospace">{row['at_risk']}</div>
              <div style="font-size:11px;font-family:monospace">{row['total']}</div>
              <div style="font-size:11px;font-weight:500;color:{row['pct_color']}">{row['pct']}%</div>
              <div style="font-size:11px;font-family:monospace;color:{chg_c}">{row['vs']}</div>
            </div>""", unsafe_allow_html=True)

    with queue_col:
        st.markdown("""
        <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:8px">
          <span style="font-size:12px;font-weight:500">Intervention queue</span>
          <span style="font-size:11px;color:#0C447C;background:#E6F1FB;
                padding:2px 8px;border-radius:10px;font-weight:500">47 pending</span>
        </div>""", unsafe_allow_html=True)

        q_filter = st.radio("Filter", ["All", "Urgent", "Act", "Watch", "Due checks"],
                            horizontal=True, label_visibility="collapsed", key="q_filter_radio")
        filtered = [q for q in QUEUE_DATA if (
            q_filter == "All" or
            (q_filter == "Urgent" and q["band"] == "red") or
            (q_filter == "Act" and q["band"] == "orange") or
            (q_filter == "Watch" and q["band"] == "amber") or
            (q_filter == "Due checks" and q["status"] in ["chk-7", "chk-14"])
        )]

        for q in filtered:
            seg = q["seg"]
            st_cfg = STATUS_CONFIG[q["status"]]
            band_cfg = BAND_CONFIG[q["band"]]
            ap = APPROVERS[seg]
            own = (q["owner"]["name"] + " · " + q["owner"]["title"]) if q["owner"] else "Unassigned"
            own_color = "#888" if not q["owner"] else "#555"
            days_txt = "Flagged today" if q["days_flagged"] == 0 else f"Flagged {q['days_flagged']}d ago"
            seg_def = SEGMENT_DEFINITIONS[seg]

            st.markdown(f"""
            <div class="iq-qi">
              <div style="display:flex;justify-content:space-between;align-items:center">
                <span class="iq-qi-id">{q['id']} · {q['cust_seg']}</span>
                <span style="font-size:13px;font-weight:500;color:{score_color(q['score'])}">{q['score']}</span>
              </div>
              <div class="iq-qi-seg" title="{seg_def['definition']}">{seg_def['name']} ℹ</div>
              <div class="iq-qi-action">{q['action']}</div>
              <div style="display:flex;gap:4px;margin:4px 0;flex-wrap:wrap">
                {pill(band_cfg["label"], band_cfg["color"], band_cfg["bg"])}
                {pill(st_cfg["label"], st_cfg["color"], st_cfg["bg"])}
              </div>
              <div style="display:flex;justify-content:space-between;align-items:center">
                <span class="iq-qi-owner" style="color:{own_color}">{own}</span>
                <span style="font-size:10px;color:#aaa">{days_txt}</span>
              </div>
              <div class="iq-qi-appr">
                {appr_dot_html(seg)} {ap['strategy']} · Approved by {', '.join(ap['approvers'])}
              </div>
            </div>""", unsafe_allow_html=True)

            if st.button(f"Open {q['id']}", key=f"open_{q['id']}", use_container_width=True):
                st.session_state.selected_customer = q["id"]
                st.session_state.view = "drill"
                st.rerun()


# ══════════════════════════════════════════════════════════════
# DRILL-DOWN VIEW
# ══════════════════════════════════════════════════════════════
elif st.session_state.view == "drill":

    if st.button("← Back to portfolio"):
        st.session_state.view = "portfolio"
        st.rerun()

    selected_id = st.session_state.selected_customer
    q = next((x for x in QUEUE_DATA if x["id"] == selected_id), QUEUE_DATA[0])

    sig_key = f"signals_{q['id']}"
    if sig_key not in st.session_state:
        st.session_state[sig_key] = dict(q["signals"])

    left_col, main_col = st.columns([1, 2.5])

    with left_col:
        st.markdown(f"""
        <div style="margin-bottom:14px;padding-bottom:12px;border-bottom:0.5px solid #E0E4EC">
          <div style="font-size:16px;font-weight:500;color:#1B3A6B">{q['id']}</div>
          <div style="font-size:12px;color:#888">{q['cust_seg']} · LOC · $18,500 limit</div>
        </div>""", unsafe_allow_html=True)

        s = st.session_state[sig_key]

        st.markdown('<div class="iq-sec-lbl">UTILISATION TREND</div>', unsafe_allow_html=True)
        s["util1"] = st.slider("M-2", 0, 100, s["util1"], key=f"u1_{q['id']}")
        s["util2"] = st.slider("M-1", 0, 100, s["util2"], key=f"u2_{q['id']}")
        s["util3"] = st.slider("M",   0, 100, s["util3"], key=f"u3_{q['id']}")

        st.markdown('<div class="iq-sec-lbl">INCOME PATTERN</div>', unsafe_allow_html=True)
        s["income_gap"]    = st.slider("Income gap (days)", 0, 90,  s["income_gap"],  key=f"gap_{q['id']}")
        s["income_drop"]   = st.slider("Income drop %",     0, 100, s["income_drop"], key=f"drop_{q['id']}")
        s["source_change"] = st.checkbox("Income source changed", s["source_change"], key=f"sc_{q['id']}")

        st.markdown('<div class="iq-sec-lbl">PAYMENT & BUREAU</div>', unsafe_allow_html=True)
        pay_opts   = ["full", "partial", "minimum", "missed"]
        pay_labels = ["Full balance", "Partial", "Minimum only", "Missed"]
        pay_idx    = pay_opts.index(s["payment"]) if s["payment"] in pay_opts else 2
        s["payment"] = pay_opts[st.selectbox("Payment behaviour", pay_labels, index=pay_idx, key=f"pay_{q['id']}")]

        bur_opts   = ["improved", "stable", "minor-decline", "major-decline"]
        bur_labels = ["Improved", "Stable", "Minor decline", "Major decline"]
        bur_idx    = bur_opts.index(s["bureau"]) if s["bureau"] in bur_opts else 2
        s["bureau"] = bur_opts[st.selectbox("Bureau signal", bur_labels, index=bur_idx, key=f"bur_{q['id']}")]

        st.markdown('<div class="iq-sec-lbl">STRESS & ENGAGEMENT</div>', unsafe_allow_html=True)
        s["payday"] = st.checkbox("Payday loan detected", s["payday"], key=f"pd_{q['id']}")
        s["nsf"]    = st.slider("NSF incidents", 0, 5, s["nsf"], key=f"nsf_{q['id']}")
        eng_opts    = ["daily", "weekly", "monthly", "none"]
        eng_labels  = ["Daily logins", "Weekly logins", "Monthly logins", "No logins"]
        eng_idx     = eng_opts.index(s["engagement"]) if s["engagement"] in eng_opts else 1
        s["engagement"] = eng_opts[st.selectbox("App engagement", eng_labels, index=eng_idx, key=f"eng_{q['id']}")]
        s["inbound"] = st.checkbox("Proactive inbound contact", s["inbound"], key=f"inb_{q['id']}")

        st.markdown('<div class="iq-sec-lbl">RELATIONSHIP DEPTH</div>', unsafe_allow_html=True)
        rel_opts   = ["low", "medium", "high"]
        rel_labels = ["Savings < credit limit", "Savings 1–2× limit", "Savings > 2× limit (Wealthy Revolver)"]
        rel_idx    = rel_opts.index(s["rel_depth"]) if s["rel_depth"] in rel_opts else 0
        s["rel_depth"] = rel_opts[st.selectbox("Relationship depth", rel_labels, index=rel_idx, key=f"rel_{q['id']}")]

    with main_col:
        result    = analyse_customer(s)
        composite = result["composite"]
        band      = result["band"]
        seg       = result["segment"]

        band_cfg  = BAND_CONFIG[band]
        seg_def   = SEGMENT_DEFINITIONS[seg]
        ap        = APPROVERS[seg]
        st_cfg    = STATUS_CONFIG[q["status"]]
        dl        = ap["days_left"]

        # 1. Intervention card
        tier_label = "Pre-approved" if seg != "distressed" else "Approval required"
        tier_color = "#27500A" if seg != "distressed" else "#712B13"
        tier_bg    = "#EAF3DE" if seg != "distressed" else "#FAECE7"

        st.markdown(f"""
        <div class="iq-int-card" style="background:{band_cfg['bg']};border-color:{band_cfg['color']}">
          <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:8px">
            <div>
              <div class="iq-int-action" style="color:{band_cfg['color']}">{ACTIONS[seg]}</div>
              <div class="iq-int-timeline">{TIMELINES[seg]}</div>
            </div>
            <div style="display:flex;flex-direction:column;align-items:flex-end;gap:4px">
              {pill(band_cfg["label"], band_cfg["color"], band_cfg["bg"])}
              {pill(tier_label, tier_color, tier_bg)}
              {pill(st_cfg["label"], st_cfg["color"], st_cfg["bg"])}
            </div>
          </div>
          <div class="iq-appr-block">
            <div class="iq-appr-title">Action strategy: {ap['strategy']}</div>
            <div style="font-size:10px;color:#888;margin-bottom:5px">Approved by</div>
            <div style="margin-bottom:6px">
              {''.join(f'<span class="iq-approver-tag">{a}</span>' for a in ap['approvers'])}
            </div>
            <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:6px">
              <span style="font-size:10px;color:#666">Approved {ap['date']} · Valid to {ap['expiry']}</span>
              {appr_validity_pill(dl)}
            </div>
            {'<div style="margin-top:6px;padding-top:6px;border-top:0.5px solid #eee">' + pill("IFRS 9 — F&A review required before execution", "#712B13", "#FAECE7") + '</div>' if SICR_RISK[seg] else ''}
          </div>
        </div>""", unsafe_allow_html=True)

        # 2. Segment + Score
        col_seg, col_score = st.columns(2)
        with col_seg:
            sc_col = score_color(composite)
            conf_dots = "".join([
                f'<span style="display:inline-block;width:20%;height:3px;border-radius:2px;'
                f'background:{"#1B3A6B" if i < 2 else "#E0E4EC"};margin-right:3px"></span>'
                for i in range(3)
            ])
            st.markdown(f"""
            <div class="iq-oc">
              <div class="iq-oc-lbl">CUSTOMER SEGMENT</div>
              <div style="font-size:14px;font-weight:500;margin-bottom:4px">{seg_def['name']}</div>
              <div style="font-size:11px;color:#888;line-height:1.5">{seg_def['definition']}</div>
            </div>""", unsafe_allow_html=True)

        with col_score:
            sc = composite
            sc_col = score_color(sc)
            st.markdown(f"""
            <div class="iq-oc">
              <div class="iq-oc-lbl">RISK SIGNAL SCORE</div>
              <div style="font-size:32px;font-weight:500;color:{sc_col};line-height:1">{sc}</div>
              <div style="height:5px;background:#ECEAE3;border-radius:3px;overflow:hidden;margin:7px 0 4px">
                <div style="width:{sc}%;height:100%;background:{sc_col};border-radius:3px"></div>
              </div>
              <div style="display:flex;justify-content:space-between;font-size:9px;color:#aaa;font-family:monospace">
                <span>Low</span><span>Watch</span><span>Act</span><span>Urgent</span>
              </div>
              <div style="margin-top:10px">
                <div class="iq-oc-lbl">CONFIDENCE</div>
                <div style="display:flex;align-items:center;gap:6px">
                  {conf_dots}
                  <span style="font-size:11px;color:#0C447C;font-weight:500">High</span>
                </div>
              </div>
            </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # 3. NEW — Segment rationale
        rationale = SEGMENT_RATIONALE[seg]
        reasons_html = "".join([
            f'<div class="iq-rationale-point"><span style="color:#1B3A6B;font-weight:500;flex-shrink:0">{icon}</span><span>{text}</span></div>'
            for icon, text in rationale["reasons"]
        ])
        not_because_html = ""
        if rationale["not_because"]:
            not_because_html = f"""
            <div class="iq-rationale-not">
              <div style="font-size:10px;font-weight:500;color:#888;margin-bottom:5px;letter-spacing:0.4px">WHY NOT ANOTHER SEGMENT</div>
              {rationale["not_because"]}
            </div>"""

        st.markdown(f"""
        <div class="iq-oc" style="margin-bottom:12px">
          <div class="iq-oc-lbl">WHY THIS SEGMENT</div>
          <div class="iq-rationale">
            <div style="font-size:10px;font-weight:500;color:#1B3A6B;letter-spacing:0.4px;margin-bottom:8px">
              SIGNALS DRIVING CLASSIFICATION
            </div>
            {reasons_html}
          </div>
          {not_because_html}
        </div>""", unsafe_allow_html=True)

        # 4. NEW — Signals considered table
        sig_rows = SIGNAL_TABLE.get(seg, [])
        sig_rows_html = ""
        for row in sig_rows:
            ic = impact_colors.get(row["impact"], ("#888", "#F7F7F5"))
            dir_icon = direction_icons.get(row["direction"], "—")
            dir_color = "#A32D2D" if row["direction"] == "Negative" else "#27500A" if row["direction"] == "Positive" else "#888"
            sig_rows_html += f"""
            <tr>
              <td>{row['signal']}</td>
              <td>{row['value']}</td>
              <td style="color:{dir_color};font-weight:500">{dir_icon}</td>
              <td><span style="font-size:10px;font-weight:500;color:{ic[0]};background:{ic[1]};
                   padding:2px 7px;border-radius:10px">{row['impact']}</span></td>
            </tr>"""

        st.markdown(f"""
        <div class="iq-oc" style="margin-bottom:12px">
          <div class="iq-oc-lbl">SIGNALS CONSIDERED</div>
          <table class="iq-sig-tbl">
            <thead>
              <tr>
                <th>Signal</th><th>Status</th><th>Direction</th><th>Impact</th>
              </tr>
            </thead>
            <tbody>{sig_rows_html}</tbody>
          </table>
        </div>""", unsafe_allow_html=True)

        # 5. NEW — Mitigating factors + Data limitations (side by side)
        mit_col, lim_col = st.columns(2)
        with mit_col:
            factors = MITIGATING_FACTORS.get(seg, [])
            factors_html = "".join([
                f'<div class="iq-mitigating"><span style="flex-shrink:0">✓</span><span>{f}</span></div>'
                for f in factors
            ])
            st.markdown(f"""
            <div class="iq-oc" style="margin-bottom:12px;height:100%">
              <div class="iq-oc-lbl">MITIGATING FACTORS</div>
              {factors_html if factors_html else '<div style="font-size:12px;color:#888">No mitigating factors identified.</div>'}
            </div>""", unsafe_allow_html=True)

        with lim_col:
            limits = DATA_LIMITATIONS.get(seg, [])
            limits_html = "".join([
                f'<div class="iq-limitation"><span style="flex-shrink:0">⚠</span><span>{l}</span></div>'
                for l in limits
            ])
            st.markdown(f"""
            <div class="iq-oc" style="margin-bottom:12px;height:100%">
              <div class="iq-oc-lbl">DATA LIMITATIONS</div>
              <div style="font-size:10px;color:#888;margin-bottom:7px">
                Signals not available — classification may be incomplete
              </div>
              {limits_html}
            </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # 6. Outcome checkpoints
        chks = CHECKPOINTS.get(seg)
        if chks:
            cc1, cc2, cc3 = st.columns(3)
            st.markdown(f"""
            <div class="iq-oc" style="margin-bottom:12px">
              <div class="iq-oc-lbl">OUTCOME MONITORING CHECKPOINTS</div>
              <div style="font-size:11px;color:#666;margin-bottom:10px">
                Signal-based checks — re-escalate immediately if any checkpoint shows deterioration.
              </div>""", unsafe_allow_html=True)
            for col, label, desc, color, bg, border in [
                (cc1, "7d",  chks["7d"],  "#633806", "#FAEEDA", "#EF9F27"),
                (cc2, "14d", chks["14d"], "#712B13", "#FAECE7", "#F0997B"),
                (cc3, "30d", chks["30d"], "#0C447C", "#E6F1FB", "#85B7EB"),
            ]:
                with col:
                    st.markdown(f"""
                    <div class="iq-chk" style="background:{bg};border-color:{border}">
                      <div class="iq-chk-n" style="color:{color}">{label}</div>
                      <div class="iq-chk-lbl">{desc[:35]}...</div>
                    </div>""", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # 7. Ownership & activity
        own_person = q["owner"]
        st.markdown(f"""
        <div class="iq-oc" style="margin-bottom:12px">
          <div class="iq-oc-lbl">OWNERSHIP & ACTIVITY</div>
          <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:12px">
            {'<div style="display:flex;align-items:center;gap:8px"><div class="iq-avatar">' + own_person["initials"] + '</div><div><div style="font-size:13px;font-weight:500">' + own_person["name"] + '</div><div style="font-size:11px;color:#888">' + own_person["title"] + '</div></div></div>' if own_person else '<div style="font-size:12px;color:#888">👤 Unassigned — action required</div>'}
            {pill(st_cfg['label'], st_cfg['color'], st_cfg['bg'])}
          </div>
          <div style="border-top:0.5px solid #eee;padding-top:10px">
            <div class="iq-oc-lbl">ACTIVITY TIMELINE</div>
            {render_timeline(q['timeline'])}
          </div>
        </div>""", unsafe_allow_html=True)

        # 8. Plain-language explanation
        expl_fn   = EXPLANATIONS[seg]
        expl_text = expl_fn(s["util3"], s["income_gap"], s["inbound"])
        st.markdown(f"""
        <div class="iq-expl" style="margin-bottom:12px">
          <div class="iq-oc-lbl" style="margin-bottom:6px">PLAIN-LANGUAGE EXPLANATION</div>
          {expl_text}
        </div>""", unsafe_allow_html=True)

        # 9. Signal breakdown
        st.markdown(f"""
        <div class="iq-oc" style="margin-bottom:12px">
          <div class="iq-oc-lbl">SIGNAL BREAKDOWN</div>
          {render_signal_breakdown(result['signal_breakdown'])}
        </div>""", unsafe_allow_html=True)

        # 10. Recommended intervention
        st.markdown(f"""
        <div class="iq-oc">
          <div class="iq-oc-lbl">RECOMMENDED INTERVENTION</div>
          <div style="font-size:13px;color:#1A1A1A;line-height:1.6;margin-top:4px">
            {INTERVENTIONS[seg]}
          </div>
        </div>""", unsafe_allow_html=True)