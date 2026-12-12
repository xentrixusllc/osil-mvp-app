"""Xentrixus OSIL enterprise theme tokens and CSS injection.

Brand palette is sampled from the official Xentrixus logo
(assets/xentrixus-logo.png): primary red #FE3643, ink #17191F.

Two injection points:
    inject_login()      pre-authentication chrome (hides app chrome, centers)
    inject_app()        full enterprise chrome for the authenticated app
"""
from __future__ import annotations

BRAND = {
    "red": "#FE3643",
    "red_dark": "#E11F2D",
    "red_soft": "#FFEDEF",
    "ink": "#17191F",
    "slate": "#5A6270",
    "muted": "#8A93A3",
    "line": "#E4E7EC",
    "bg": "#F4F6F8",
    "card": "#FFFFFF",
    "sidebar": "#12141A",
    "sidebar_text": "#D8DCE4",
    "good": "#0E9F6E",
    "warn": "#D97706",
    "bad": "#DC2626",
}

_COMMON = """
<style>
  :root {
    --xl-red: %(red)s; --xl-red-dark: %(red_dark)s; --xl-red-soft: %(red_soft)s;
    --xl-ink: %(ink)s; --xl-slate: %(slate)s; --xl-muted: %(muted)s;
    --xl-line: %(line)s; --xl-bg: %(bg)s; --xl-good: %(good)s;
    --xl-warn: %(warn)s; --xl-bad: %(bad)s;
  }
  .stApp, [data-testid="stAppViewContainer"] > .main { background: %(bg)s; }
  .block-container {
    max-width: 1240px; padding-top: 2.0rem; padding-bottom: 4rem;
  }
  header[data-testid="stHeader"], #MainMenu, .stDeployButton, footer,
  [data-testid="stToolbar"], [data-testid="stDecoration"] { display: none !important; }

  /* Typography */
  html, body, [class*="css"] {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto,
      "Helvetica Neue", Arial, sans-serif;
    -webkit-font-smoothing: antialiased;
  }
  h1 { font-size: 1.7rem !important; font-weight: 800 !important; letter-spacing: -0.02em; color: %(ink)s; }
  h2 { font-size: 1.22rem !important; font-weight: 750 !important; letter-spacing: -0.01em; color: %(ink)s; }
  h3 { font-size: 1.02rem !important; font-weight: 700 !important; color: %(ink)s; }
  p, li, [data-testid="stMarkdownContainer"] p { color: #2A2F3A; line-height: 1.6; }
  [data-testid="stCaptionContainer"] p { color: %(muted)s; font-size: .82rem; }

  /* Section kicker */
  .xl-kicker {
    font-size: .68rem; font-weight: 800; letter-spacing: .16em;
    text-transform: uppercase; color: %(red)s; margin: 0 0 .1rem 0;
  }

  /* Buttons */
  .stButton > button {
    border-radius: 9px; font-weight: 650; font-size: .88rem;
    border: 1px solid var(--xl-line); background: #fff; color: %(ink)s;
    padding: .45rem 1.15rem; transition: all .15s ease;
  }
  .stButton > button:hover { border-color: %(red)s; color: %(red)s; background: %(red_soft)s; }
  .stButton > button[kind="primary"], .stButton > button[data-kind="primary"] {
    background: %(red)s !important; border-color: %(red)s !important; color: #fff !important;
    box-shadow: 0 1px 3px rgba(254,54,67,.35);
  }
  .stButton > button[kind="primary"]:hover {
    background: %(red_dark)s !important; border-color: %(red_dark)s !important; color: #fff !important;
  }

  /* Metric cards */
  [data-testid="stMetric"] {
    background: #fff; border: 1px solid var(--xl-line); border-radius: 13px;
    padding: 16px 20px 12px; box-shadow: 0 1px 2px rgba(16,24,40,.05);
  }
  [data-testid="stMetricLabel"] p {
    font-size: .68rem !important; font-weight: 750 !important;
    letter-spacing: .1em; text-transform: uppercase; color: %(muted)s;
  }
  [data-testid="stMetricValue"] {
    font-size: 1.5rem !important; font-weight: 800 !important;
    color: %(ink)s; letter-spacing: -0.02em;
  }
  [data-testid="stMetricDelta"] { font-weight: 700; }

  /* Alerts */
  .stAlert { border-radius: 10px; border-left-width: 3px; }

  /* Dataframes */
  [data-testid="stDataFrame"] {
    border: 1px solid var(--xl-line); border-radius: 10px; overflow: hidden;
    background: #fff; box-shadow: 0 1px 2px rgba(16,24,40,.04);
  }

  /* Expanders */
  [data-testid="stExpander"] {
    border: 1px solid var(--xl-line) !important; border-radius: 10px !important;
    background: #fff; overflow: hidden;
  }

  /* Radio cards */
  .stRadio > div[role="radiogroup"] > label {
    background: #fff; border: 1px solid var(--xl-line); border-radius: 9px;
    padding: .45rem .9rem; font-weight: 600; font-size: .88rem;
  }
  .stRadio > div[role="radiogroup"] > label:hover { border-color: %(red)s; }

  /* Dividers */
  hr { border-color: var(--xl-line) !important; margin: 1.6rem 0; }

  /* Inputs */
  .stTextInput input, .stSelectbox div[data-baseweb="select"],
  .stMultiSelect div[data-baseweb="select"] {
    border-radius: 9px !important;
  }
  [data-baseweb="input"] input:focus, [data-baseweb="select"] *:focus {
    border-color: %(red)s !important; box-shadow: 0 0 0 3px rgba(254,54,67,.15) !important;
  }

  /* Charts */
  [data-testid="stPyplot"] {
    background: #fff; border: 1px solid var(--xl-line); border-radius: 12px;
    padding: 10px 6px 4px; box-shadow: 0 1px 2px rgba(16,24,40,.04);
  }

  /* Sidebar — deep slate */
  [data-testid="stSidebar"] { background: %(sidebar)s; border-right: none; }
  [data-testid="stSidebar"] > div:first-child { padding-top: 1.4rem; }
  [data-testid="stSidebar"] .stMarkdown p, [data-testid="stSidebar"] label,
  [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p { color: %(sidebar_text)s; }
  [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 { color: #fff; }
  [data-testid="stSidebar"] .stCheckbox label span,
  [data-testid="stSidebar"] .stCheckbox label p { color: #C6CBD6 !important; }
  [data-testid="stSidebar"] [data-baseweb="input"] input,
  [data-testid="stSidebar"] [data-baseweb="select"] > div {
    background: #1D2029; color: #EEF0F4; border-color: #2A2E39;
  }
  html body section[data-testid="stSidebar"] div.stButton > button {
    background-color: #2C3342 !important;
    color: #EDEFF4 !important;
    -webkit-text-fill-color: #EDEFF4 !important;
    border: 1px solid #3D4557 !important;
  }
  html body section[data-testid="stSidebar"] div.stButton > button:hover {
    background-color: #333B4E !important;
    border-color: %(red)s !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
  }
  html body section[data-testid="stSidebar"] div.stButton > button:active,
  html body section[data-testid="stSidebar"] div.stButton > button:focus {
    background-color: #333B4E !important;
    border-color: %(red)s !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    box-shadow: none !important;
  }
  [data-testid="stSidebar"] hr { border-color: #262A34 !important; }
</style>
""" % BRAND

