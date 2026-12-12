"""Xentrixus OSIL enterprise UI components (Streamlit-rendered)."""
from __future__ import annotations

import base64
from pathlib import Path

from osil_ui import theme

ASSETS = Path(__file__).resolve().parent.parent / "assets"
LOGO = ASSETS / "xentrixus-logo.png"
MARK = ASSETS / "xentrixus-mark.png"
ICON = ASSETS / "xentrixus-icon.png"


def _b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("ascii")


def inject_login_theme() -> None:
    theme.inject_login()


def inject_app_theme() -> None:
    theme.inject_app()


def render_login(on_change, error: bool = False) -> None:
    """Branded pre-authentication screen. Password logic stays in app.py."""
    import streamlit as st

    inject_login_theme()
    st.markdown('<div class="xl-topbar"></div>', unsafe_allow_html=True)

    st.markdown(
        f'<img class="xl-login-logo" src="data:image/png;base64,{_b64(LOGO)}" '
        'width="100%" alt="Xentrixus"/>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="xl-login-title">OSIL&trade; Stability Intelligence</div>'
        '<div class="xl-login-sub">Business Value Stability Index &amp; '
        "Structural Risk Debt&trade; engine</div>",
        unsafe_allow_html=True,
    )

    if error:
        st.markdown(
            '<div class="xl-login-err">Access denied &mdash; invalid master key.</div>',
            unsafe_allow_html=True,
        )

    st.text_input(
        "Master key",
        type="password",
        on_change=on_change,
        key="password",
        label_visibility="collapsed",
        placeholder="Enter Executive Master Key",
    )
    st.caption("Authorized personnel only. Activity is logged.")

    st.markdown(
        '<div class="xl-login-tag">Elevate Your Service Management</div>'
        '<div class="xl-login-legal">&copy; Xentrixus LLC &middot; Confidential &amp; Proprietary</div>',
        unsafe_allow_html=True,
    )


def render_lock_screen() -> None:
    """Shown when OSIL_ADMIN_PASSCODE is not configured (fail-closed)."""
    import streamlit as st

    inject_login_theme()
    st.markdown('<div class="xl-topbar"></div>', unsafe_allow_html=True)
    st.markdown(
        f'<img class="xl-login-logo" src="data:image/png;base64,{_b64(LOGO)}" '
        'width="100%" alt="Xentrixus"/>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="xl-login-title">OSIL&trade; Stability Intelligence</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="xl-login-lock"><b>Engine locked.</b><br/>'
        "<code>OSIL_ADMIN_PASSCODE</code> is not configured. "
        "Set it in the deployment environment (Streamlit secrets) and restart.</div>",
        unsafe_allow_html=True,
    )


def app_header(workspace: str = "", module: str = "IT Service Intelligence",
               role: str = "Administrator", user_label: str = "Console Administrator") -> None:
    """Authenticated shell header — two rows:
    1) product identity (left) + user & role chip (right)
    2) org context (red kicker) + module title (left) + module nav pills (right)
    `workspace` is the org name; empty = not selected yet."""
    import streamlit as st

    initial = (user_label or "A").strip()[:1].upper()
    st.markdown(
        '<div style="display:flex;align-items:center;gap:10px;">'
        f'<img src="data:image/png;base64,{_b64(MARK)}" width="26" alt="Xentrixus"/>'
        '<div style="font-size:1.02rem;font-weight:800;letter-spacing:-0.01em;color:#17191F;">'
        "OSIL&trade; Console</div>"
        '<div style="font-size:.74rem;color:#8A93A3;">by Xentrixus</div>'
        '<div style="margin-left:auto;display:flex;align-items:center;gap:9px;">'
        '<div style="width:28px;height:28px;border-radius:50%;background:#17191F;color:#fff;'
        'display:flex;align-items:center;justify-content:center;font-size:.74rem;font-weight:800;">'
        f"{initial}</div>"
        '<div style="text-align:right;line-height:1.2;">'
        f'<div style="font-size:.8rem;font-weight:700;color:#17191F;">{user_label}</div>'
        f'<div style="font-size:.64rem;font-weight:800;letter-spacing:.1em;color:#5A6270;">'
        f"{role.upper()}</div>"
        "</div></div></div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div style="border-bottom:1px solid #E4E7EC;margin:12px 0 16px;"></div>',
        unsafe_allow_html=True,
    )

    org = workspace or "No organization selected"
    st.markdown(
        f'<div class="xl-kicker">{org}</div>'
        '<div style="display:flex;align-items:center;gap:10px;">'
        f'<div style="font-size:1.42rem;font-weight:800;letter-spacing:-0.02em;color:#17191F;">'
        f"{module}</div>"
        '<div style="margin-left:auto;display:flex;gap:8px;">'
        '<span style="background:#FFEDEF;color:#E11F2D;border:1px solid #FFC9CE;'
        'font-size:.66rem;font-weight:800;letter-spacing:.08em;padding:4px 12px;'
        'border-radius:99px;">STABILITY</span>'
        '<span style="background:#F4F6F8;color:#8A93A3;border:1px solid #E4E7EC;'
        'font-size:.66rem;font-weight:700;letter-spacing:.08em;padding:4px 12px;'
        'border-radius:99px;">READINESS &middot; SOON</span>'
        "</div></div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div style="border-bottom:1px solid #E4E7EC;margin:14px 0 22px;"></div>',
        unsafe_allow_html=True,
    )


def section(title: str, kicker: str = "") -> None:
    """Kicker + subheader — the OSIL section pattern."""
    import streamlit as st

    if kicker:
        st.markdown(f'<div class="xl-kicker">{kicker}</div>', unsafe_allow_html=True)
    st.subheader(title)


def sidebar_brand(workspace: str) -> None:
    """White brand chip at the top of the dark sidebar."""
    import streamlit as st

    st.markdown(
        f'<div style="background:#FFFFFF;border-radius:12px;padding:12px 14px;'
        f"display:flex;align-items:center;gap:10px;margin-bottom:14px;\">"
        f'<img src="data:image/png;base64,{_b64(MARK)}" width="30" alt="Xentrixus"/>'
        '<div><div style="font-size:.86rem;font-weight:800;color:#17191F;line-height:1.1;">'
        "OSIL&trade; Console</div>"
        '<div style="font-size:.68rem;color:#5A6270;">Xentrixus LLC</div></div></div>',
        unsafe_allow_html=True,
    )
    if workspace:
        st.markdown(
            f'<div style="font-size:.68rem;font-weight:700;letter-spacing:.12em;'
            f"text-transform:uppercase;color:#8A93A3;margin-bottom:2px;\">Workspace</div>"
            f'<div style="font-size:.92rem;font-weight:700;color:#fff;margin-bottom:10px;">'
            f"{workspace}</div>",
            unsafe_allow_html=True,
        )


def footer() -> None:
    import streamlit as st

    st.markdown(
        '<div style="border-top:1px solid #E4E7EC;margin:44px 0 14px;"></div>'
        '<div style="display:flex;justify-content:space-between;font-size:.74rem;color:#8A93A3;">'
        "<span>&copy; Xentrixus LLC &middot; OSIL&trade; &middot; Confidential &amp; Proprietary</span>"
        "<span>Business Value Stability Index&trade; &middot; Structural Risk Debt&trade;</span>"
        "</div>",
        unsafe_allow_html=True,
    )
