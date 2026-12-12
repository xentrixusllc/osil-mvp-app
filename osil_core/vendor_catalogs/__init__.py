"""Doc-verified vendor field catalogs (OOB schemas).

Reference data for mapping aliases, R2 connector field allowlists, fixture
validation, and schema-inference enrichment. Every catalog cites its sources
and access date; entries are marked VERIFIED (corroborated by cited
documentation/community sources) or CONFIRM-PER-INSTANCE (OOB shape varies by
release/customization — the R2 connector confirms at runtime, e.g.
ServiceNow sys_dictionary, Maximo object-structure metadata, SMAX entity
metadata).

Complete set (2026-12-11): ServiceNow, BMC Helix/Remedy, IBM (Maximo/ICD +
SMAX), Datadog, Dynatrace, Splunk, AppDynamics, PagerDuty.
"""

from osil_core.vendor_catalogs import (
    appd,
    bmc,
    datadog,
    dynatrace,
    ibm,
    pagerduty,
    servicenow,
    splunk,
)

CATALOGS = {
    "servicenow": servicenow,
    "bmc": bmc,
    "ibm": ibm,
    "datadog": datadog,
    "dynatrace": dynatrace,
    "splunk": splunk,
    "appd": appd,
    "pagerduty": pagerduty,
}
