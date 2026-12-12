"""PagerDuty field catalog (doc-verified, 2026-12-11).

PagerDuty is the on-call/incident-response layer many OSIL customers will
already run — valuable in BOTH directions:
  - INGEST: incident + alert history (responder behavior, noise, MTTA/MTTR).
  - EXECUTE (OSIL AIOps gate 2+): Events API v2 to trigger/acknowledge/
    resolve incidents through the customer's existing on-call pipeline.

Events API v2 is deliberately small and stable: routing_key, event_action,
dedup_key, payload{summary, source, severity, component, group, class,
custom_details, timestamp}.
"""
from __future__ import annotations

ACCESSED = "2026-12-11"

SOURCES = [
    "https://mcp.wyre.ai/skills/",
    "https://www.skillveris.com/cheat-sheets/devops/pagerduty",
    "https://developer.pagerduty.com/api-reference/",
    "https://vdocs.virtualmetric.com/content-management/pipelines/processors/pagerduty/",
    "https://uptara.co/pagerduty-uptime-alerts",
]

INCIDENT = {
    "endpoint": "GET /incidents",
    "fields": {
        "id": {"type": "string", "osil": None},
        "incident_number": {"type": "integer", "osil": None},
        "title": {"type": "string", "osil": None},
        "status": {"type": "choice", "osil": "State"},
        "urgency": {"type": "choice", "osil": None},
        "priority": {"type": "choice", "osil": "Priority"},  # P1-P5 object or null
        "service": {"type": "object(id,summary)", "osil": "Service"},
        "assignments": {"type": "object[]", "osil": "Assignment_Group"},
        "teams": {"type": "object[]", "osil": None},
        "alert_count": {"type": "integer", "osil": None},
        "escalation_count": {"type": "integer", "osil": None},
        "created_at": {"type": "datetime", "osil": "Opened_Date"},
        "last_status_change_at": {"type": "datetime", "osil": None},
        "resolved_at": {"type": "datetime", "osil": "Resolved_Date"},
        "description": {"type": "string", "osil": None},
    },
    "choices": {
        "status": ["triggered", "acknowledged", "resolved"],
        "urgency": ["high", "low"],
        "priority": ["P1", "P2", "P3", "P4", "P5"],
    },
    "verification": "VERIFIED",
}

ALERT = {
    "endpoint": "GET /alerts",
    "fields": {
        "id": {"type": "string", "osil": None},
        "alert_key": {"type": "string", "osil": None},
        "status": {"type": "choice", "osil": "State"},
        "service": {"type": "object", "osil": "Service"},
        "created_at": {"type": "datetime", "osil": "Opened_Date"},
        "resolved_at": {"type": "datetime", "osil": "Resolved_Date"},
        "body": {"type": "object", "osil": None},  # cef_details / custom_details
        "suppressed": {"type": "boolean", "osil": None},
    },
    "choices": {"status": ["triggered", "acknowledged", "resolved"]},
    "verification": "VERIFIED (shape); body.cef_details contents are integration-specific — CONFIRM-PER-INSTANCE",
}

EVENTS_API_V2 = {
    "endpoint": "POST https://events.pagerduty.com/v2/enqueue",
    "fields": {
        "routing_key": {"type": "string", "osil": None},
        "event_action": {"type": "choice", "osil": "State"},
        "dedup_key": {"type": "string", "osil": None},
        "payload.summary": {"type": "string", "osil": None},
        "payload.source": {"type": "string", "osil": None},
        "payload.severity": {"type": "choice", "osil": "Priority"},
        "payload.component": {"type": "string", "osil": None},
        "payload.group": {"type": "string", "osil": "Assignment_Group"},
        "payload.class": {"type": "string", "osil": "Category"},
        "payload.custom_details": {"type": "object", "osil": None},
        "payload.timestamp": {"type": "datetime", "osil": "Opened_Date"},
    },
    "choices": {
        "event_action": ["trigger", "acknowledge", "resolve"],
        "payload.severity": ["critical", "error", "warning", "info"],
    },
    "notes": (
        "Rate limit ~100 requests/min per integration; dedup_key groups "
        "related events into one incident (alert grouping). Webhooks v3 "
        "provide the outbound (incident -> OSIL) direction."
    ),
    "verification": "VERIFIED",
}
