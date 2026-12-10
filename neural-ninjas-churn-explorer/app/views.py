"""HTML/CSS builders that reproduce the Stitch designs (pure functions, no Streamlit)."""
import numpy as np
import pandas as pd

from .churn_lib import ADDON_COLS, BAND_ORDER, churn_rate_by, risk_group, welch_test

RED, AMBER, BLUE, GREEN = "#e11d48", "#b45309", "#4f46e5", "#059669"
CONTRACTS = ["Month-to-month", "One year", "Two year"]


def _h(html):
    """Collapse to one line (markdown-safe) and escape $ (avoids LaTeX rendering)."""
    return "".join(line.strip() for line in html.strip().splitlines()).replace("$", "&#36;")


def money(x, dec=0):
    return f"${x:,.{dec}f}"


def tone(rate):
    return RED if rate >= 35 else (AMBER if rate >= 20 else BLUE)


def risk_badge(group):
    cls = {"High": "b-red", "Medium": "b-amber", "Low": "b-green"}[group]
    rng = {"High": "\u2265 60%", "Medium": "30\u201359%", "Low": "&lt; 30%"}[group]
    return f'<span class="badge {cls}">{group.upper()} RISK ({rng})</span>'


CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Geist:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
:root{
  --ink:#1e1b4b; --muted:#5b5a7a; --card:#ffffff; --line:#e7e4f6;
  --indigo:#4f46e5; --violet:#7c3aed; --magenta:#db2777; --rose:#e11d48;
  --amber:#b45309; --green:#059669;
  --grad:linear-gradient(135deg,#4f46e5 0%,#7c3aed 50%,#db2777 100%);
  --hero:linear-gradient(140deg,#1e1b4b 0%,#4c1d95 55%,#831843 100%);
}
html, body, .stApp {font-family:'Geist',system-ui,sans-serif; color:var(--ink);}
.stApp {
  background:
    radial-gradient(1100px 560px at 100% -8%, #ece6ff 0%, rgba(236,230,255,0) 55%),
    radial-gradient(900px 520px at -8% 112%, #ffe1ef 0%, rgba(255,225,239,0) 52%),
    #f6f6ff;
}
header[data-testid="stHeader"] {background:transparent;}
#MainMenu, footer {visibility:hidden;}
.block-container {padding-top:1.3rem; max-width:1480px;}

/* ---------- sidebar: dark gradient + glass cards ---------- */
section[data-testid="stSidebar"] {background:var(--hero); border-right:1px solid rgba(255,255,255,.08);}
section[data-testid="stSidebar"] .lab {color:#c4b5fd;}
section[data-testid="stSidebar"] .sub, section[data-testid="stSidebar"] .mono,
section[data-testid="stSidebar"] .row {color:#e9e7ff;}
section[data-testid="stSidebar"] .hd {color:#fff;}
section[data-testid="stSidebar"] .card, section[data-testid="stSidebar"] .side .card {
  background:rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.15);
  backdrop-filter:blur(8px); box-shadow:none; border-radius:14px; padding:12px 14px; margin-bottom:10px;}
section[data-testid="stSidebar"] .card:hover {transform:none; box-shadow:0 10px 26px -18px rgba(0,0,0,.6);}
section[data-testid="stSidebar"] div[role="radiogroup"] * {color:#ece9ff !important;}
section[data-testid="stSidebar"] div[role="radiogroup"] label {
  padding:7px 10px; border-radius:10px; margin:1px 0; transition:background .15s ease;}
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {background:rgba(255,255,255,.1);}

/* ---------- content cards ---------- */
div[data-testid="stVerticalBlockBorderWrapper"] {
  background:var(--card); border-radius:16px; border:1px solid var(--line);
  box-shadow:0 1px 2px rgba(30,27,75,.04), 0 16px 34px -22px rgba(79,70,229,.30);
  transition:transform .18s ease, box-shadow .18s ease;}
div[data-testid="stVerticalBlockBorderWrapper"]:hover {
  transform:translateY(-2px); box-shadow:0 1px 2px rgba(30,27,75,.05), 0 24px 46px -24px rgba(124,58,237,.45);}

/* ---------- buttons ---------- */
.stButton > button, .stDownloadButton > button {border-radius:11px; font-weight:600; transition:all .15s ease;}
.stButton > button:hover, .stDownloadButton > button:hover {transform:translateY(-1px);}
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] {
  background:var(--grad); border:none; color:#fff;
  box-shadow:0 12px 26px -12px rgba(124,58,237,.7);}
.stButton > button[kind="primary"]:hover {filter:brightness(1.08);}

/* ---------- metric widgets ---------- */
div[data-testid="stMetric"] {
  background:var(--card); border:1px solid var(--line); border-radius:14px; padding:14px 16px;
  box-shadow:0 14px 30px -24px rgba(79,70,229,.6);}
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
  color:var(--indigo); font-family:'Space Grotesk',sans-serif; font-weight:700;}

/* ---------- tabs ---------- */
.stTabs [data-baseweb="tab-list"] {gap:6px;}
.stTabs [data-baseweb="tab"] {border-radius:10px 10px 0 0; font-weight:600;}
.stTabs [aria-selected="true"] {color:var(--violet);}

.mono {font-family:'JetBrains Mono',monospace;}
.lab {font-family:'JetBrains Mono',monospace; font-size:11px; letter-spacing:.04em; text-transform:uppercase; color:var(--muted); font-weight:500;}
.hd {font-family:'Space Grotesk',sans-serif; font-weight:600; color:var(--ink); letter-spacing:-.01em;}
.card {background:var(--card); border:1px solid var(--line); border-radius:14px; padding:16px;
  transition:transform .18s ease, box-shadow .18s ease;}
.card:hover {transform:translateY(-3px); box-shadow:0 20px 38px -22px rgba(124,58,237,.5);}
.card.flat {background:linear-gradient(135deg,#f4f2ff 0%,#fdf1f7 100%); border-color:#ece7fb;}
.card.flat:hover {transform:none; box-shadow:none;}
.sub {font-size:12px; color:var(--muted); line-height:16px;}
.big {font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:36px; line-height:42px; letter-spacing:-.03em;
  background:var(--grad); -webkit-background-clip:text; background-clip:text; color:transparent;}
.row {display:flex; justify-content:space-between; align-items:center; gap:8px;}
.badge {font-family:'JetBrains Mono',monospace; font-size:11px; font-weight:600; letter-spacing:.04em; padding:3px 9px; border-radius:999px; border:1px solid; white-space:nowrap;}
.b-red {background:#fff1f3; color:#be123c; border-color:#fecdd3;}
.b-amber {background:#fef3c7; color:#b45309; border-color:#fde68a;}
.b-green {background:#d1fae5; color:#047857; border-color:#a7f3d0;}
.b-blue {background:#eef2ff; color:#4338ca; border-color:#c7d2fe;}
.hrow {margin:12px 0;}
.hrow .top {display:flex; justify-content:space-between; align-items:baseline; font-size:13px;}
.bar {height:12px; background:#eef0ff; border-radius:999px; overflow:hidden; margin-top:4px;}
.bar > div {height:100%; border-radius:999px; box-shadow:0 2px 8px -2px rgba(79,70,229,.5);}
.vgrid {display:grid; grid-template-columns:repeat(4,1fr); gap:10px; margin-top:12px;}
.vcol {text-align:center; font-size:12px;}
.track {height:150px; background:linear-gradient(180deg,#eef0ff,#f7f0fb); border-radius:10px; display:flex; align-items:flex-end; margin:6px 0;}
.track > div {width:100%; border-radius:10px 10px 0 0;}
.note {margin-top:12px; padding:10px 12px; background:linear-gradient(135deg,#f4f2ff,#fdf1f7); border-radius:10px; font-size:12px; color:#3a3560; line-height:17px;}
.note.red {background:#fff1f3; color:#9f1239;}
.prow {display:flex; justify-content:space-between; align-items:center; padding:10px 12px; margin:8px 0; border-radius:10px; background:linear-gradient(135deg,#f4f2ff,#fdf1f7); font-size:14px;}
table.mx {width:100%; border-collapse:collapse; font-size:12px; margin-top:10px;}
table.mx th {font-family:'JetBrains Mono',monospace; font-size:11px; text-transform:uppercase; color:var(--muted); text-align:left; padding:8px; border-bottom:2px solid #e7e4f6;}
table.mx td {padding:8px; border-bottom:1px solid #f0eefb; vertical-align:top;}
table.mx td.hot {background:#fff1f3;}
.rx {background:var(--hero); color:#edf0ff; border-radius:18px; padding:22px; margin-top:8px;
  box-shadow:0 26px 56px -30px rgba(76,29,149,.8);}
.rxgrid {display:grid; grid-template-columns:repeat(3,1fr); gap:12px; margin-top:12px;}
.rxc {background:rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.14); border-radius:14px; padding:14px; font-size:13px; line-height:19px;}
.rxc b {font-family:'Space Grotesk',sans-serif; font-size:15px; color:#fff; display:block; margin-bottom:6px;}
.kpi {position:relative; overflow:hidden;}
.kpi::before {content:""; position:absolute; top:0; left:0; right:0; height:4px; background:var(--grad);}
.kpi .sub {margin-top:4px;}
.split {display:flex; height:7px; border-radius:999px; overflow:hidden; margin-top:10px;}
.pbar {position:relative; height:12px; border-radius:999px; background:#eef0ff; margin:14px 0 4px;}
.pbar .f {height:100%; border-radius:999px; background:linear-gradient(90deg,#4f46e5,#db2777,#e11d48);}
.pbar .m {position:absolute; top:-3px; width:2px; height:18px; background:var(--ink);}
.offer {border-left:4px solid var(--indigo); background:linear-gradient(135deg,#f4f2ff,#fdf1f7); border-radius:12px; padding:12px 14px; margin:10px 0; font-size:13px; line-height:19px;}
.offer .t {font-family:'Space Grotesk',sans-serif; font-weight:600; font-size:16px; margin:2px 0 4px;}
.dgrid {display:grid; grid-template-columns:repeat(3,1fr); gap:12px;}
.cbar {display:flex; align-items:center; gap:8px; margin:8px 0; font-size:13px;}
.cbar .nm {width:200px;}
.cbar .half {flex:1; height:12px; background:#f1eefb; position:relative; border-radius:999px;}
.cbar .half i {position:absolute; top:0; bottom:0; display:block; border-radius:999px;}
.side {font-size:13px;}
/* ---------- hero banners (header + page titles) ---------- */
.appbar {background:var(--hero); border-radius:18px; padding:20px 24px; margin-bottom:16px; color:#fff;
  box-shadow:0 26px 56px -32px rgba(76,29,149,.85);}
.appbar .brandline {font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:23px; letter-spacing:-.02em;
  background:linear-gradient(90deg,#c4b5fd,#f0abfc,#fbcfe8); -webkit-background-clip:text; background-clip:text; color:transparent;}
.appbar .sub {color:#d6d2ff;}
.appbar .badge {background:rgba(255,255,255,.12); color:#fff; border-color:rgba(255,255,255,.3);}
.hero-title {background:var(--hero); border:none; color:#fff;
  box-shadow:0 22px 48px -28px rgba(76,29,149,.85);}
.hero-title:hover {transform:none;}
.hero-title .lab {color:#c4b5fd;}
.hero-title .hd {color:#fff;}
.hero-title .badge {background:rgba(255,255,255,.14); color:#fff; border-color:rgba(255,255,255,.3);}
@media (max-width: 900px) {
  .block-container {padding-left:1rem; padding-right:1rem;}
  .dgrid, .rxgrid {grid-template-columns:1fr;}
}
</style>
"""


def sidebar_html(models, df, is_sample):
    rows = len(df)
    ds = "CLEANED DATASET · 7,032 ROWS"
    ds_note = '<span style="color:#027a48">&#9679; Validated · processed data</span>'
    f1 = models["metrics"]["Logistic regression"]["f1"]
    base = df.ChurnFlag.mean() * 100
    return _h(f"""
    <div class="side">
    <div class="brandline" style="font-size:22px;background:linear-gradient(90deg,#c4b5fd,#f0abfc,#fbcfe8);-webkit-background-clip:text;background-clip:text;color:transparent;font-family:'Space Grotesk',sans-serif;font-weight:700">NEURAL NINJAS</div>
    <div class="lab" style="margin-bottom:14px">Neural Ninjas · Churn Explorer</div>
    <div class="card"><div class="row lab"><span>Dataset</span><span style="color:#c4b5fd">{rows:,} rows</span></div>
    <div class="mono" style="font-size:12px;margin:4px 0;color:#e9e7ff">{ds}</div><div style="font-size:11px;color:#6ee7b7">&#9679; Validated · processed data</div></div>
    <div class="card"><div class="lab">Active model</div>
    <div style="font-weight:600;margin:4px 0;color:#fff">Balanced Logistic Reg + DT</div>
    <div class="mono" style="font-size:11px;color:#e9e7ff">Threshold 0.50 &middot; F1: {f1:.2f}</div></div>
    <div class="card"><div class="lab">Telemetry status</div>
    <div class="row" style="margin-top:6px"><span>Churn baseline</span><b style="color:#fb7185">{base:.2f}%</b></div>
    <div class="row"><span>High-risk cohort</span><b style="color:#fff">{models['tiers']['High']:,} accts</b></div></div>
    </div>""")


def header_html(st_version):
    return _h(f"""
    <div class="appbar"><div class="row">
    <div><div class="brandline">Who Is About to Leave?</div>
    <div class="sub" style="margin-top:2px">Telecom Churn Explorer &amp; Retention Prescriptions</div></div>
    <div style="display:flex;gap:8px"><span class="badge">SCIKIT-LEARN PIPELINE</span>
    <span class="badge">STREAMLIT {st_version}</span></div></div></div>""")


def page_title(kicker, title, tag=""):
    t = f'<span class="badge">{tag}</span>' if tag else ""
    return _h(f"""<div class="card hero-title" style="margin-bottom:14px"><div class="row">
    <div><div class="lab">{kicker}</div><div class="hd" style="font-size:24px">{title}</div></div>{t}</div></div>""")


# ----------------------------------------------------------------- Explorer
def kpi_cards(f, base_rate):
    n = len(f)
    ch = int(f.ChurnFlag.sum())
    ret = n - ch
    rate = ch / n * 100
    risk = f.loc[f.ChurnFlag == 1, "MonthlyCharges"].sum()
    bill = f.MonthlyCharges.sum()
    share = risk / bill * 100 if bill else 0
    one_in = f"Approximately 1 in {n / ch:.1f} customers leave" if ch else "No churn in this selection"
    delta = rate - base_rate
    dcls = "b-red" if delta > 1 else ("b-green" if delta < -1 else "b-blue")

    def card(label, value, sub, extra="", color="#131b2d"):
        return _h(f"""<div class="card kpi"><div class="lab">{label}</div>
        <div class="big" style="color:{color}">{value}</div><div class="sub">{sub}</div>{extra}</div>""")

    split = (f'<div class="split"><div style="width:{ret / n * 100:.1f}%;background:#2548e8"></div>'
             f'<div style="width:{ch / n * 100:.1f}%;background:#b9100b"></div></div>')
    return [
        card("Analyzed portfolio", f"{n:,}", f"{ret:,} retained &middot; {ch:,} churned", split),
        card("Overall churn rate", f"{rate:.2f}%", f"{one_in}",
             f'<div style="margin-top:8px"><span class="badge {dcls}">{delta:+.1f} pp vs all customers</span></div>',
             RED),
        card("Charges for observed churners", money(risk), f"Monthly charges recorded for churned customers<br>"
             f"Not a forecast of future losses", "", RED),
        card("Gross portfolio billings", money(bill), f"Total monthly billing in this selection<br>"
             f"Loss intensity: {share:.1f}% of MRR"),
    ]


def _hrows(d, col, order=None):
    rows = d.set_index(col)
    keys = [k for k in (order or rows.index) if k in rows.index]
    return rows, keys


def contract_html(f):
    d = churn_rate_by(f, "Contract")
    d["Churned"] = (d["ChurnRate"] / 100 * d["Customers"]).round().astype(int)
    rows, keys = _hrows(d, "Contract", CONTRACTS)
    mx = rows["ChurnRate"].max() or 1
    top = rows["ChurnRate"].idxmax()
    body = ""
    for k in keys:
        r = rows.loc[k]
        tag = ' <span class="badge b-red">HIGHEST RISK</span>' if k == top and len(keys) > 1 else ""
        body += f"""<div class="hrow"><div class="top"><span>{k}{tag}</span>
        <span><b style="color:{tone(r.ChurnRate)};font-size:16px">{r.ChurnRate:.1f}%</b>
        <small class="sub">&nbsp;{r.Churned:,} churned / {int(r.Customers):,} total</small></span></div>
        <div class="bar"><div style="width:{r.ChurnRate / mx * 100:.1f}%;background:{tone(r.ChurnRate)}"></div></div></div>"""
    note = ""
    if "Month-to-month" in rows.index and "Two year" in rows.index and rows.loc["Two year", "ChurnRate"] > 0:
        x = rows.loc["Month-to-month", "ChurnRate"] / rows.loc["Two year", "ChurnRate"]
        note = f'<div class="note"><b>Reading:</b> month-to-month customers churn at {x:.1f}x the rate of two-year customers.</div>'
    return _h(f"""<div class="hd" style="font-size:16px">Question 1 · Churn by contract</div>
    <div class="sub">Share of customers who left, per contract.</div>{body}{note}""")


def tenure_html(f):
    d = churn_rate_by(f, "TenureBand")
    d["Churned"] = (d["ChurnRate"] / 100 * d["Customers"]).round().astype(int)
    rows = d.set_index("TenureBand")
    mx = rows["ChurnRate"].max() or 1
    cols = ""
    for b in BAND_ORDER:
        if b not in rows.index:
            cols += f'<div class="vcol"><div class="lab">{b} mo</div><div class="track"></div><div class="sub">no data</div></div>'
            continue
        r = rows.loc[b]
        cols += f"""<div class="vcol"><div class="lab">{b} mo</div><div class="track">
        <div style="height:{r.ChurnRate / mx * 100:.1f}%;background:{tone(r.ChurnRate)}"></div></div>
        <b style="color:{tone(r.ChurnRate)}">{r.ChurnRate:.1f}%</b><div class="sub">{r.Churned:,} churned</div></div>"""
    tot = rows["Churned"].sum()
    note = ""
    if tot and "0-12" in rows.index:
        note = (f'<div class="note red"><b>Onboarding cliff:</b> {rows.loc["0-12", "Churned"] / tot * 100:.1f}% '
                f'of all churn events happen in the first 12 months.</div>')
    return _h(f"""<div class="hd" style="font-size:16px">Question 2 · Churn by tenure</div>
    <div class="sub">Replaces the time-based view (the data has no dates).</div><div class="vgrid">{cols}</div>{note}""")


def payment_html(f):
    d = churn_rate_by(f, "PaymentMethod").sort_values("ChurnRate", ascending=False)
    d["Churned"] = (d["ChurnRate"] / 100 * d["Customers"]).round().astype(int)
    body = ""
    for _, r in d.iterrows():
        body += f"""<div class="prow"><span>{r.PaymentMethod}<br><small class="sub">{r.Churned:,} of {int(r.Customers):,} churned</small></span>
        <b style="color:{tone(r.ChurnRate)};font-size:18px">{r.ChurnRate:.1f}%</b></div>"""
    note = ""
    auto = f[f.PaymentMethod.str.contains("automatic")]
    ec = f[f.PaymentMethod == "Electronic check"]
    if len(auto) and len(ec):
        note = (f'<div class="note"><b>Reading:</b> electronic-check customers churn at '
                f'{ec.ChurnFlag.mean() * 100:.1f}% versus {auto.ChurnFlag.mean() * 100:.1f}% on automatic payment.</div>')
    return _h(f"""<div class="hd" style="font-size:16px">Question 1 · Churn by payment method</div>
    <div class="sub">Churn rate by billing channel.</div>{body}{note}""")


def _fig_base(fig, height):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="Geist, sans-serif", size=12, color="#1e1b4b"),
                      hoverlabel=dict(bgcolor="#1e1b4b", font=dict(color="#fff", family="Geist")))
    return fig


def addon_fig(f):
    import plotly.graph_objects as go
    d = churn_rate_by(f, "AddOnCount")
    fig = go.Figure(go.Scatter(
        x=d["AddOnCount"], y=d["ChurnRate"], mode="lines+markers+text",
        line=dict(color="#7c3aed", width=4, shape="spline"),
        fill="tozeroy", fillcolor="rgba(124,58,237,0.12)",
        marker=dict(size=11, color="#db2777", line=dict(color="#fff", width=2)),
        text=[f"{v:.1f}%" for v in d["ChurnRate"]], textposition="top center",
        textfont=dict(color="#4f46e5", size=12),
        customdata=d["Customers"], hovertemplate="%{x} add-ons<br>%{y:.1f}% churn<br>%{customdata} customers<extra></extra>"))
    _fig_base(fig, 300)
    fig.update_layout(xaxis=dict(title="Number of add-on services", dtick=1),
                      yaxis=dict(title="Churn rate (%)", gridcolor="#ece9f8", rangemode="tozero"))
    return fig


def churn_3d_fig(f):
    """Interactive 3D customer cloud: tenure x monthly charge x total charges, colored by churn."""
    import plotly.graph_objects as go
    d = f.sample(2500, random_state=42) if len(f) > 2500 else f
    fig = go.Figure()
    for flag, name, color, op in [(0, "Retained", "#6366f1", 0.5), (1, "Churned", "#f43f5e", 0.78)]:
        g = d[d.ChurnFlag == flag]
        fig.add_trace(go.Scatter3d(
            x=g["tenure"], y=g["MonthlyCharges"], z=g["TotalCharges"], mode="markers", name=name,
            marker=dict(size=3.2, color=color, opacity=op, line=dict(width=0)),
            hovertemplate=f"{name}<br>Tenure %{{x}} mo<br>Monthly &#36;%{{y:.0f}}<br>Total &#36;%{{z:,.0f}}<extra></extra>"))
    axis = lambda tint: dict(backgroundcolor=tint, gridcolor="#ded9f3", zerolinecolor="#cfc9ec",
                             color="#5b5a7a", showbackground=True)
    fig.update_layout(
        height=480, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Geist, sans-serif", color="#1e1b4b"),
        legend=dict(orientation="h", y=1.03, x=0, bgcolor="rgba(0,0,0,0)"),
        hoverlabel=dict(bgcolor="#1e1b4b", font=dict(color="#fff")),
        scene=dict(
            xaxis={"title": "Tenure (months)", **axis("rgba(124,58,237,0.04)")},
            yaxis={"title": "Monthly charge ($)", **axis("rgba(219,39,119,0.04)")},
            zaxis={"title": "Total charges ($)", **axis("rgba(79,70,229,0.04)")},
            camera=dict(eye=dict(x=1.65, y=1.5, z=1.05))))
    return fig


def surface_fig(f):
    """3D churn-rate surface across contract type and tenure band."""
    import plotly.graph_objects as go
    piv = (f.pivot_table(index="TenureBand", columns="Contract", values="ChurnFlag",
                         aggfunc="mean", observed=True) * 100)
    piv = piv.reindex(index=BAND_ORDER, columns=[c for c in CONTRACTS if c in piv.columns])
    z = piv.values.astype(float)
    fig = go.Figure(go.Surface(
        z=z, x=list(piv.columns), y=list(piv.index), connectgaps=True,
        colorscale=[[0.0, "#4f46e5"], [0.5, "#db2777"], [1.0, "#f43f5e"]],
        colorbar=dict(title="Churn %", tickfont=dict(color="#5b5a7a")),
        contours={"z": {"show": True, "usecolormap": True, "project_z": True}},
        hovertemplate="%{x}<br>%{y} mo tenure<br>%{z:.1f}% churn<extra></extra>"))
    axis = dict(gridcolor="#ded9f3", color="#5b5a7a", showbackground=True,
                backgroundcolor="rgba(124,58,237,0.03)")
    fig.update_layout(
        height=480, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Geist, sans-serif", color="#1e1b4b"),
        scene=dict(
            xaxis={"title": "Contract", **axis},
            yaxis={"title": "Tenure band", **axis},
            zaxis={"title": "Churn rate (%)", **axis},
            camera=dict(eye=dict(x=1.7, y=1.5, z=1.0))))
    return fig


# ------------------------------------------------- 3D bar charts (Explorer)
def _box_mesh(cx, cy, h, dx, dy, color, hover):
    """A single solid 3D bar (box) centered at (cx, cy) rising to height h."""
    import plotly.graph_objects as go
    x0, x1 = cx - dx, cx + dx
    y0, y1 = cy - dy, cy + dy
    X = [x0, x1, x1, x0, x0, x1, x1, x0]
    Y = [y0, y0, y1, y1, y0, y0, y1, y1]
    Z = [0, 0, 0, 0, h, h, h, h]
    return go.Mesh3d(
        x=X, y=Y, z=Z,
        i=[0, 0, 4, 4, 0, 0, 1, 1, 2, 2, 3, 3],
        j=[1, 2, 5, 6, 1, 5, 2, 6, 3, 7, 0, 4],
        k=[2, 3, 6, 7, 5, 4, 6, 5, 7, 6, 4, 7],
        color=color, opacity=0.97, flatshading=True,
        hovertext=[hover] * 8, hoverinfo="text", showscale=False)


def _prep(f, col, order=None, sort_desc=False):
    d = churn_rate_by(f, col)
    d["Churned"] = (d["ChurnRate"] / 100 * d["Customers"]).round().astype(int)
    if order is not None:
        present = [o for o in order if o in set(d[col])]
        d = d.set_index(col).loc[present].reset_index()
    elif sort_desc:
        d = d.sort_values("ChurnRate", ascending=False).reset_index(drop=True)
    return d


def _churn_bars3d(vals, custs, churns, ticktext, xtitle, height=330):
    import plotly.graph_objects as go
    fig = go.Figure()
    if not len(vals):
        return fig
    maxh = max(vals) or 1
    for xi, (v, cu, ch, name) in enumerate(zip(vals, custs, churns, ticktext)):
        fig.add_trace(_box_mesh(xi, 0, v, 0.36, 0.36, tone(v),
                                f"{name}<br>{v:.1f}% churn<br>{ch:,} of {cu:,}"))
    fig.add_trace(go.Scatter3d(
        x=list(range(len(vals))), y=[0] * len(vals), z=[v + maxh * 0.09 for v in vals],
        mode="text", text=[f"{v:.1f}%" for v in vals],
        textfont=dict(size=12, color="#1e1b4b"), hoverinfo="skip", showlegend=False))
    fig.update_layout(
        height=height, margin=dict(l=0, r=0, t=6, b=0), paper_bgcolor="rgba(0,0,0,0)",
        showlegend=False, font=dict(family="Geist, sans-serif", color="#1e1b4b"),
        hoverlabel=dict(bgcolor="#1e1b4b", font=dict(color="#fff")),
        scene=dict(
            xaxis=dict(tickvals=list(range(len(vals))), ticktext=ticktext, title=xtitle,
                       showbackground=True, backgroundcolor="rgba(124,58,237,0.03)",
                       gridcolor="#ded9f3", color="#5b5a7a", tickfont=dict(size=10)),
            yaxis=dict(visible=False, range=[-1.2, 1.2]),
            zaxis=dict(title="Churn %", showbackground=True, backgroundcolor="rgba(79,70,229,0.03)",
                       gridcolor="#ded9f3", color="#5b5a7a", rangemode="tozero"),
            aspectratio=dict(x=1.4, y=0.55, z=0.95),
            camera=dict(eye=dict(x=1.45, y=-1.75, z=0.85))))
    return fig


def contract3d_fig(f):
    d = _prep(f, "Contract", order=CONTRACTS)
    cats = d["Contract"].tolist()
    return _churn_bars3d(d["ChurnRate"].tolist(), d["Customers"].tolist(),
                         d["Churned"].tolist(), cats, "Contract")


def tenure3d_fig(f):
    d = _prep(f, "TenureBand", order=BAND_ORDER)
    tick = [f"{c} mo" for c in d["TenureBand"].tolist()]
    return _churn_bars3d(d["ChurnRate"].tolist(), d["Customers"].tolist(),
                         d["Churned"].tolist(), tick, "Tenure band")


PAY_SHORT = {"Bank transfer (automatic)": "Bank auto", "Credit card (automatic)": "Card auto",
             "Electronic check": "E-check", "Mailed check": "Mail check"}


def payment3d_fig(f):
    d = _prep(f, "PaymentMethod", sort_desc=True)
    tick = [PAY_SHORT.get(c, c) for c in d["PaymentMethod"].tolist()]
    return _churn_bars3d(d["ChurnRate"].tolist(), d["Customers"].tolist(),
                         d["Churned"].tolist(), tick, "Payment method")


def addon3d_fig(f):
    d = _prep(f, "AddOnCount")
    tick = [str(int(c)) for c in d["AddOnCount"].tolist()]
    return _churn_bars3d(d["ChurnRate"].tolist(), d["Customers"].tolist(),
                         d["Churned"].tolist(), tick, "Add-on services")


def matrix3d_fig(f):
    """3D bar grid: churn rate for every contract x internet-service combination."""
    import plotly.graph_objects as go
    n, r, m = matrix_parts(f)
    cols = [c for c in ["DSL", "Fiber optic", "No"] if c in r.columns]
    idx = [c for c in CONTRACTS if c in r.index]
    fig = go.Figure()
    if not cols or not idx:
        return fig
    xs, ys, zs, txt = [], [], [], []
    maxh = 1.0
    for yi, contract in enumerate(idx):
        for xi, net in enumerate(cols):
            v = r.loc[contract, net]
            if pd.isna(v):
                continue
            cnt = int(n.loc[contract, net])
            maxh = max(maxh, float(v))
            label = "No internet" if net == "No" else net
            fig.add_trace(_box_mesh(xi, yi, float(v), 0.34, 0.34, tone(v),
                                    f"{contract} + {label}<br>{v:.1f}% churn<br>{cnt:,} accts"))
            xs.append(xi); ys.append(yi); zs.append(float(v)); txt.append(f"{v:.1f}%")
    fig.add_trace(go.Scatter3d(x=xs, y=ys, z=[z + maxh * 0.07 for z in zs], mode="text",
                               text=txt, textfont=dict(size=11, color="#1e1b4b"),
                               hoverinfo="skip", showlegend=False))
    fig.update_layout(
        height=360, margin=dict(l=0, r=0, t=6, b=0), paper_bgcolor="rgba(0,0,0,0)",
        showlegend=False, font=dict(family="Geist, sans-serif", color="#1e1b4b"),
        hoverlabel=dict(bgcolor="#1e1b4b", font=dict(color="#fff")),
        scene=dict(
            xaxis=dict(tickvals=list(range(len(cols))),
                       ticktext=["No internet" if c == "No" else c for c in cols], title="Internet",
                       showbackground=True, backgroundcolor="rgba(124,58,237,0.03)",
                       gridcolor="#ded9f3", color="#5b5a7a", tickfont=dict(size=10)),
            yaxis=dict(tickvals=list(range(len(idx))), ticktext=idx, title="Contract",
                       showbackground=True, backgroundcolor="rgba(219,39,119,0.03)",
                       gridcolor="#ded9f3", color="#5b5a7a", tickfont=dict(size=10)),
            zaxis=dict(title="Churn %", showbackground=True, backgroundcolor="rgba(79,70,229,0.03)",
                       gridcolor="#ded9f3", color="#5b5a7a", rangemode="tozero"),
            aspectratio=dict(x=1, y=1, z=0.8),
            camera=dict(eye=dict(x=1.8, y=1.8, z=1.15))))
    return fig


def mean_bar3d_fig(labels, values, errors, colors, ztitle="Monthly charge ($)"):
    """3D two-bar chart with 95% CI whiskers (Statistical Test page)."""
    import plotly.graph_objects as go
    maxh = max(values) or 1
    fig = go.Figure()
    for xi, (lab, v, col) in enumerate(zip(labels, values, colors)):
        fig.add_trace(_box_mesh(xi, 0, v, 0.33, 0.33, col, f"{lab}<br>Mean ${v:.2f}/mo"))
    for xi, (v, e) in enumerate(zip(values, errors)):
        fig.add_trace(go.Scatter3d(x=[xi, xi], y=[0, 0], z=[max(v - e, 0), v + e], mode="lines",
                                   line=dict(color="#6b6a8a", width=6), hoverinfo="skip", showlegend=False))
    fig.add_trace(go.Scatter3d(x=list(range(len(labels))), y=[0] * len(labels),
                               z=[v + maxh * 0.1 for v in values], mode="text",
                               text=[f"${v:.2f}" for v in values], textfont=dict(size=13, color="#1e1b4b"),
                               hoverinfo="skip", showlegend=False))
    fig.update_layout(
        height=320, margin=dict(l=0, r=0, t=6, b=0), paper_bgcolor="rgba(0,0,0,0)",
        showlegend=False, font=dict(family="Geist, sans-serif", color="#1e1b4b"),
        hoverlabel=dict(bgcolor="#1e1b4b", font=dict(color="#fff")),
        scene=dict(
            xaxis=dict(tickvals=list(range(len(labels))), ticktext=labels, title="",
                       showbackground=True, backgroundcolor="rgba(124,58,237,0.03)",
                       gridcolor="#ded9f3", color="#5b5a7a"),
            yaxis=dict(visible=False, range=[-1.2, 1.2]),
            zaxis=dict(title=ztitle, showbackground=True, backgroundcolor="rgba(79,70,229,0.03)",
                       gridcolor="#ded9f3", color="#5b5a7a", rangemode="tozero"),
            aspectratio=dict(x=1, y=0.5, z=0.95),
            camera=dict(eye=dict(x=1.4, y=-1.7, z=0.85))))
    return fig


# ------------------------------------------------- short reading notes
def contract_note(f):
    d = churn_rate_by(f, "Contract").set_index("Contract")
    if "Month-to-month" in d.index and "Two year" in d.index and d.loc["Two year", "ChurnRate"] > 0:
        x = d.loc["Month-to-month", "ChurnRate"] / d.loc["Two year", "ChurnRate"]
        return _h(f'<div class="note"><b>Reading:</b> month-to-month customers churn at {x:.1f}x the rate of two-year customers.</div>')
    return ""


def tenure_note(f):
    d = churn_rate_by(f, "TenureBand")
    d["Churned"] = (d["ChurnRate"] / 100 * d["Customers"]).round().astype(int)
    d = d.set_index("TenureBand")
    tot = d["Churned"].sum()
    if tot and "0-12" in d.index:
        return _h(f'<div class="note red"><b>Onboarding cliff:</b> {d.loc["0-12", "Churned"] / tot * 100:.1f}% of all churn events happen in the first 12 months.</div>')
    return ""


def payment_note(f):
    auto = f[f.PaymentMethod.str.contains("automatic")]
    ec = f[f.PaymentMethod == "Electronic check"]
    if len(auto) and len(ec):
        return _h(f'<div class="note"><b>Reading:</b> electronic-check customers churn at {ec.ChurnFlag.mean() * 100:.1f}% versus {auto.ChurnFlag.mean() * 100:.1f}% on automatic payment.</div>')
    return ""


def matrix_note(f):
    n, r, m = matrix_parts(f)
    if r.stack().size:
        top = r.stack().idxmax()
        return _h(f'<div class="note red"><b>Highest-churn profile:</b> {top[0]} + {top[1]} ({r.loc[top]:.1f}% churn, {int(n.loc[top]):,} customers).</div>')
    return ""


def addon_note(f):
    d = churn_rate_by(f, "AddOnCount")
    if len(d) < 2:
        return ""
    slope = np.polyfit(d["AddOnCount"], d["ChurnRate"], 1, w=np.sqrt(d["Customers"]))[0]
    word = "falls" if slope < 0 else "rises"
    small = d[d["Customers"] < 100]["AddOnCount"].tolist()
    flag = f" Small-sample groups (under 100 customers): {', '.join(map(str, small))} add-ons." if small else ""
    return _h(f'<div class="note"><b>Trend:</b> churn {word} by about {abs(slope):.1f} points for each extra add-on (fitted line).{flag}</div>')


def charges_html(f):
    w = welch_test(f)
    if w is None:
        return _h('<div class="hd" style="font-size:16px">Question 3 · Monthly charges</div><div class="sub">Not enough churned and retained customers in this selection.</div>')
    allv = pd.concat([w["churned"], w["retained"]])
    lo, hi = allv.min(), allv.max()
    span = (hi - lo) or 1

    def pos(v):
        return (v - lo) / span * 100

    def group(name, s, color, bg):
        q1, med, q3 = s.quantile([.25, .5, .75])
        return f"""<div style="background:{bg};border-radius:6px;padding:10px 12px;margin:10px 0">
        <div class="row"><b style="color:{color}">{name}</b><span class="mono" style="font-size:12px">Mean: {money(s.mean(), 2)} / mo</span></div>
        <div style="position:relative;height:26px;margin:8px 0"><div style="position:absolute;top:12px;left:0;right:0;height:2px;background:#c4c5d8"></div>
        <div style="position:absolute;top:4px;height:18px;left:{pos(q1):.1f}%;width:{max(pos(q3) - pos(q1), 1):.1f}%;background:{color};opacity:.35;border-radius:3px"></div>
        <div style="position:absolute;top:0;height:26px;width:3px;left:{pos(med):.1f}%;background:{color}"></div></div>
        <div class="row mono" style="font-size:11px"><span>Min: {money(s.min(), 2)}</span><span>Median: {money(med, 2)}</span><span>Max: {money(s.max(), 2)}</span></div></div>"""

    p = w["p"]
    ptxt = "p &lt; 0.0001" if p < 0.0001 else f"p = {p:.4f}"
    diff = w["churned"].mean() - w["retained"].mean()
    if p < 0.05:
        plain = (f"The observed groups differ in mean monthly charges by {money(abs(diff), 2)} in this snapshot "
                 f"({'higher' if diff > 0 else 'lower'} for customers marked churned). This is an association, not evidence of cause.")
    else:
        plain = "The p-value is not small, so the gap could easily be chance: no clear evidence of a difference."
    return _h(f"""<div class="row"><div class="hd" style="font-size:16px">Question 3 · Monthly charges</div>
    <span class="badge b-blue">WELCH'S T-TEST</span></div>
    <div class="sub">Box = middle 50% of customers, line = median.</div>
    {group("Churned group", w["churned"], RED, "#fef3f2")}{group("Retained group", w["retained"], BLUE, "#f1f3ff")}
    <div class="note"><b class="mono">t = {w["t"]:.2f} &middot; {ptxt}</b><br>{plain}</div>""")


def matrix_parts(f):
    n = f.pivot_table(index="Contract", columns="InternetService", values="ChurnFlag", aggfunc="count")
    r = f.pivot_table(index="Contract", columns="InternetService", values="ChurnFlag", aggfunc="mean") * 100
    m = f[f.ChurnFlag == 1].pivot_table(index="Contract", columns="InternetService",
                                        values="MonthlyCharges", aggfunc="sum")
    return n, r, m


def matrix_html(f):
    n, r, m = matrix_parts(f)
    cols = [c for c in ["DSL", "Fiber optic", "No"] if c in r.columns]
    idx = [c for c in CONTRACTS if c in r.index]
    top = r.stack().idxmax() if r.stack().size else None
    head = "".join(f"<th>{'No internet' if c == 'No' else c}</th>" for c in cols)
    body = ""
    for i in idx:
        body += f'<tr><td><b>{i}</b></td>'
        for c in cols:
            if pd.isna(r.loc[i, c]):
                body += "<td>-</td>"
                continue
            hot = " hot" if (i, c) == top else ""
            risk = m.loc[i, c] if (i in m.index and c in m.columns and not pd.isna(m.loc[i, c])) else 0
            body += (f'<td class="{hot.strip()}"><b style="color:{tone(r.loc[i, c])};font-size:15px">{r.loc[i, c]:.1f}%</b><br>'
                     f'{int(n.loc[i, c]):,} accts<br><span class="sub">{money(risk)} charges for observed churners</span></td>')
        body += "</tr>"
    foot = ""
    if top:
        foot = (f'<div class="note red"><b>Highest-churn profile:</b> {top[0]} + {top[1]} '
                f'({r.loc[top]:.1f}% churn, {int(n.loc[top]):,} customers).</div>')
    return _h(f"""<div class="row"><div class="hd" style="font-size:16px">Question 5 · Contract × internet profile</div>
    <span class="badge b-red">PIVOT</span></div>
    <table class="mx"><tr><th>Contract \\ Service</th>{head}</tr>{body}</table>{foot}""")


def prescriptions_html(f):
    cards = []
    n, r, m = matrix_parts(f)
    try:
        top = r.stack().idxmax()
        risk = m.loc[top[0], top[1]]
        cards.append(("1. Target the hottest segment",
                      f"{top[0]} + {top[1]} customers churn at {r.loc[top]:.1f}% "
                      f"({int(n.loc[top]):,} accounts, {money(risk)}/mo in charges for observed churners). "
                      "Offer annual-contract deals to this group first."))
    except Exception:
        cards.append(("1. Target the hottest segment", "Not enough data in this selection."))
    pm = f.groupby("PaymentMethod").ChurnFlag.mean() * 100
    if len(pm) > 1:
        worst, best = pm.idxmax(), pm.idxmin()
        cards.append(("2. Fix the payment friction",
                      f"{worst} customers churn at {pm.max():.1f}% versus {pm.min():.1f}% for {best}. "
                      "A small credit for switching to automatic payment is a low-cost test."))
    else:
        cards.append(("2. Fix the payment friction", "Only one payment method in this selection."))
    d = churn_rate_by(f, "AddOnCount")
    if len(d) > 1:
        a, b = d.iloc[0], d.iloc[-1]
        cards.append(("3. Bundle value-add services",
                      f"Customers with {int(a.AddOnCount)} add-ons churn at {a.ChurnRate:.1f}%, those with "
                      f"{int(b.AddOnCount)} at {b.ChurnRate:.1f}%. Test free Tech Support or Security trials."))
    else:
        cards.append(("3. Bundle value-add services", "Not enough add-on variety in this selection."))
    body = "".join(f'<div class="rxc"><b>{t}</b>{x}</div>' for t, x in cards)
    return _h(f"""<div class="rx"><div class="row"><div class="hd" style="font-size:20px;color:#fff">Executive Retention Prescriptions</div>
    <span class="badge" style="color:#edf0ff;border-color:rgba(255,255,255,.3)">DERIVED FROM THE SELECTION ABOVE</span></div>
    <div class="rxgrid">{body}</div>
    <div class="mono" style="font-size:11px;margin-top:12px;opacity:.7">Associations in the data, not proven causes.</div></div>""")


# ------------------------------------------------------------ Model details
def model_insight_html(models):
    m = models["metrics"]["Logistic regression"]
    ntest = models["n_test"]
    return _h(f"""<div class="card"><div class="lab">Executive plain-language insight</div>
    <div class="hd" style="font-size:24px;line-height:32px;margin:8px 0">"The logistic regression model finds
    <span style="color:#002ec5">{m['recall'] * 10:.1f} of every 10 customers</span> who leave ({m['recall'] * 100:.1f}% recall)
    and is right for {m['accuracy'] * 10:.1f} of every 10 predictions overall ({m['accuracy'] * 100:.1f}% accuracy)."</div>
    <div class="dgrid" style="margin-top:12px">
    <div class="card flat"><div class="lab">True churn catch rate</div><div class="big" style="color:#002ec5;font-size:30px">{m['recall'] * 100:.1f}%</div>
    <div class="sub">{m['tp']} of {m['tp'] + m['fn']} test churners flagged</div></div>
    <div class="card flat"><div class="lab">Overall accuracy</div><div class="big" style="font-size:30px">{m['accuracy'] * 100:.1f}%</div>
    <div class="sub">{m['tp'] + m['tn']:,} correct of {ntest:,}</div></div>
    <div class="card flat"><div class="lab">F1 score</div><div class="big" style="font-size:30px">{m['f1']:.3f}</div>
    <div class="sub">Balance of precision and recall</div></div></div>
    <div class="note"><b>Trade-off (class_weight = balanced):</b> precision is {m['precision'] * 100:.1f}%. The model
    deliberately accepts more false alarms so that fewer real leavers are missed.</div></div>""")


def split_html(models):
    pct = models["n_train_pos"] / models["n_train"] * 100
    pct_t = models["n_test_pos"] / models["n_test"] * 100
    return _h(f"""<div class="dgrid">
    <div class="card"><div class="lab">Total telecom corpus</div><div class="big">{models['n_total']:,}</div>
    <div class="sub">Customers after cleaning</div></div>
    <div class="card" style="border-color:#2548e8"><div class="lab">Training set (75%)</div><div class="big" style="color:#002ec5">{models['n_train']:,}</div>
    <div class="sub">{models['n_train_pos']:,} churners ({pct:.2f}%)</div></div>
    <div class="card"><div class="lab">Holdout evaluation (25%)</div><div class="big">{models['n_test']:,}</div>
    <div class="sub">{models['n_test_pos']:,} churners ({pct_t:.2f}%) &middot; stratified, seed {models['seed']}</div></div></div>""")


def pipeline_html(models):
    return _h(f"""<div class="card"><div class="row"><div class="hd" style="font-size:18px">Pipeline Specification Flow</div>
    <span class="badge b-blue">sklearn.compose.ColumnTransformer</span></div>
    <div class="dgrid" style="margin-top:12px">
    <div class="card flat"><div class="lab">Numeric transformer</div><b>StandardScaler()</b>
    <div class="sub">Centers and scales continuous features so coefficients are comparable.</div>
    <div class="mono" style="font-size:11px;margin-top:6px">tenure &middot; MonthlyCharges &middot; TotalCharges &middot; SeniorCitizen</div></div>
    <div class="card flat"><div class="lab">Categorical transformer</div><b>OneHotEncoder(handle_unknown="ignore")</b>
    <div class="sub">Turns categories into 0/1 columns; unseen values do not crash scoring.</div>
    <div class="mono" style="font-size:11px;margin-top:6px">{models['n_features']} encoded columns in total</div></div>
    <div class="card" style="background:#002ec5;color:#fff"><div class="lab" style="color:#ced3ff">Estimator stage</div><b style="font-size:16px">Logistic Regression</b>
    <div class="mono" style="font-size:11px;margin-top:8px;line-height:16px">solver: lbfgs<br>C: 1.0 (L2 penalty)<br>class_weight: balanced<br>max_iter: 2000</div></div></div></div>""")


def compare_html(models):
    a, b = models["metrics"]["Logistic regression"], models["metrics"]["Decision tree"]
    nt = models["n_test"]

    def row(name, sub, va, vb, fmt=lambda v: f"{v * 100:.1f}%"):
        d = (va - vb) * 100 if name != "ROC-AUC" else (va - vb)
        dtxt = f"{d:+.1f} pp" if name != "ROC-AUC" and name != "F1 score" else f"{va - vb:+.3f}"
        return (f"<tr><td><b>{name}</b><br><span class='sub'>{sub}</span></td><td><b>{fmt(va)}</b></td>"
                f"<td>{fmt(vb)}</td><td class='mono'>{dtxt}</td></tr>")

    f3 = lambda v: f"{v:.3f}"
    body = (row("Accuracy", "Correct classifications", a["accuracy"], b["accuracy"]) +
            row("Recall", "Churners found / actual churners", a["recall"], b["recall"]) +
            row("Precision", "Actual churners / predicted churners", a["precision"], b["precision"]) +
            row("F1 score", "Harmonic mean of precision and recall", a["f1"], b["f1"], f3) +
            row("ROC-AUC", "Ranking quality across thresholds", a["auc"], b["auc"], f3))
    win = "Logistic regression" if a["recall"] >= b["recall"] else "Decision tree"
    return _h(f"""<div class="card"><div class="row"><div class="hd" style="font-size:18px">Side-by-Side Holdout Evaluation (n={nt:,})</div>
    <span class="badge b-blue">PRIMARY CLASSIFIER: LOGISTIC REGRESSION</span></div>
    <table class="mx"><tr><th>Metric</th><th>Logistic regression</th><th>Decision tree (depth 5)</th><th>Difference</th></tr>{body}</table>
    <div class="note"><b>Reading:</b> {win} finds more real leavers (higher recall). Logistic regression is also easier to explain,
    because each feature has one coefficient.</div></div>""")


def coef_html(models):
    c = models["coefs"]
    pick = pd.concat([c.head(5), c.tail(5).iloc[::-1]])
    mx = pick["coef"].abs().max() or 1
    rows = ""
    for _, r in pick.iterrows():
        w = abs(r.coef) / mx * 50
        color = RED if r.coef > 0 else BLUE
        side = f"left:50%;width:{w:.1f}%" if r.coef > 0 else f"right:50%;width:{w:.1f}%"
        rows += (f'<div class="cbar"><span class="nm">{r.label}</span><div class="half"><i style="{side};background:{color}"></i>'
                 f'<i style="left:50%;width:1px;background:#747687"></i></div>'
                 f'<span class="mono" style="width:150px;font-size:11px">{r.coef:+.2f} (OR {r.odds_ratio:.2f}x)</span></div>')
    return _h(f"""<div class="card"><div class="hd" style="font-size:18px">Feature Impact on Churn Likelihood</div>
    <div class="sub"><span style="color:{RED}">&#9632;</span> pushes churn up &nbsp; <span style="color:{BLUE}">&#9632;</span> protects against churn.
    Coefficients are log-odds; OR = odds ratio.</div>{rows}
    <div class="note"><b>Caveat:</b> coefficients show association in observed data, not causes. Balanced class weights make the
    probabilities a relative risk score, not the true chance of leaving.</div></div>""")


def tiers_html(models):
    t = models["tiers"]
    tot = sum(t.values())
    spec = [("High", "&ge; 60% probability", "b-red", "Immediate personal outreach and a 12-month offer."),
            ("Medium", "30-59% probability", "b-amber", "Automated loyalty nudges and add-on trials."),
            ("Low", "&lt; 30% probability", "b-green", "No intervention; candidates for cross-sell.")]
    body = ""
    for g, rng, cls, act in spec:
        body += (f'<div class="card" style="margin:8px 0"><div class="row"><span class="badge {cls}">{g.upper()} RISK</span>'
                 f'<span class="mono" style="font-size:11px">{rng}</span></div>'
                 f'<div class="sub" style="margin-top:6px">{act}</div>'
                 f'<div class="mono" style="font-size:12px;margin-top:6px">Cohort volume: <b>{t[g]:,}</b> ({t[g] / tot * 100:.1f}%)</div></div>')
    return _h(f'<div class="card"><div class="hd" style="font-size:18px">Operational Cohort Tiers</div>'
              f'<div class="sub">All customers scored by the model.</div>{body}</div>')


def roc_fig(models):
    import plotly.graph_objects as go
    fpr, tpr = models["roc"]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=fpr, y=tpr, mode="lines", name="Logistic regression",
                             line=dict(color="#7c3aed", width=4, shape="spline"),
                             fill="tozeroy", fillcolor="rgba(124,58,237,0.12)"))
    fig.add_trace(go.Scatter(x=[0, 1], y=[0, 1], mode="lines", line=dict(color="#9ca3c4", dash="dash"), name="Random guess"))
    fig.update_layout(height=260, margin=dict(l=10, r=10, t=10, b=10), paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", showlegend=False,
                      font=dict(family="Geist, sans-serif", color="#1e1b4b"),
                      hoverlabel=dict(bgcolor="#1e1b4b", font=dict(color="#fff")),
                      xaxis=dict(title="False positive rate"), yaxis=dict(title="True positive rate", gridcolor="#ece9f8"))
    return fig


# --------------------------------------------------------------- Score page
def result_html(p, base_rate, explain_df, models):
    g = risk_group(p["logit"])
    gt = risk_group(p["tree"])
    delta = (p["logit"] * 100 - base_rate) / base_rate * 100
    ups = explain_df[explain_df.log_odds > 0].head(3)
    push = "".join(f'<div class="prow" style="padding:6px 10px;margin:4px 0;font-size:13px"><span>{r.label}</span>'
                   f'<b class="mono" style="color:{RED};font-size:12px">{r.log_odds:+.2f} log-odds</b></div>'
                   for _, r in ups.iterrows()) or '<div class="sub">No feature raises this customer\'s risk.</div>'
    agree = f"Agreement: {g} risk" if g == gt else f"Models disagree ({gt} risk)"
    return _h(f"""<div class="card"><div class="lab">Model inference output</div>
    <div class="row"><div class="hd" style="font-size:22px">Churn Probability Score</div>{risk_badge(g)}</div>
    <div class="card flat" style="margin-top:10px"><div class="row"><div class="big" style="color:{tone(p['logit'] * 100)}">{p['logit'] * 100:.1f}%</div>
    <div class="sub" style="text-align:right">Baseline average<br><b>{base_rate:.1f}%</b> ({delta:+.0f}% vs baseline)</div></div>
    <div class="pbar"><div class="f" style="width:{p['logit'] * 100:.1f}%"></div><div class="m" style="left:30%"></div><div class="m" style="left:60%"></div></div>
    <div class="row mono" style="font-size:10px"><span>0% safe</span><span>30% medium</span><span>60% high</span><span>100%</span></div></div>
    <div class="dgrid" style="grid-template-columns:1fr 1fr;margin-top:10px">
    <div class="card flat"><div class="lab">Balanced logreg</div><div class="hd" style="font-size:22px">{p['logit'] * 100:.1f}%</div><div class="sub">Primary classifier</div></div>
    <div class="card flat"><div class="lab">Decision tree (d=5)</div><div class="hd" style="font-size:22px">{p['tree'] * 100:.1f}%</div><div class="sub" style="color:{RED}">{agree}</div></div></div>
    <div class="lab" style="margin-top:12px">Top pushers (feature log-odds)</div>{push}</div>""")


def offers_html(offers, llm_text=None):
    if not offers:
        body = '<div class="offer"><div class="t">No intervention needed</div>Standard loyalty communication is enough for this profile.</div>'
    else:
        body = ""
        colors = ["#002ec5", "#8a4e00", "#747687"]
        for i, o in enumerate(offers):
            body += (f'<div class="offer" style="border-left-color:{colors[i % 3]}"><div class="row"><span class="lab">{o["tag"]}</span>'
                     f'<b class="mono" style="color:{BLUE}">{o["before"] * 100:.0f}% &rarr; {o["after"] * 100:.0f}% risk</b></div>'
                     f'<div class="t">Offer {i + 1}: {o["title"]}</div>{o["text"]}'
                     f'<div class="mono" style="font-size:11px;margin-top:6px">Model score changes by {o["drop_pct"]:.0f}% in this scenario; not a causal effect</div></div>')
    llm = (f'<div class="note"><b>Local rule-based suggestion:</b> {llm_text}</div>') if llm_text else ""
    return _h(f"""<div class="card"><div class="row"><div class="hd" style="font-size:20px">Retention Offer Engine</div>
    <span class="badge b-blue">{'LOCAL RULES + MODEL SCENARIO' if llm_text else 'RULES + MODEL SCENARIO'}</span></div>
    <div class="sub">Offers are re-scored as hypothetical scenarios; this is not a measured treatment effect.</div>{body}{llm}</div>""")
