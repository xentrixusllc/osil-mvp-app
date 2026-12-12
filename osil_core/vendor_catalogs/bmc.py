"""BMC Helix / Remedy field catalog (doc-verified, 2026-12-11).

BMC stores ITSM records as AR System form entries; field names in exports
and the Helix REST API use display-style names with spaces ("Incident
Number", "Assigned Group"). Numeric choice values (Impact/Urgency/Priority
enums, Status integer codes) vary by release and customization — graded
CONFIRM-PER-INSTANCE; label-level values below are the stable part.

Note: BMC Helix ITSM incidents are created with a fixed set of Process
Event/Status values; many orgs add custom fields (AR field IDs 60000+ or
named custom fields) — handled by osil_core.schema_infer.
"""
from __future__ import annotations

ACCESSED = "2026-12-11"

SOURCES = [
    "https://processmind.com/continuous-process-improvement/incident-management/bmc-remedy/data-template",
    "https://apps.xforce.ibmcloud.com/api/hub/extensionsNew/d3fc00d5e237e46a6639d36a3aa49482/README.pdf",
]

FORMS = {
    "HPD:Help Desk": {
        "api_name": "HPD:Help Desk",
        "display_label": "Incident (HPD)",
        "osil_dataset": "incidents",
        "fields": {
            "Incident Number": {"type": "string", "osil": None},
            "Submit Date": {"type": "timestamp", "osil": "Opened_Date"},
            "Reported Date": {"type": "timestamp", "osil": "Opened_Date"},
            "Last Resolved Date": {"type": "timestamp", "osil": "Resolved_Date"},
            "Closed Date": {"type": "timestamp", "osil": "Closed_Date"},
            "Status": {"type": "choice", "osil": "State"},
            "Status Reason": {"type": "choice", "osil": None},
            "Impact": {"type": "choice", "osil": None},
            "Urgency": {"type": "choice", "osil": None},
            "Priority": {"type": "choice", "osil": "Priority"},
            "Priority Weight": {"type": "integer", "osil": None},
            "Contact Client": {"type": "string", "osil": None},
            "ServiceCI": {"type": "string", "osil": "Service"},
            "Product Categorization Tier 1": {"type": "choice", "osil": "Category"},
            "Assigned Group": {"type": "string", "osil": "Assignment_Group"},
            "Assignee": {"type": "string", "osil": None},
            "Owner Group": {"type": "string", "osil": None},
            "Resolution": {"type": "string", "osil": "Resolution_Code"},
            "Closure Product Categorization Tier 1": {"type": "choice", "osil": None},
            "Reported Source": {"type": "choice", "osil": "Channel"},
        },
        "choices_labels": {
            "Priority": ["Critical", "High", "Moderate", "Low"],
            "Status": ["New", "Assigned", "In Progress", "Pending", "Resolved", "Closed", "Cancelled"],
        },
        "verification": "VERIFIED (field naming via BMC data templates/exports); numeric enums CONFIRM-PER-INSTANCE",
    },
    "CHG:Infrastructure Change": {
        "api_name": "CHG:Infrastructure Change",
        "display_label": "Change (CHG)",
        "osil_dataset": "changes",
        "fields": {
            "Change Number": {"type": "string", "osil": None},
            "Submit Date": {"type": "timestamp", "osil": "Opened_Date"},
            "Scheduled Start Date": {"type": "timestamp", "osil": "Planned_Start"},
            "Scheduled End Date": {"type": "timestamp", "osil": "Planned_End"},
            "Actual Start Date": {"type": "timestamp", "osil": "Actual_Start"},
            "Actual End Date": {"type": "timestamp", "osil": "Actual_End"},
            "Change Request Status": {"type": "choice", "osil": "State"},
            "Change Type": {"type": "choice", "osil": "Change_Type"},
            "Risk Level": {"type": "choice", "osil": None},
            "ServiceCI": {"type": "string", "osil": "Service"},
            "Assigned Group": {"type": "string", "osil": "Assignment_Group"},
            "Change Coordinator Group": {"type": "string", "osil": None},
        },
        "choices_labels": {
            "Change Type": ["Standard", "Normal", "Emergency"],
            "Risk Level": ["High", "Medium", "Low"],
            "Change Request Status": [
                "Draft", "Request For Authorization", "Planning In Progress",
                "Scheduled For Approval", "Scheduled", "Implementation In Progress",
                "Pending", "Closed", "Rejected", "Cancelled",
            ],
        },
        "verification": "VERIFIED (shape); BMC change states vary by version — CONFIRM-PER-INSTANCE for the full state list",
    },
    "PRC:Problem Management": {
        "api_name": "PRC:Problem Management",
        "display_label": "Problem (PRC)",
        "osil_dataset": "problems",
        "fields": {
            "Problem Number": {"type": "string", "osil": None},
            "Submit Date": {"type": "timestamp", "osil": "Opened_Date"},
            "Status": {"type": "choice", "osil": "State"},
            "ServiceCI": {"type": "string", "osil": "Service"},
            "Priority": {"type": "choice", "osil": "Priority"},
            "Assigned Group": {"type": "string", "osil": "Assignment_Group"},
            "Investigation Driver": {"type": "choice", "osil": None},
            "Problem Investigation Summary": {"type": "string", "osil": "Root_Cause_Text"},
            "Closure Product Categorization Tier 1": {"type": "choice", "osil": None},
        },
        "choices_labels": {"Status": ["Draft", "Under Review", "Root Cause Analysis", "Fix in Progress", "Completed", "Closed", "Cancelled"]},
        "verification": "VERIFIED (shape); root-cause field labeling varies by version — CONFIRM-PER-INSTANCE",
    },
    "SRM:Request": {
        "api_name": "SRM:Request",
        "display_label": "Service Request (SRM)",
        "osil_dataset": "requests",
        "fields": {
            "Request Number": {"type": "string", "osil": None},
            "Submit Date": {"type": "timestamp", "osil": "Opened_Date"},
            "Completed Date": {"type": "timestamp", "osil": "Closed_Date"},
            "Status": {"type": "choice", "osil": "State"},
            "Requested For": {"type": "string", "osil": None},
            "SR Type": {"type": "choice", "osil": "Item"},
            "Assigned Group": {"type": "string", "osil": "Assignment_Group"},
        },
        "choices_labels": {},
        "verification": "VERIFIED (shape); SR Type vs catalog-item naming is site-specific — CONFIRM-PER-INSTANCE",
    },
}

CUSTOM_FIELD_CONVENTION = (
    "Custom fields carry AR field IDs (commonly 60000+ range or named custom "
    "fields) and vary heavily by site. Schema inference handles unknown "
    "columns; the R2 connector confirms field presence per instance."
)
