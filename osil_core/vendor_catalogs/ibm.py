"""IBM field catalog (Maximo / Control Desk + SMAX), doc-checked 2026-12-11.

IBM presents two families:
  - TPAE-based (Maximo Asset Management, IBM Control Desk): tickets live on
    the TICKET object structure (SR / INCIDENT / PROBLEM classes) exposed via
    Maximo REST (JSON, object-structure security). Custom fields are added
    via Database Configuration on TICKET (per IBM docs below).
  - IBM Service Management Assistant / Suite (SMAX): separate SaaS product
    with its own ticket REST API. NOTE: SMAX was acquired by OpenText in
    2024 and continues as OpenText SMAX.

Both are graded CONFIRM-PER-INSTANCE more heavily than ServiceNow/BMC:
release and customization variance is high, so the R2 connector must
introspect each deployment (Maximo object structures expose field metadata).
"""
from __future__ import annotations

ACCESSED = "2026-12-11"

SOURCES = [
    "https://www.ibm.com/docs/en/control-desk/7.6.1?topic=interface-adding-custom-fields",
    "https://ibm-learning-skills-dev.github.io/education/files/tp3621exercises.pdf",
    "https://www.ibm.com/docs/en/netcoolomnibus/8.0.0?topic=it-retrieving-additional-fields-from-maximo",
    "http://blog.gulfsoft.com/2019/12/creating-incident-ticket-in-ibm-control.html",
    "https://community.opentext.com/it-ops-cloud/service-mgmt/f/discussions/14357/rest-api-ticket-in-oo-cp-smax-3-2-0---unable-to-get-ownership-on-generated-ticket",
]

MAXIMO_TICKET = {
    "api_name": "TICKET (SR / INCIDENT / PROBLEM via object structure)",
    "display_label": "Ticket",
    "fields": {
        "ticketid": {"type": "string", "osil": None},
        "siteid": {"type": "string", "osil": None},
        "class": {"type": "string", "osil": None},
        "description": {"type": "string", "osil": None},
        "longdescription": {"type": "string", "osil": None},
        "status": {"type": "choice", "osil": "State"},
        "reportedby": {"type": "string", "osil": None},
        "affectedperson": {"type": "string", "osil": None},
        "reporteddate": {"type": "datetime", "osil": "Opened_Date"},
        "actualdate": {"type": "datetime", "osil": "Resolved_Date"},
        "owner": {"type": "string", "osil": None},
        "ownergroup": {"type": "string", "osil": "Assignment_Group"},
        "assetnum": {"type": "string", "osil": None},
        "location": {"type": "string", "osil": None},
        "priority": {"type": "integer", "osil": "Priority"},
        "glaccount": {"type": "string", "osil": None},
        "custom fields": {"type": "varies", "osil": None},
    },
    "notes": (
        "Statuses on the TICKET workflow vary by implementation (e.g., DRAFT, "
        "QUEUED, INPROG, PENDING, RESOLVED, CLOSED internal values with site "
        "labels). Priority is numeric (typically 1=highest..5=lowest). Custom "
        "fields are added via Database Configuration on the TICKET table and "
        "surface through object structures automatically."
    ),
    "verification": "CONFIRM-PER-INSTANCE (TPAE variance is high; object-structure metadata introspection required)",
}

SMAX_TICKET = {
    "api_name": "SMAX Ticket (REST)",
    "display_label": "Ticket",
    "fields": {
        "Id": {"type": "guid", "osil": None},
        "Subject": {"type": "string", "osil": None},
        "Description": {"type": "string", "osil": None},
        "Status": {"type": "choice", "osil": "State"},
        "Priority": {"type": "choice", "osil": "Priority"},
        "Service": {"type": "string", "osil": "Service"},
        "Category": {"type": "string", "osil": "Category"},
        "Team": {"type": "string", "osil": "Assignment_Group"},
        "Owner": {"type": "string", "osil": None},
        "CreatedDate": {"type": "datetime", "osil": "Opened_Date"},
        "ResolvedDate": {"type": "datetime", "osil": "Resolved_Date"},
        "ClosedDate": {"type": "datetime", "osil": "Closed_Date"},
    },
    "notes": (
        "SMAX is OpenText SMAX since the 2024 acquisition; field set here is "
        "the common REST surface — confirm per tenant (entity metadata is "
        "available via the SMAX REST metadata endpoints)."
    ),
    "verification": "CONFIRM-PER-INSTANCE",
}
