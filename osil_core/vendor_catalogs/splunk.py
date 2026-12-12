"""Splunk field catalog (doc-verified, 2026-12-11).

Splunk is a search platform: there is no fixed alert schema beyond the
notable-event object written by ES/ITSI correlation searches. For OSIL:
  - Notable events (ES + ITSI): the stored alert object with a stable field
    set — this is the primary ingestion surface.
  - ITSI episodes: aggregated notable groups with status/severity/impact.
  - Raw alert trigger metadata (alert_name, sid, results_link) is standard;
    everything in the alert RESULT ROWS is search-specific —
    CONFIRM-PER-INSTANCE.

Customizations (indexes, sourcetypes, correlation searches) dominate real
deployments; schema inference + per-instance confirmation apply here as
with every catalog.
"""
from __future__ import annotations

ACCESSED = "2026-12-11"

SOURCES = [
    "https://help.splunk.com/en/splunk-it-service-intelligence/splunk-it-service-intelligence/detect-and-act-on-notable-events/4.19/notable-events/overview-of-notable-events-in-itsi",
    "https://help.splunk.com/en/splunk-enterprise-security-8/splunk-app-for-pci-compliance/installation-and-configuration-manual/6.1/configure-correlation-searches/notable-events",
    "https://help.splunk.com/en/splunk-it-service-intelligence/splunk-it-service-intelligence/detect-and-act-on-notable-events/4.20/episode-review/investigate-episodes-in-itsi",
    "https://docs.splunk.com/Documentation/ITSI/4.19.2/EA/Investigate",
]

NOTABLE_EVENT = {
    "object": "notable (ES correlation search result / ITSI notable event)",
    "fields": {
        "event_id": {"type": "string", "osil": None},
        "_time": {"type": "epoch", "osil": "Opened_Date"},
        "title": {"type": "string", "osil": None},
        "description": {"type": "string", "osil": None},
        "severity": {"type": "choice", "osil": "Priority"},
        "status": {"type": "choice", "osil": "State"},
        "owner": {"type": "string", "osil": "Assignment_Group"},
        "urgency": {"type": "choice", "osil": None},
        "security_domain": {"type": "choice", "osil": None},
        "category": {"type": "string", "osil": "Category"},
        "tag": {"type": "string[]", "osil": None},
        "job_id": {"type": "string", "osil": None},
        "result_count": {"type": "integer", "osil": None},
    },
    "choices": {
        "severity": ["info", "low", "medium", "high", "critical"],
        "status": ["New", "In Progress", "Pending", "Resolved", "Closed"],
        "urgency": ["low", "medium", "high", "critical"],
    },
    "notes": (
        "Per Splunk docs: a notable event is a stored alert with a unique ID, "
        "time, status, severity, and owner; urgency is derived from severity "
        "plus the priority of the affected asset."
    ),
    "verification": "VERIFIED (notable object); result-row fields are search-specific — CONFIRM-PER-INSTANCE",
}

EPISODE = {
    "object": "ITSI episode (aggregated notable group)",
    "fields": {
        "itsi_group_id": {"type": "string", "osil": None},
        "title": {"type": "string", "osil": None},
        "status": {"type": "choice", "osil": "State"},
        "severity": {"type": "choice", "osil": "Priority"},
        "alert_level": {"type": "choice", "osil": None},
        "owner": {"type": "string", "osil": "Assignment_Group"},
        "services": {"type": "string[]", "osil": "Service"},
        "kpis": {"type": "string[]", "osil": None},
        "start_time": {"type": "epoch", "osil": "Opened_Date"},
        "end_time": {"type": "epoch", "osil": "Resolved_Date"},
    },
    "choices": {
        "severity": ["info", "low", "medium", "high", "critical"],
        "alert_level": ["critical", "high", "medium", "low", "normal"],
    },
    "verification": "VERIFIED (episode object); KPI/alert-level names vary by ITSI version — CONFIRM-PER-INSTANCE",
}
