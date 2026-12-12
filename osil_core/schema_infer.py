"""Adaptive field inference for OSIL data ingestion (schema intelligence).

Enterprise ITSM/observability data is never pure out-of-the-box: ServiceNow
instances carry u_* custom fields, BMC/IBM admins rename columns, and
observability tags are arbitrary. This module infers what UNKNOWN columns
likely mean, deterministically and explainably:

    L1 exact alias match      -> handled by the mapping specs (app.py)
    L2 fuzzy name match       -> difflib suggestions
    L3 semantic + value-profile inference -> THIS MODULE
       - name tokens: vendor prefixes (u_, z_, x_, cf_, custom_) stripped,
         camelCase/snake_case split, synonym-aware token overlap vs aliases
       - value fingerprint: datetime parse rate, P1-P5 / state / boolean
         vocabularies, ID patterns, numericness
       - combined confidence + human-readable rationale for EVERY suggestion

Nothing writes automatically: suggestions are presented for confirmation,
and accepted mappings can later be remembered per org (R1+ persistence).
Pure pandas/difflib — no LLM, no network, safe on customer data by
construction (profiles only; no row contents leave this process).
"""
from __future__ import annotations

import difflib
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

import pandas as pd

_VENDOR_PREFIXES = {"u", "z", "x", "cf", "custom", "usr", "sys"}
_STOP_TOKENS = _VENDOR_PREFIXES | {"field", "the", "a", "an", "flag", "ind"}

# Vocabulary fingerprints for value-profile matching.
_PRIORITY_TOKENS = {
    "p1", "p2", "p3", "p4", "p5", "1", "2", "3", "4", "5",
    "critical", "high", "medium", "moderate", "low", "minor", "planning",
    "urgent", "severity", "sev1", "sev2", "sev3", "sev4", "sev5",
}
_STATE_TOKENS = {
    "new", "open", "in progress", "on hold", "resolved", "closed", "canceled",
    "cancelled", "active", "pending", "awaiting", "work in progress", "complete",
}
_BOOLEAN_TOKENS = {"0", "1", "true", "false", "yes", "no", "t", "f", "y", "n", ""}


@dataclass(frozen=True)
class ColumnProfile:
    kind: str  # datetime | boolean | priority_like | state_like | id_like | numeric | categorical
    unique_ratio: float
    null_ratio: float
    sample: List[str]


@dataclass
class Inference:
    column: str
    canonical: str
    confidence: float
    rationale: str
    name_score: float
    profile: ColumnProfile


def _tokens(name: str) -> List[str]:
    """Split a column name into normalized tokens, stripping vendor noise."""
    spaced = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", str(name))
    parts = re.split(r"[^a-zA-Z0-9]+", spaced.lower())
    return [p for p in parts if p and p not in _STOP_TOKENS and not p.isdigit()]


def _exact_coverage(series: pd.Series, vocab: set) -> float:
    vals = series.dropna().astype(str).str.strip().str.lower()
    if vals.empty:
        return 0.0
    return float(vals.isin(vocab).mean())


def _token_coverage(series: pd.Series, vocab: set) -> float:
    """Coverage where a value counts if ANY of its tokens appear in the vocab
    (handles compound labels like '1 - Critical' or 'In Progress')."""
    vals = series.dropna().astype(str).str.lower()
    if vals.empty:
        return 0.0

    def covered(v: str) -> bool:
        return bool(set(re.findall(r"[a-z0-9]+", v)) & vocab)

    return float(vals.map(covered).mean())