# Pre-auth: hide the sidebar entirely, add the brand top bar, center content.
_LOGIN = """
<style>
  [data-testid="stSidebar"] { display: none !important; }
  .block-container { max-width: 460px; padding-top: 7vh; }
  .xl-topbar {
    position: fixed; top: 0; left: 0; right: 0; height: 4px; z-index: 999999;
    background: linear-gradient(90deg, %(red)s 0%%, #FF7A59 60%%, #FFB199 100%%);
  }
  .xl-login-logo {
    display: block; width: 100%% !important; max-width: 330px !important;
    margin: 0 auto 14px; border-radius: 12px; border: 1px solid %(line)s;
    box-shadow: 0 1px 3px rgba(16,24,40,.08);
  }
  .xl-login-title { text-align: center; font-size: 1.35rem; font-weight: 800; color: %(ink)s; letter-spacing: -0.01em; margin: 10px 0 2px; }
  .xl-login-sub { text-align: center; font-size: .86rem; color: %(slate)s; margin: 0 0 26px; }
  .xl-login-tag {
    text-align: center; font-size: .68rem; font-weight: 700; letter-spacing: .14em;
    text-transform: uppercase; color: %(muted)s; margin-top: 34px;
  }
  .xl-login-legal { text-align: center; font-size: .72rem; color: %(muted)s; margin-top: 26px; }
  .xl-login-err {
    background: %(red_soft)s; border: 1px solid #FFC9CE; color: %(red_dark)s;
    border-radius: 9px; padding: 10px 14px; font-size: .84rem; font-weight: 600;
    text-align: center; margin-bottom: 12px;
  }
  .xl-login-lock {
    text-align: center; background: #fff; border: 1px solid %(line)s;
    border-radius: 14px; padding: 26px 22px; color: %(slate)s; font-size: .9rem;
  }
</style>
""" % BRAND


def _inject(css: str) -> None:
    import streamlit as st

    st.markdown(css, unsafe_allow_html=True)


def inject_login() -> None:
    _inject(_COMMON + _LOGIN)


def inject_app() -> None:
    _inject(_COMMON)
    _polish_matplotlib()


def _polish_matplotlib() -> None:
    """Align chart chrome AND series colors with the Xentrixus design system
    (docs/OSIL_DESIGN_SYSTEM.md). Best-effort; never fatal."""
    try:
        import matplotlib
        from cycler import cycler

        matplotlib.rcParams.update({
            "axes.edgecolor": BRAND["line"],
            "axes.labelcolor": BRAND["slate"],
            "axes.titlecolor": BRAND["ink"],
            "axes.prop_cycle": cycler(color=[
                BRAND["ink"], BRAND["red"], BRAND["slate"],
                BRAND["warn"], BRAND["good"], "#2563EB",
            ]),
            "xtick.color": BRAND["muted"],
            "ytick.color": BRAND["muted"],
            "grid.color": "#EDF0F3",
            "grid.alpha": 0.9,
            "font.size": 10,
            "axes.titlesize": 12,
            "axes.titleweight": "bold",
            "figure.facecolor": "white",
            "axes.facecolor": "white",
        })
    except Exception:
        pass
