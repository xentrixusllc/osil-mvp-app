"""ServiceNow field catalog (doc-verified, 2026-12-11).

Architecture note: nearly every ITSM record extends the `task` table
(number, short_description, assigned_to, state, priority, assignment_group,
approval, sys_id), so all tables below inherit those. Custom fields follow
the u_<name> convention; instances frequently extend standard tables, so
anything marked CONFIRM-PER-INSTANCE is verified at connect time against the
instance's own dictionary (Table API / sys_dictionary), not trusted blindly.
Display labels are what list-view CSV exports carry; internal names are what
the REST Table API returns with sysparm_display_value=false.
"""
from __future__ import annotations

ACCESSED = "2026-12-11"

SOURCES = [
    "https://itcanvass.com/servicenow-tables",
    "https://docs.digitalkimya.net/guides/servicenow-tables-data/",
    "https://www.servicenow.com/community/it-service-management-forum/reassignment-count-in-incident-management/m-p/465051",
    "https://www.servicenow.com/community/developer-forum/incident-reassignment-history-and-details-flow/m-p/2931521",
    "https://www.oblytech.com/servicenow/itsm/change-enablement/servicenow-change-request-lifecycle-states/",
    "https://migratex.com/blog/servicenow-to-jira-migration",
    "https://ucsdservicedesk.service-now.com/services?id=kb_article_view&sysparm_article=KB0034480",
    "https://thesnowball.co/how-do-requests-requested-items-and-catalog-tasks-work/",
    "https://unogeeks.com/servicenow-power-automate/",
]

TASK_INHERITED = {
    "sys_id": {"label": "Sys ID", "type": "GUID", "osil": None},
    "number": {"label": "Number", "type": "string", "osil": None},
    "short_description": {"label": "Short description", "type": "string", "osil": None},
    "assigned_to": {"label": "Assigned to", "type": "reference", "osil": None},
    "assignment_group": {"label": "Assignment group", "type": "reference", "osil": "Assignment_Group"},
    "state": {"label": "State", "type": "choice", "osil": "State"},
    "priority": {"label": "Priority", "type": "choice", "osil": "Priority"},
    "approval": {"label": "Approval", "type": "choice", "osil": None},
}

