"""Tenancy: org context and role checks for the OSIL platform layer.

Role hierarchy: viewer < analyst < admin < owner.
Pure logic over query results — unit-testable without a database.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Optional


ROLE_HIERARCHY = {"viewer": 1, "analyst": 2, "admin": 3, "owner": 4}


@dataclass(frozen=True)
class OrgContext:
    org_id: str
    slug: str
    name: str
    role: str

    def has_role(self, minimum: str) -> bool:
        return ROLE_HIERARCHY.get(self.role, 0) >= ROLE_HIERARCHY.get(minimum, 99)


def list_user_orgs(user_client) -> List[OrgContext]:
    """All orgs the signed-in user belongs to (RLS enforces correctness)."""
    resp = (
        user_client.table("organization_members")
        .select("role, organizations(id, slug, name)")
        .execute()
    )
    orgs: List[OrgContext] = []
    for row in getattr(resp, "data", None) or []:
        org = row.get("organizations") or {}
        orgs.append(
            OrgContext(
                org_id=str(org.get("id")),
                slug=str(org.get("slug")),
                name=str(org.get("name")),
                role=str(row.get("role", "viewer")),
            )
        )
    return orgs


def require_org(
    contexts: Iterable[OrgContext], org_id: str
) -> OrgContext:
    """Return the context for org_id if the user is a member, else refuse.

    Never silently fall back to another org — a wrong org id is a bug or an
    attack, and must fail loudly.
    """
    for ctx in contexts:
        if ctx.org_id == org_id:
            return ctx
    raise PermissionError("You are not a member of that organization.")


def require_role(ctx: OrgContext, minimum: str) -> None:
    if not ctx.has_role(minimum):
        raise PermissionError(
            f"Requires {minimum} role or higher in {ctx.name}."
        )


def first_org(contexts: List[OrgContext]) -> Optional[OrgContext]:
    return contexts[0] if contexts else None
