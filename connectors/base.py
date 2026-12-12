"""ITSM connector interface.

A connector pulls raw operational datasets from a customer platform and
hands them to the existing engine as DataFrames — the engine's column-mapping
UI (app.py) already normalizes vendor-specific schemas, so connectors stay
deliberately thin. Credentials NEVER come from connector_configs.config;
they resolve from deployment secrets via the row's credentials_ref.

Phase 3 completes the implementations; Phase 1 lands the contract.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Dict, Protocol, Tuple, runtime_checkable

import pandas as pd

SUPPORTED_DATASETS = ("incidents", "changes", "problems", "requests")


@dataclass(frozen=True)
class ConnectorResult:
    dataset: str
    dataframe: pd.DataFrame
    row_count: int


@runtime_checkable
class ITSMConnector(Protocol):
    """Contract every ITSM connector implements."""

    platform: str  # matches connector_configs.platform check constraint

    def test_connection(self) -> Tuple[bool, str]:
        """Return (ok, message) — message is user-facing."""
        ...

    def fetch_dataset(self, dataset: str, since: date, until: date) -> ConnectorResult:
        """Fetch one dataset for the window [since, until].

        Raises ValueError for unsupported datasets; raises ConnectorError
        for transport/auth failures (message is user-facing).
        """
        ...


class ConnectorError(RuntimeError):
    """User-facing connector failure (bad credentials, unreachable instance)."""
