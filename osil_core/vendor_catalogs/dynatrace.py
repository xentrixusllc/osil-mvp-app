"""Dynatrace field catalog (doc-verified, 2026-12-11).

Two Environment API v2 surfaces matter for OSIL:
  - Problems API v2: Davis-correlated problems (the closest native analog to
    OSIL's per-event analysis — worth studying, not mimicking).
  - Events API v2: individual event occurrences with status lifecycle
    (OPEN/CLOSED) and a rich severity enum.

All timestamps are epoch milliseconds. Entities carry entityTags (key:value)
and managementZones — the service anchor equivalent is the affected entity
(SERVICE type) display name.
"""
from __future__ import annotations

ACCESSED = "2026-12-11"

SOURCES = [
    "https://docs.dynatrace.com/docs/dynatrace-api/environment-api/problems-v2/problems/get-problems-list",
    "https://www.dynatrace.com/news/blog/leverage-the-new-problems-api-to-resolve-dynatrace-detected-issues-faster-in-your-third-party-tools/",
    "https://community.dynatrace.com/t/events-api-v2/34897",
]

PROBLEMS_API_V2 = {
    "endpoint": "GET /api/v2/problems",
    "fields": {
        "problemId": {"type": "string", "osil": None},
        "displayId": {"type": "string", "osil": None},
        "title": {"type": "string", "osil": None},
        "status": {"type": "choice", "osil": "State"},
        "severityLevel": {"type": "choice", "osil": "Priority"},
        "impactLevel": {"type": "choice", "osil": None},
        "startTime": {"type": "epoch-ms", "osil": "Opened_Date"},
        "endTime": {"type": "epoch-ms", "osil": "Resolved_Date"},
        "affectedEntities": {"type": "entity[]", "osil": "Service"},
        "rootCauseEntity": {"type": "entity", "osil": None},
        "evidenceDetails": {"type": "object", "osil": None},
        "managementZones": {"type": "string[]", "osil": None},
        "problemFilters": {"type": "string[]", "osil": None},
    },
    "choices": {
        "status": ["OPEN", "CLOSED"],
        "severityLevel": ["level-1", "level-2", "level-3", "level-4", "level-5", "level-6"],
        "impactLevel": ["APPLICATION", "ENVIRONMENT", "SERVICE", "INFRASTRUCTURE", "CUSTOM_DEVICE"],
    },
    "verification": "VERIFIED (shape); severity level ordering (1=highest) CONFIRM-PER-VERSION",
}

EVENTS_API_V2 = {
    "endpoint": "GET /api/v2/events",
    "fields": {
        "eventType": {"type": "choice", "osil": None},
        "title": {"type": "string", "osil": None},
        "status": {"type": "choice", "osil": "State"},
        "severity": {"type": "choice", "osil": "Priority"},
        "startTime": {"type": "epoch-ms", "osil": "Opened_Date"},
        "endTime": {"type": "epoch-ms", "osil": "Resolved_Date"},
        "entityId": {"type": "string", "osil": None},
        "affectedEntities": {"type": "entity[]", "osil": "Service"},
        "entityTags": {"type": "string[]", "osil": None},
        "managementZones": {"type": "string[]", "osil": None},
        "description": {"type": "string", "osil": None},
        "annotation": {"type": "object", "osil": None},
    },
    "choices": {
        "status": ["OPEN", "CLOSED"],
        "severity": [
            "AVAILABILITY", "CUSTOM_ALERT", "ERROR", "INFO",
            "MONITORING_UNAVAILABLE", "PERFORMANCE", "RESOURCE_CONTENTION",
        ],
    },
    "verification": "VERIFIED",
}