def profile_column(series: pd.Series) -> ColumnProfile:
    n = len(series)
    null_ratio = float(series.isna().mean()) if n else 1.0
    unique_ratio = float(series.nunique(dropna=True) / n) if n else 0.0
    sample = [str(v) for v in series.dropna().unique()[:5]]

    non_null = series.dropna()
    if non_null.empty:
        return ColumnProfile("categorical", unique_ratio, null_ratio, sample)

    as_str = non_null.astype(str).str.strip()
    if _exact_coverage(non_null, _BOOLEAN_TOKENS) >= 0.98 and non_null.nunique() <= 4:
        return ColumnProfile("boolean", unique_ratio, null_ratio, sample)
    if _token_coverage(non_null, _PRIORITY_TOKENS) >= 0.95 and non_null.nunique() <= 12:
        return ColumnProfile("priority_like", unique_ratio, null_ratio, sample)
    if _token_coverage(non_null, _STATE_TOKENS) >= 0.95 and non_null.nunique() <= 12:
        return ColumnProfile("state_like", unique_ratio, null_ratio, sample)

    try:
        parsed = pd.to_datetime(non_null, errors="coerce", format="mixed")
    except (TypeError, ValueError):
        parsed = pd.to_datetime(non_null, errors="coerce")
    if parsed.notna().mean() >= 0.90:
        return ColumnProfile("datetime", unique_ratio, null_ratio, sample)

    numeric = pd.to_numeric(non_null, errors="coerce")
    if numeric.notna().mean() >= 0.95:
        return ColumnProfile("numeric", unique_ratio, null_ratio, sample)

    id_like = as_str.str.match(r"^([A-Za-z]{2,6}[-_]?)?\d{3,}$").mean()
    if id_like >= 0.90:
        return ColumnProfile("id_like", unique_ratio, null_ratio, sample)

    return ColumnProfile("categorical", unique_ratio, null_ratio, sample)


# Expected value fingerprint per canonical field kind.
_EXPECTED_PROFILE = {
    "Opened_Date": "datetime", "Resolved_Date": "datetime", "Closed_Date": "datetime",
    "Actual_Start": "datetime", "Actual_End": "datetime",
    "Priority": "priority_like",
    "State": "state_like",
    "Reopened_Flag": "boolean", "Change_Related_Flag": "boolean",
    "Failed_Flag": "boolean", "Rollback_Flag": "boolean",
    "Reassignment_Count": "numeric",
}


def _name_score(column_tokens: List[str], aliases: List[str]) -> float:
    best = 0.0
    col_joined = " ".join(column_tokens)
    for alias in aliases:
        a_tokens = _tokens(alias)
        if not a_tokens or not column_tokens:
            continue
        seq = difflib.SequenceMatcher(None, col_joined, " ".join(a_tokens)).ratio()
        overlap = len(set(column_tokens) & set(a_tokens)) / max(len(set(a_tokens)), 1)
        best = max(best, 0.6 * seq + 0.4 * overlap)
    return best


def suggest_mappings(
    df: pd.DataFrame,
    spec: Dict[str, Dict[str, Any]],
    already_mapped: Optional[Dict[str, Optional[str]]] = None,
) -> List[Inference]:
    """Propose canonical mappings for unmapped columns.

    spec: {canonical: {"label": str, "aliases": [str], "required": bool}}
    already_mapped: {canonical: column_or_None} — mapped columns are excluded.
    Returns one Inference per (unmapped column × best canonical), sorted by
    confidence desc; callers surface top suggestions for human confirmation.
    """
    mapped_cols = {c for c in (already_mapped or {}).values() if c}
    unmapped = [c for c in df.columns if c not in mapped_cols]

    inferences: List[Inference] = []
    for canonical, meta in spec.items():
        if (already_mapped or {}).get(canonical):
            continue
        aliases = list(meta.get("aliases", [])) + [canonical]
        expected = _EXPECTED_PROFILE.get(canonical)

        for col in unmapped:
            profile = profile_column(df[col])
            name = _name_score(_tokens(col), aliases)

            if expected:
                if profile.kind == expected:
                    confidence = min(1.0, name + 0.30)
                    why = f"values match the {expected} fingerprint"
                elif profile.kind in ("boolean", "datetime", "priority_like", "state_like", "numeric") \
                        and profile.kind != "categorical":
                    confidence = max(0.0, name - 0.45)
                    why = f"values look like {profile.kind}, not {expected}"
                else:
                    if name < 0.35:
                        continue  # weak name + neutral profile: not worth asking
                    confidence = name
                    why = "value fingerprint is neutral"
            else:
                confidence = name
                why = "name similarity only"

            if confidence <= 0.25:
                continue
            rationale = (
                f"name similarity {name:.2f} vs aliases {aliases[:3]}; {why}"
                if name > 0.25
                else why
            )
            inferences.append(Inference(
                column=col, canonical=canonical, confidence=round(confidence, 2),
                rationale=rationale, name_score=round(name, 2), profile=profile,
            ))

    inferences.sort(key=lambda i: i.confidence, reverse=True)
    return inferences
