"""AppDynamics field catalog (doc-verified, 2026-12-11).

AppDynamics signals arrive as EVENTS on the event stream, the primary one
being health-rule violation events tied to a POLICY. Health status levels
are critical / warning / normal / unknown. The operational anchor is the
affected entity (application, business transaction, tier/node).

Relevant to OSIL AIOps later: AppDynamics policies natively support
remediation actions that run scripts on the violating node via the Machine
Agent — i.e., an existing executor OSIL can target instead of building one.
"""
from __future__ import annotations

ACCESSED = "2026-12-11"

SOURCES = [
    "https://www.cisco.com/c/en/us/support/docs/quality-of-service-qos/qos-configuration-monitoring/223189-monitor-custom-events-and-alerts-in.html",
    "https://www.appdynamics.jp/product/how-it-works/application-performance-baseline",
    "https://www.cloudthinker.io/blogs/appdynamics-health-rule-automation-native-tools",
]

HEALTH_RULE_VIOLATION_EVENT = {
    "object": "Health Rule Violation event",
    "fields": {
        "id": {"type": "integer", "osil": None},
        "policyName": {"type": "string", "osil": None},
        "healthRuleName": {"type": "string", "osil": None},
        "affectedEntityType": {"type": "choice", "osil": None},
        "affectedEntityName": {"type": "string", "osil": "Service"},
        "applicationName": {"type": "string", "osil": "Service"},
        "tierName": {"type": "string", "osil": None},
        "nodeName": {"type": "string", "osil": None},
        "businessTransactionName": {"type": "string", "osil": None},
        "eventType": {"type": "choice", "osil": "State"},
        "severity": {"type": "choice", "osil": "Priority"},
        "eventTime": {"type": "datetime", "osil": "Opened_Date"},
        "endTime": {"type": "datetime", "osil": "Resolved_Date"},
        "summaryMessage": {"type": "string", "osil": None},
        "evaluationEntity": {"type": "string", "osil": None},
    },
    "choices": {
        "severity": ["INFO", "WARN", "ERROR"],
        "eventType": [
            "POLICY_OPEN_WARNING", "POLICY_OPEN_CRITICAL",
            "POLICY_CLOSE_WARNING", "POLICY_CLOSE_CRITICAL",
            "POLICY_UPGRADED", "POLICY_DOWNGRADED", "AGENT_EVENTS",
        ],
        "affectedEntityType": [
            "APPLICATION", "BUSINESS_TRANSACTION", "TIER", "NODE",
            "MACHINE_INSTANCE", "BACKEND", "SERVICE_ENDPOINT", "ERROR",
            "INFORMATION_POINT", "CUSTOM",
        ],
    },
    "verification": "VERIFIED (shape); exact eventType enum per controller version — CONFIRM-PER-INSTANCE",
}

CUSTOM_EVENT = {
    "object": "Custom / analytics event",
    "fields": {
        "eventType": {"type": "string", "osil": None},
        "timestamp": {"type": "datetime", "osil": "Opened_Date"},
        "severity": {"type": "choice", "osil": "Priority"},
        "summary": {"type": "string", "osil": None},
        "details": {"type": "string", "osil": None},
        "properties": {"type": "object", "osil": None},
    },
    "choices": {"severity": ["INFO", "WARN", "ERROR"]},
    "verification": "CONFIRM-PER-INSTANCE (custom schema)",
}

HEALTH_STATUS_LEVELS = ["critical", "warning", "normal", "unknown"]

REMEDIATION_NOTE = (
    "Policy remediation actions can run a script on the violating node via "
    "the Machine Agent (script must exist under the agent's local-scripts "
    "directory). This is an existing executor target for OSIL AIOps gate 2+ "
    "(human-approved actions), not something OSIL needs to build."
)
