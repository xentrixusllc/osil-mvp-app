"""ServiceNow-flavored synthetic ITSM export.

Column headers and value sets mirror ServiceNow list-view exports
(out-of-the-box display names), so uploads exercise the real mapping UI and
the R2 connector can be tested against realistic shapes. Deterministic per
seed. Correlations are deliberate (watermelon effect on one service, an
alert-driven service for the Automation Strike Zone, emergency-change-heavy
service for change-collision detection).
"""
import os
import random
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

END_DATE = datetime(2026, 3, 17)

# service -> (CI pool, plausible short-description themes, default assignment group)
SERVICES = {
    "Customer Portal": (
        ["WEB-PORTAL-01", "WEB-CDN-01"],
        ["Session cache invalidation errors after deploy", "Stale content served to users",
         "Login loop for SSO users", "Search index out of date"],
        "Web Team",
    ),
    "Payment Gateway": (
        ["PAY-API-01", "PAY-ACH-01", "PAY-SWIFT-01"],
        ["ACH batch submission timeout", "Certificate chain validation failure",
         "Webhook delivery retries exhausted", "Transaction latency spike"],
        "Integration Ops",
    ),
    "Mobile App": (
        ["MOB-IOS-01", "MOB-AND-01"],
        ["Push notification delivery delays", "App crash on startup after OS update",
         "Deep links resolve to wrong screen"],
        "Mobile Engineering",
    ),
    "Inventory System": (
        ["INV-DB-01", "INV-APP-01"],
        ["DB lock contention on stock update", "Nightly sync job failing on timeout",
         "Duplicate SKU records created"],
        "Platform Eng",
    ),
    "Reporting Engine": (
        ["RPT-BI-01"],
        ["BI extract failed due to schema drift", "Dashboard timeouts during month-end load"],
        "Data Engineering",
    ),
    "Voice & Telephony": (
        ["VOICE-SBC-01", "VOICE-GW-01"],
        ["SBC registration failures", "Voice jitter and packet loss during peak hours",
         "Call queue overflow at branch sites"],
        "Network Ops",
    ),
}

PRIORITIES = ["1 - Critical", "2 - High", "3 - Moderate", "4 - Low", "5 - Planning"]
RESOLUTION_CODES = [
    "Solved (Permanently)", "Solved (Work Around)", "Solved Remotely (non-VPN)",
    "Not Solved (Too Costly)", "Duplicate",
]
CONTACT_MANUAL = ["Phone", "Email", "Self-Service", "Walk-in"]
CHANGE_TYPES = ["Standard", "Normal", "Emergency"]
CHANGE_RISK = {"Standard": "Low", "Normal": "Moderate", "Emergency": "High"}
REQ_ITEMS = [
    "Shared Drive Access", "Software Installation", "Distribution List Update",
    "Account Unlock", "Password Reset", "New Laptop Request", "VPN Access Request",
    "Shared Mailbox Access",
]
ROOT_CAUSES = [
    "Connection pool exhaustion under peak load", "Expired intermediate certificate",
    "Config drift between load-balanced nodes", "Schema change without downstream coordination",
    "Rate limit misconfiguration on upstream API", "Memory leak in worker process",
    "Firewall rule shadowing after network change", "Stale cache invalidation on deploy",
]


def _rand_datetime(rng: np.random.Generator, start: datetime, end: datetime) -> datetime:
    seconds = int((end - start).total_seconds())
    return start + timedelta(seconds=int(rng.integers(0, max(seconds, 1))))


