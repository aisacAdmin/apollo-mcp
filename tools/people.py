"""Apollo.io People Enrichment tools."""

from __future__ import annotations

from typing import Annotated

from fastmcp import FastMCP, Context

people_server = FastMCP("People")


@people_server.tool
async def enrich_person(
    ctx: Context,
    email: Annotated[str | None, "Email address to match"] = None,
    first_name: Annotated[str | None, "First name"] = None,
    last_name: Annotated[str | None, "Last name"] = None,
    organization_name: Annotated[str | None, "Company name"] = None,
    domain: Annotated[str | None, "Company domain (e.g. 'apollo.io')"] = None,
    linkedin_url: Annotated[str | None, "LinkedIn profile URL"] = None,
) -> dict:
    """Enrich a person's profile with Apollo data. Provide email OR name+company for best results."""
    body: dict = {}
    for key, val in [
        ("email", email),
        ("first_name", first_name),
        ("last_name", last_name),
        ("organization_name", organization_name),
        ("domain", domain),
        ("linkedin_url", linkedin_url),
    ]:
        if val:
            body[key] = val
    if not body:
        return {"error": "Provide at least email or first_name+last_name+organization_name"}
    client = ctx.lifespan_context["apollo"]
    return await client.post("/api/v1/people/match", json=body)


@people_server.tool
async def bulk_enrich_people(
    ctx: Context,
    details: Annotated[
        list[dict],
        "List of person dicts (max 10). Each can have email, first_name, last_name, organization_name, domain.",
    ],
) -> dict:
    """Bulk enrich up to 10 people at once."""
    if len(details) > 10:
        return {"error": "Maximum 10 people per bulk enrichment request"}
    client = ctx.lifespan_context["apollo"]
    return await client.post("/api/v1/people/bulk_match", json={"details": details})
