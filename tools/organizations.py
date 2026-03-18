"""Apollo.io Organization tools."""

from __future__ import annotations

from typing import Annotated

from fastmcp import FastMCP, Context

organizations_server = FastMCP("Organizations")


@organizations_server.tool
async def search_organizations(
    ctx: Context,
    q_organization_name: Annotated[str | None, "Organization name to search"] = None,
    organization_num_employees_ranges: Annotated[
        list[str] | None, "Employee range filters, e.g. ['1,10', '11,50']"
    ] = None,
    page: Annotated[int, "Page number (1-indexed)"] = 1,
    per_page: Annotated[int, "Results per page (max 100)"] = 25,
) -> dict:
    """Search organizations in Apollo."""
    client = ctx.lifespan_context["apollo"]
    body: dict = {"page": page, "per_page": per_page}
    if q_organization_name:
        body["q_organization_name"] = q_organization_name
    if organization_num_employees_ranges:
        body["organization_num_employees_ranges"] = organization_num_employees_ranges
    return await client.post("/api/v1/mixed_companies/search", json=body)


@organizations_server.tool
async def enrich_organization(
    ctx: Context,
    domain: Annotated[str, "Company domain (e.g. 'apollo.io')"],
) -> dict:
    """Enrich an organization by its domain. Consumes credits."""
    client = ctx.lifespan_context["apollo"]
    return await client.get("/api/v1/organizations/enrich", params={"domain": domain})


@organizations_server.tool
async def get_organization(
    ctx: Context,
    organization_id: Annotated[str, "The Apollo organization ID"],
) -> dict:
    """Get a single organization by ID. Requires a master API key."""
    client = ctx.lifespan_context["apollo"]
    return await client.get(f"/api/v1/organizations/{organization_id}")