def generate_servicenow(out_dir: str, months: int = 3, seed: int = 42) -> list:
    rng = np.random.default_rng(seed)
    rd = random.Random(seed)
    start = END_DATE - timedelta(days=months * 30)
    os.makedirs(out_dir, exist_ok=True)
    written = []

    # ---- Problems -------------------------------------------------------
    problems = []
    n_problems = max(12, months * 10)
    for i in range(1, n_problems + 1):
        service = rd.choice(list(SERVICES))
        cis, _, group = SERVICES[service]
        opened = _rand_datetime(rng, start, END_DATE - timedelta(days=10))
        closed = opened + timedelta(days=int(rng.integers(5, 45)))
        problems.append({
            "Number": f"PRB{300000 + i}",
            "State": "Closed" if closed < END_DATE else "Open",
            "Business service": service,
            "Configuration Item": rd.choice(cis),
            "Root cause": rd.choice(ROOT_CAUSES) if rng.random() < 0.85 else "",
            "Short description": f"Recurring {service.lower()} instability cluster",
            "First reported": opened.strftime("%Y-%m-%d %H:%M:%S"),
            "Closed": closed.strftime("%Y-%m-%d %H:%M:%S") if closed < END_DATE else "",
            "Assignment group": group,
            "Known error": "true" if rng.random() < 0.30 else "false",
        })
    df_prb = pd.DataFrame(problems)
    df_prb.to_csv(os.path.join(out_dir, "problem.csv"), index=False)
    written.append(os.path.join(out_dir, "problem.csv"))

    prb_by_service = {
        s: df_prb[df_prb["Business service"] == s]["Number"].tolist() for s in SERVICES
    }

    # ---- Incidents ------------------------------------------------------
    incidents = []
    n_inc = months * 80
    for i in range(1, n_inc + 1):
        roll = rng.random()
        if roll < 0.40:
            service = "Customer Portal"  # watermelon effect: volume of P3-P5
            priority = rd.choices(PRIORITIES, weights=[2, 8, 40, 32, 18])[0]
            reassign = int(rng.integers(2, 6))
            contact = rd.choice(CONTACT_MANUAL)
        elif roll < 0.58:
            service = "Payment Gateway"  # alert-driven active disruption
            priority = rd.choices(PRIORITIES, weights=[30, 30, 25, 10, 5])[0]
            reassign = int(rng.integers(0, 3))
            contact = rd.choices(["Alert", "API", "Integration"] + CONTACT_MANUAL, weights=[25, 15, 10, 15, 15, 15, 10])[0]
        else:
            service = rd.choice([s for s in SERVICES if s not in ("Customer Portal", "Payment Gateway")])
            priority = rd.choices(PRIORITIES, weights=[5, 15, 40, 28, 12])[0]
            reassign = int(rng.integers(0, 4))
            contact = rd.choice(CONTACT_MANUAL)

        cis, themes, group = SERVICES[service]
        opened = _rand_datetime(rng, start, END_DATE - timedelta(days=3))
        mttr = max(0.25, float(rng.exponential(24 if priority in ("1 - Critical", "2 - High") else 72)))
        resolved = opened + timedelta(hours=mttr)
        state = "Closed" if rng.random() > 0.03 else "Canceled"

        incidents.append({
            "Number": f"INC{100000 + i}",
            "Opened": opened.strftime("%Y-%m-%d %H:%M:%S"),
            "Resolved": resolved.strftime("%Y-%m-%d %H:%M:%S") if state == "Closed" else "",
            "Closed": (resolved + timedelta(hours=float(rng.integers(0, 48)))).strftime("%Y-%m-%d %H:%M:%S") if state == "Closed" else "",
            "Priority": priority,
            "State": state,
            "Business service": service,
            "Configuration Item": rd.choice(cis),
            "Assignment group": group,
            "Assigned to": f"user.{int(rng.integers(100, 999))}",
            "Reassignment count": reassign,
            "Reopen count": 1 if rng.random() < (0.22 if service == "Customer Portal" else 0.08) else 0,
            "Contact type": contact,
            "Category": rd.choice(["Software", "Network", "Database", "Access", "Hardware"]),
            "Close code": rd.choice(RESOLUTION_CODES) if state == "Closed" else "",
            "Problem": rd.choice(prb_by_service[service] + [""]) if prb_by_service[service] else "",
            "Short description": rd.choice(themes),
            "Made SLA": "true" if rng.random() < 0.82 else "false",
        })
    df_inc = pd.DataFrame(incidents)
    df_inc.to_csv(os.path.join(out_dir, "incident.csv"), index=False)
    written.append(os.path.join(out_dir, "incident.csv"))

    # ---- Changes --------------------------------------------------------
    changes = []
    n_chg = months * 25
    for i in range(1, n_chg + 1):
        service = "Payment Gateway" if rng.random() < 0.22 else rd.choice(list(SERVICES))
        cis, themes, group = SERVICES[service]
        planned_start = _rand_datetime(rng, start, END_DATE - timedelta(days=2))
        duration_h = int(rng.integers(1, 5))
        chg_type = "Emergency" if (service == "Payment Gateway" and rng.random() < 0.45) else rd.choices(CHANGE_TYPES, weights=[45, 40, 15])[0]
        actual_start = planned_start + timedelta(minutes=int(rng.integers(0, 90)))
        state = "Canceled" if rng.random() < 0.05 else "Closed"
        changes.append({
            "Number": f"CHG{200000 + i}",
            "Type": chg_type,
            "Risk": CHANGE_RISK[chg_type],
            "State": state,
            "Business service": service,
            "Configuration Item": rd.choice(cis),
            "Assignment group": group,
            "Planned start date": planned_start.strftime("%Y-%m-%d %H:%M:%S"),
            "Planned end date": (planned_start + timedelta(hours=duration_h)).strftime("%Y-%m-%d %H:%M:%S"),
            "Actual start date": actual_start.strftime("%Y-%m-%d %H:%M:%S") if state == "Closed" else "",
            "Actual end date": (actual_start + timedelta(hours=duration_h)).strftime("%Y-%m-%d %H:%M:%S") if state == "Closed" else "",
            "Category": rd.choice(["Software", "Network", "Database", "Hardware"]),
            "Short description": f"{'Emergency' if chg_type == 'Emergency' else 'Scheduled'} update: {rd.choice(themes)}",
        })
    df_chg = pd.DataFrame(changes)
    df_chg.to_csv(os.path.join(out_dir, "change_request.csv"), index=False)
    written.append(os.path.join(out_dir, "change_request.csv"))

    # ---- Service catalog requests (sc_req_item view) ---------------------
    requests = []
    n_req = months * 35
    for i in range(1, n_req + 1):
        opened = _rand_datetime(rng, start, END_DATE - timedelta(days=1))
        closed = opened + timedelta(hours=float(rng.exponential(8)))
        requests.append({
            "Number": f"RITM{400000 + i}",
            "Catalog item": rd.choices(REQ_ITEMS, weights=[18, 16, 15, 14, 13, 10, 8, 6])[0],
            "Requested for": f"user.{int(rng.integers(100, 999))}",
            "State": "Closed" if closed < END_DATE else "Open",
            "Opened": opened.strftime("%Y-%m-%d %H:%M:%S"),
            "Closed": closed.strftime("%Y-%m-%d %H:%M:%S") if closed < END_DATE else "",
            "Assignment group": "Service Desk",
        })
    df_req = pd.DataFrame(requests)
    df_req.to_csv(os.path.join(out_dir, "sc_req_items.csv"), index=False)
    written.append(os.path.join(out_dir, "sc_req_items.csv"))

    return written
