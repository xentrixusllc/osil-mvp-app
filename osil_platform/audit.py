"""Org-scoped audit trail writes (Phase 2 surfaces; Phase 5 exports)."""
from __future__ import annotations

from typing import Any, Dict, Optional


def record(
    client,
    *,
    org_id: str,
    actor_id: Optional[str],
    action: str,
    entity_type: Optional[str] = None,
    entity_id: Optional[str] = None,
    metadata: Optional[Dict[str, Any]] = None,
) -> None:
    row: Dict[str, Any] = {
        "org_id": org_id,
        "action": action,
        "metadata": metadata or {},
    }
    if actor_id:
        row["actor_id"] = actor_id
    if entity_type:
        row["entity_type"] = entity_type
    if entity_id:
        row["entity_id"] = entity_id
    client.table("audit_log").insert(row).execute()
