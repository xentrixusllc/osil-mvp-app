"""Org-scoped analysis-run persistence.

Replaces the SQLite tenant ledger (osil_platform.legacy_ledger, deprecated
Phase 1, removed Phase 2). One run per org per day (upsert); snapshots feed
the trend/baseline charts. All writes are scoped by org_id and go through
RLS (user context) or service role (system context) — there is deliberately
no cross-org read path in this module.
"""
from __future__ import annotations

from datetime import date, datetime
from typing import Any, Dict, List, Optional

import pandas as pd

DOMAIN_KEYS = {
    "Service Resilience": "resilience_score",
    "Change Governance": "governance_score",
    "Structural Risk Debt™": "debt_score",
    "Structural Risk Debt": "debt_score",
    "Reliability Momentum": "momentum_score",
}


def _domain(domain_scores: Dict[str, Any], *names: str) -> Optional[float]:
    for n in names:
        if n in domain_scores:
            try:
                return float(domain_scores[n])
            except (TypeError, ValueError):
                return None
    return None


def _jsonable(value: Any) -> Any:
    """Engine outputs carry DataFrames/NumPy scalars — serialize defensively."""
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, pd.DataFrame):
        return value.to_dict(orient="records")
    if isinstance(value, (pd.Series, list, tuple)):
        return [_jsonable(v) for v in value]
    if isinstance(value, dict):
        return {str(k): _jsonable(v) for k, v in value.items()}
    if hasattr(value, "item"):  # numpy scalars
        try:
            return value.item()
        except Exception:
            pass
    return str(value)


def save_run(
    client,
    *,
    org_id: str,
    run_date: date,
    as_of_date: date,
    results: Dict[str, Any],
    created_by: Optional[str] = None,
) -> None:
    """Upsert the day's run and its actual-metric snapshot for an org."""
    domain_scores = _jsonable(results.get("domain_scores") or {})
    service_risk = _jsonable(results.get("service_risk_df"))
    exec_plan = _jsonable(results.get("executive_action_plan"))

    run_row = {
        "org_id": org_id,
        "run_date": run_date.isoformat(),
        "as_of_date": as_of_date.isoformat(),
        "bvsi_score": results.get("bvsi"),
        "readiness_score": results.get("readiness_score"),
        "domain_scores": domain_scores,
        "service_risk": service_risk,
        "executive_plan": exec_plan,
        "results": _jsonable({k: v for k, v in results.items()}),
    }
    if created_by:
        run_row["created_by"] = created_by

    client.table("analysis_runs").upsert(
        run_row, on_conflict="org_id,run_date"
    ).execute()

    snapshot = {
        "org_id": org_id,
        "run_date": run_date.isoformat(),
        "baseline_tag": "actual",
        "bvsi_score": results.get("bvsi"),
        "resilience_score": _domain(results.get("domain_scores") or {}, "Service Resilience"),
        "governance_score": _domain(results.get("domain_scores") or {}, "Change Governance"),
        "debt_score": _domain(
            results.get("domain_scores") or {}, "Structural Risk Debt™", "Structural Risk Debt"
        ),
        "momentum_score": _domain(results.get("domain_scores") or {}, "Reliability Momentum"),
    }
    client.table("org_metric_snapshots").upsert(
        snapshot, on_conflict="org_id,run_date,baseline_tag"
    ).execute()


def get_history(client, *, org_id: str) -> pd.DataFrame:
    """Chronological actuals for trend charts (org-scoped, mirrors the old
    tenant_history shape so the existing charts keep working)."""
    resp = (
        client.table("org_metric_snapshots")
        .select("run_date,bvsi_score,resilience_score,governance_score,debt_score,momentum_score")
        .eq("org_id", org_id)
        .eq("baseline_tag", "actual")
        .order("run_date", desc=False)
        .execute()
    )
    df = pd.DataFrame(getattr(resp, "data", None) or [])
    if df.empty:
        return df
    df["run_date"] = pd.to_datetime(df["run_date"]).dt.strftime("%Y-%m-%d")
    return df.drop_duplicates(subset=["run_date"], keep="last")


def list_org_run_dates(client, *, org_id: str) -> List[str]:
    resp = (
        client.table("analysis_runs")
        .select("run_date")
        .eq("org_id", org_id)
        .order("run_date", desc=False)
        .execute()
    )
    return [str(r["run_date"]) for r in (getattr(resp, "data", None) or [])]
