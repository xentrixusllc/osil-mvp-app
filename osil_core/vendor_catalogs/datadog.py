"""Datadog field catalog (doc-verified, 2026-12-11).

Two native surfaces matter for OSIL:
  - Monitors API v1: monitor definitions (name, type, query, message, tags,
    optional P1-P5 priority, options). Monitor status transitions appear via
    the monitor state (Triggered / Recovered / No Data) surfaced in the UI
    and search APIs.
  - Events API v1: the event stream (title, text, source, tags, alert_type,
    host, priority normal/low, date_happened).

The shipped synthetic fixture (osil_telemetry/vendors/datadog.py) is a
deliberately DENORMALIZED transition view: one row per alert state change,
with Service/Environment/Host/Team decomposed from tags, Triggered At /
Recovered At from transition times, Duration derived, and Flapped computed
(re-trigger count > 2 per monitor-day) — a faithful flattening of native
concepts, noted here so future connector code maps native -> flattened
explicitly.
"""
from __future__ import annotations

ACCESSED = "2026-12-11"

SOURCES = [
    "https://docs.datadoghq.com/api/latest/monitors/",
    "https://datadoghq.dev/datadog-api-client-python/datadog_api_client.v1.api.html",
    "https://github.com/DataDog/datadog-api-client-python",
    "https://pypi.org/project/datadog-api-client/",
]

MONITOR_TYPES = [
    "metric alert", "query alert", "service check", "event alert", "log alert",
    "composite", "anomaly", "outlier", "process alert", "forecast",
]

MONITORS_API = {
    "endpoint": "GET /api/v1/monitor | GET /api/v1/monitor/{id}",
    "fields": {
        "id": {"type": "integer", "osil": None},
        "name": {"type": "string", "osil": None},
        "type": {"type": "choice", "osil": None},
        "query": {"type": "string", "osil": None},
        "message": {"type": "string", "osil": None},
        "tags": {"type": "string[]", "osil": None},
        "priority": {"type": "choice", "osil": None},  # P1-P5 or null
        "options": {"type": "object", "osil": None},
        "state": {"type": "choice", "osil": None},  # Triggered / Recovered / No Data
        "overall_state": {"type": "choice", "osil": None},
        "created": {"type": "datetime", "osil": None},
        "modified": {"type": "datetime", "osil": None},
    },
    "choices": {
        "type": MONITOR_TYPES,
        "priority": ["P1", "P2", "P3", "P4", "P5"],
        "state": ["Triggered", "Recovered", "No Data"],
    },
    "verification": "VERIFIED",
}

EVENTS_API = {
    "endpoint": "GET /api/v1/events",
    "fields": {
        "id": {"type": "integer", "osil": None},
        "title": {"type": "string", "osil": None},
        "text": {"type": "string", "osil": None},
        "source": {"type": "string", "osil": None},
        "tags": {"type": "string[]", "osil": None},
        "alert_type": {"type": "choice", "osil": None},
        "priority": {"type": "choice", "osil": None},  # normal | low
        "host": {"type": "string", "osil": None},
        "date_happened": {"type": "epoch", "osil": None},
    },
    "choices": {
        "alert_type": ["error", "warning", "info", "success"],
        "priority": ["normal", "low"],
    },
    "verification": "VERIFIED",
}

# OSIL telemetry-event view (shared shape for observability ingestion;
# Datadog values shown as the reference implementation).
TELEMETRY_EVENT_VIEW = {
    "event_id": "Alert ID <- monitor id / event id",
    "title": "Monitor <- name/title",
    "status": "Status <- state (Triggered/Recovered/No Data)",
    "service": "Service <- tag service:<name>",
    "environment": "Environment <- tag env:<name>",
    "host": "Host <- host / tag host:<name>",
    "team": "Team <- tag team:<name>",
    "severity": "Priority <- priority (P1-P5) | alert_type",
    "tags": "Tags <- raw tags array",
    "started_at": "Triggered At <- state transition / date_happened",
    "ended_at": "Recovered At <- state transition",
    "duration_sec": "Duration (sec) <- derived",
    "flapped": "Flapped <- derived (re-trigger count per monitor-day > 2)",
}
