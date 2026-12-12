"""Supabase client access for the OSIL platform layer.

supabase-py is imported lazily so the analytics engine and the demo path keep
working when no backend is configured. Environment variables (set in
deployment secrets, never in the repo):

    SUPABASE_URL                  project URL
    SUPABASE_ANON_KEY             browser-safe key (user-context queries)
    SUPABASE_SERVICE_ROLE_KEY   server-only key (connectors, webhooks)

"""
from __future__ import annotations

import os
from typing import Optional


class BackendNotConfigured(RuntimeError):
    """Raised when a platform operation needs Supabase env that is missing."""


def _missing(names: list) -> list:
    return [n for n in names if not os.environ.get(n)]


def get_service_client():
    """Service-role client. Bypasses RLS — server-side ONLY."""
    missing = _missing(["SUPABASE_URL", "SUPABASE_SERVICE_ROLE_KEY"])
    if missing:
        raise BackendNotConfigured(
            f"Set {', '.join(missing)} in the deployment environment to enable "
            "OSIL platform persistence."
        )
    try:
        from supabase import create_client
    except ImportError as exc:
        raise BackendNotConfigured(
            "supabase-py is not installed. Add it with: pip install supabase"
        ) from exc
    return create_client(
        os.environ["SUPABASE_URL"], os.environ["SUPABASE_SERVICE_ROLE_KEY"]
    )


def get_user_client(access_token: Optional[str] = None):
    """Client honoring RLS as the signed-in user.

    Pass the user's JWT (from Supabase Auth, Phase 2) to act in user context;
    RLS then enforces org isolation at the database.
    """
    missing = _missing(["SUPABASE_URL", "SUPABASE_ANON_KEY"])
    if missing:
        raise BackendNotConfigured(
            f"Set {', '.join(missing)} in the deployment environment."
        )
    try:
        from supabase import create_client
    except ImportError as exc:
        raise BackendNotConfigured(
            "supabase-py is not installed. Add it with: pip install supabase"
        ) from exc
    options = None
    if access_token:
        from supabase.client import ClientOptions

        options = ClientOptions(persist_session=False)
    client = create_client(
        os.environ["SUPABASE_URL"], os.environ["SUPABASE_ANON_KEY"], options=options
    )
    if access_token:
        client.postgrest.auth(access_token)
    return client
