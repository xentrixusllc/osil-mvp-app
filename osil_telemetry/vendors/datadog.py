"""Datadog-flavored synthetic alert state transitions.

Shapes monitor events like a Datadog monitor-transition export: monitor name
and type, service/environment/host/team tags, status (Triggered/Recovered/
No Data), timestamps, duration, and a flapping flag. Noise is deliberately
correlated (one chatty service with flapping low-severity alerts, one
high-severity service with incident-like bursts) so future OSIL Automate /
AIOps mining has realistic signal to work against. Deterministic per seed.
"""
import os
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

END_DATE = datetime(2026, 3, 17)

# service -> (team, host pool, severity weights, flappy)
SERVICES = {
    "customer-portal": ("web-team", ["web-01", "web-02", "web-03"], [5, 20, 45, 22, 8], True),
    "payment-gateway": ("payments-team", ["pay-api-01", "pay-api-02"], [35, 30, 20, 10, 5], False),
    "mobile-app": ("mobile-team", ["mob-01"], [5, 15, 40, 28, 12], False),
    "inventory-system": ("platform-team", ["inv-01", "inv-02"], [5, 10, 40, 30, 15], False),
    "reporting-engine": ("data-team", ["rpt-01"], [0, 5, 35, 35, 25], False),
}
MONITOR_TYPES = ["metric alert", "service check", "composite", "log alert"]
MONITOR_TEMPLATES = [
    "High CPU utilization", "Memory usage above threshold", "Error rate spike",
    "HTTP 5xx ratio elevated", "Latency p99 breach", "Disk space low",
    "Service check failed", "Log pattern: exception burst",
]


def generate_datadog(out_dir: str, days: int = 30, seed: int = 42) -> list:
    rng = np.random.default_rng(seed)
    os.makedirs(out_dir, exist_ok=True)

    start = END_DATE - timedelta(days=days)
    events = []
    alert_id = 9000000

    for service, (team, hosts, sev_weights, flappy) in SERVICES.items():
        n_events = int(rng.integers(45, 80)) if flappy else int(rng.integers(15, 35))
        for _ in range(n_events):
            triggered = start + timedelta(
                seconds=int(rng.integers(0, int((END_DATE - start).total_seconds())))
            )
            severity = str(rng.choice([1, 2, 3, 4, 5], p=np.array(sev_weights) / 100.0))
            monitor = f"{service} - {rng.choice(MONITOR_TEMPLATES)}"
            recovered = triggered + timedelta(minutes=int(rng.exponential(45 if severity in ("1", "2") else 240)))
            status = "Triggered"
            recovered_at = ""
            duration = ""
            if recovered < END_DATE and rng.random() < 0.85:
                status = "Recovered"
                recovered_at = recovered.strftime("%Y-%m-%d %H:%M:%S")
                duration = int((recovered - triggered).total_seconds())
            alert_id += 1
            events.append({
                "Alert ID": f"dd-{alert_id}",
                "Monitor": monitor,
                "Monitor type": rng.choice(MONITOR_TYPES),
                "Status": status,
                "Service": service,
                "Environment": "prod",
                "Host": rng.choice(hosts),
                "Team": team,
                "Priority": f"P{severity}",
                "Tags": f"service:{service},env:prod,team:{team}",
                "Triggered At": triggered.strftime("%Y-%m-%d %H:%M:%S"),
                "Recovered At": recovered_at,
                "Duration (sec)": duration,
                "Flapped": "true" if (flappy and rng.random() < 0.4) else "false",
            })

    df = pd.DataFrame(events).sort_values("Triggered At")
    path = os.path.join(out_dir, "alerts.csv")
    df.to_csv(path, index=False)
    return [path]
