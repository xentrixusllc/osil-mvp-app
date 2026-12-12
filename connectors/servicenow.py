"""ServiceNow connector — Table API skeleton (Phase 3 completes the sync loop).

Auth: OAuth bearer token (preferred) or basic auth from DEPLOYMENT SECRETS,
never from connector_configs. The row's config jsonb holds non-secret
settings only: instance_url, table overrides, page_size.

Reference: ServiceNow Table API GET /api/now/table/{table}
  ?sysparm_query=sys_created_on>=since^sys_created_on<=until
  &sysparm_limit=page_size&sysparm_offset=<n>&sysparm_display_value=true
"""
from __future__ import annotations

import base64
import json
from dataclasses import dataclass
from datetime import date
from typing import Dict, List, Optional, Tuple
from urllib import error, request

import pandas as pd

from connectors.base import ConnectorError, ConnectorResult

TABLE_BY_DATASET: Dict[str, str] = {
    "incidents": "incident",
    "changes": "change_request",
    "problems": "problem",
    "requests": "sc_request",
}

DEFAULT_PAGE_SIZE = 5000


@dataclass
class ServiceNowCredentials:
    """Resolved from deployment secrets (see db.py / credentials_ref)."""

    instance_url: str
    bearer_token: Optional[str] = None
    username: Optional[str] = None
    password: Optional[str] = None

    def headers(self) -> Dict[str, str]:
        if self.bearer_token:
            return {"Authorization": f"Bearer {self.bearer_token}"}
        if self.username and self.password:
            raw = f"{self.username}:{self.password}".encode("utf-8")
            return {"Authorization": "Basic " + base64.b64encode(raw).decode("ascii")}
        raise ConnectorError(
            "ServiceNow credentials missing: set a bearer token or username/password "
            "in the deployment secret referenced by this connector."
        )


class ServiceNowConnector:
    platform = "servicenow"

    def __init__(self, credentials: ServiceNowCredentials, config: Optional[dict] = None):
        self.credentials = credentials
        self.config = config or {}
        self.page_size = int(self.config.get("page_size", DEFAULT_PAGE_SIZE))

    def table_for(self, dataset: str) -> str:
        if dataset not in TABLE_BY_DATASET:
            raise ValueError(
                f"Unsupported dataset '{dataset}'. Supported: {', '.join(TABLE_BY_DATASET)}"
            )
        override = self.config.get("tables", {}).get(dataset)
        return str(override) if override else TABLE_BY_DATASET[dataset]

    def _get(self, table: str, sysparm_query: str, offset: int) -> List[dict]:
        url = (
            f"{self.credentials.instance_url.rstrip('/')}/api/now/table/{table}"
            f"?sysparm_query={request.pathname2url(sysparm_query)}"
            f"&sysparm_limit={self.page_size}&sysparm_offset={offset}"
            f"&sysparm_display_value=true"
        )
        req = request.Request(url, headers=self.credentials.headers())
        try:
            with request.urlopen(req, timeout=60) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
        except error.HTTPError as exc:
            if exc.code in (401, 403):
                raise ConnectorError(
                    "ServiceNow rejected the credentials (401/403). Check the secret."
                ) from exc
            raise ConnectorError(f"ServiceNow HTTP {exc.code}: {exc.reason}") from exc
        except error.URLError as exc:
            raise ConnectorError(f"Cannot reach ServiceNow instance: {exc.reason}") from exc
        return list(payload.get("result") or [])

    def test_connection(self) -> Tuple[bool, str]:
        try:
            rows = self._get("incident", "sys_created_on>=1990-01-01^ORDERBYDESCsys_created_on", 0)
        except ConnectorError as exc:
            return False, str(exc)
        sample = rows[0].get("sys_id") if rows else "no rows"
        return True, f"Connected. Sample incident sys_id: {sample}"

    def fetch_dataset(self, dataset: str, since: date, until: date) -> ConnectorResult:
        table = self.table_for(dataset)
        query = (
            f"sys_created_on>={since.isoformat()}^"
            f"sys_created_on<={until.isoformat()}"
        )
        rows: List[dict] = []
        offset = 0
        while True:
            page = self._get(table, query, offset)
            rows.extend(page)
            if len(page) < self.page_size:  # partial page = last page
                break
            offset += self.page_size
        df = pd.DataFrame(rows)
        return ConnectorResult(dataset=dataset, dataframe=df, row_count=len(df))