TABLES = {
    "incident": {
        "api_name": "incident",
        "display_label": "Incident",
        "fields": {
            **TASK_INHERITED,
            "opened_at": {"label": "Opened", "type": "glide_date_time", "osil": "Opened_Date"},
            "resolved_at": {"label": "Resolved", "type": "glide_date_time", "osil": "Resolved_Date"},
            "closed_at": {"label": "Closed", "type": "glide_date_time", "osil": "Closed_Date"},
            "incident_state": {"label": "Incident state", "type": "choice", "osil": "State"},
            "impact": {"label": "Impact", "type": "choice", "osil": None},
            "urgency": {"label": "Urgency", "type": "choice", "osil": None},
            "severity": {"label": "Severity", "type": "choice", "osil": None},
            "cmdb_ci": {"label": "Configuration Item", "type": "reference", "osil": None},
            "business_service": {"label": "Business service", "type": "reference", "osil": "Service"},
            "caller_id": {"label": "Caller", "type": "reference", "osil": None},
            "category": {"label": "Category", "type": "choice", "osil": "Category"},
            "subcategory": {"label": "Subcategory", "type": "choice", "osil": None},
            "contact_type": {"label": "Contact type", "type": "choice", "osil": "Channel"},
            "reassignment_count": {"label": "Reassignment count", "type": "integer", "osil": "Reassignment_Count"},
            "reopen_count": {"label": "Reopen count", "type": "integer", "osil": "Reopened_Flag"},
            "close_code": {"label": "Close code", "type": "choice", "osil": "Resolution_Code"},
            "close_notes": {"label": "Close notes", "type": "string", "osil": None},
            "problem_id": {"label": "Problem", "type": "reference", "osil": "Problem_ID"},
            "made_sla": {"label": "Made SLA", "type": "boolean", "osil": None},
            "parent_incident": {"label": "Parent incident", "type": "reference", "osil": None},
        },
        "choices": {
            "incident_state": {
                "1": "New", "2": "In Progress", "3": "On Hold",
                "6": "Resolved", "7": "Closed", "8": "Canceled",
            },
            "priority": {
                "1": "1 - Critical", "2": "2 - High", "3": "3 - Moderate",
                "4": "4 - Low", "5": "5 - Planning",
            },
            "contact_type": ["Phone", "Email", "Self-Service", "Walk-in"],
            "close_code": [
                "Solved (Permanently)", "Solved (Work Around)",
                "Solved Remotely (non-VPN)", "Solved Remotely (VPN)",
                "Not Solved (Not Reproducible)", "Not Solved (Too Costly)",
                "Not Solved (Unauthorized)", "Closed/Resolved by Caller",
                "Closed/Resolved by Third Party", "Duplicate", "No fault found",
            ],
        },
        "verification": "VERIFIED",
    },
    "change_request": {
        "api_name": "change_request",
        "display_label": "Change Request",
        "fields": {
            **TASK_INHERITED,
            "type": {"label": "Type", "type": "choice", "osil": "Change_Type"},
            "risk": {"label": "Risk", "type": "choice", "osil": None},
            "category": {"label": "Category", "type": "choice", "osil": "Category"},
            "start_date": {"label": "Start date", "type": "glide_date_time", "osil": "Planned_Start"},
            "end_date": {"label": "End date", "type": "glide_date_time", "osil": "Planned_End"},
            "work_start": {"label": "Actual start date", "type": "glide_date_time", "osil": "Actual_Start"},
            "work_end": {"label": "Actual end date", "type": "glide_date_time", "osil": "Actual_End"},
            "cab_required": {"label": "CAB required", "type": "boolean", "osil": None},
            "cmdb_ci": {"label": "Configuration Item", "type": "reference", "osil": None},
            "business_service": {"label": "Business service", "type": "reference", "osil": "Service"},
            "requested_by": {"label": "Requested by", "type": "reference", "osil": None},
        },
        "choices": {
            "type": ["Standard", "Normal", "Emergency"],
            "risk": ["High", "Moderate", "Low"],
            "state_labels": ["New", "Assess", "Authorize", "Scheduled", "Implement", "Review", "Closed", "Canceled"],
        },
        "verification": "VERIFIED (field set); change state numeric values vary by release — CONFIRM-PER-INSTANCE for numeric states",
    },
    "problem": {
        "api_name": "problem",
        "display_label": "Problem",
        "fields": {
            **TASK_INHERITED,
            "first_reported_date": {"label": "First reported", "type": "glide_date_time", "osil": "Opened_Date"},
            "known_error": {"label": "Known error", "type": "boolean", "osil": None},
            "work_around": {"label": "Workaround", "type": "string", "osil": None},
            "cmdb_ci": {"label": "Configuration Item", "type": "reference", "osil": None},
            "business_service": {"label": "Business service", "type": "reference", "osil": "Service"},
        },
        "choices": {},
        "verification": "known_error/workaround/first_reported_date VERIFIED; root-cause text field varies by release (root_cause vs work notes convention) — CONFIRM-PER-INSTANCE",
    },
    "sc_request": {
        "api_name": "sc_request",
        "display_label": "Request (REQ)",
        "fields": {
            **TASK_INHERITED,
            "requested_for": {"label": "Requested for", "type": "reference", "osil": None},
        },
        "choices": {},
        "verification": "VERIFIED (umbrella record; per-item detail lives on sc_req_item)",
    },
    "sc_req_item": {
        "api_name": "sc_req_item",
        "display_label": "Requested Item (RITM)",
        "fields": {
            **TASK_INHERITED,
            "cat_item": {"label": "Catalog item", "type": "reference", "osil": "Item"},
            "request": {"label": "Request", "type": "reference", "osil": None},
            "quantity": {"label": "Quantity", "type": "integer", "osil": None},
        },
        "choices": {},
        "verification": "VERIFIED (sc_request = umbrella REQ, sc_req_item = RITM with cat_item, sc_task = SCTASK fulfillment tasks)",
    },
}

CUSTOM_FIELD_CONVENTION = (
    "Custom fields use the u_<name> prefix by platform convention; instances "
    "frequently extend standard tables. The R2 connector confirms fields per "
    "instance at connect time (sys_dictionary introspection) and OSIL's "
    "schema inference (osil_core.schema_infer) handles the rest."
)


def aliases_for(canonical: str) -> list:
    """All display labels + api names mapped to an OSIL canonical field."""
    out = []
    for table in TABLES.values():
        for api_name, meta in table["fields"].items():
            if meta.get("osil") == canonical:
                out.extend([api_name, meta["label"]])
    return sorted(set(out))
