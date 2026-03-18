"""Apollo.io Contact tools."""

from __future__ import annotations

from typing import Annotated

from fastmcp import FastMCP, Context

contacts_server = FastMCP("Contacts")


@contacts_server.tool
async def search_contacts(
    ctx: Context,
    q_keywords: Annotated[str | None, "Search keywords (name, title, company)"] = None,
    contact_stage_ids: Annotated[list[str] | None, "Filter by contact stage IDs"] = None,
    sort_by_field: Annotated[str | None, "Field to sort by (e.g. 'contact_last_activity_date')"] = None,
    sort_ascending: Annotated[bool, "Sort ascending if true"] = False,
    page: Annotated[int, "Page number (1-indexed)"] = 1,
    per_page: Annotated[int, "Results per page (max 100)"] = 25,
) -> dict:
    """Search Apollo contacts with keywords, filters, and pagination."""
    client = ctx.lifespan_context["apollo"]
    body: dict = {"page": page, "per_page": per_page, "sort_ascending": sort_ascending}
    if q_keywords:
        body["q_keywords"] = q_keywords
    if contact_stage_ids:
        body["contact_stage_ids"] = contact_stage_ids
    if sort_by_field:
        body["sort_by_field"] = sort_by_field
    return await client.post("/api/v1/contacts/search", json=body)


@contacts_server.tool
async def get_contact(
    ctx: Context,
    contact_id: Annotated[str, "The Apollo contact ID"],
) -> dict:
    """Get a single contact by ID. Requires a master API key."""
    client = ctx.lifespan_context["apollo"]
    return await client.get(f"/api/v1/contacts/{contact_id}")


@contacts_server.tool
async def create_contact(
    ctx: Context,
    first_name: Annotated[str, "First name"],
    last_name: Annotated[str, "Last name"],
    email: Annotated[str | None, "Email address"] = None,
    organization_name: Annotated[str | None, "Company name"] = None,
    title: Annotated[str | None, "Job title"] = None,
    phone: Annotated[str | None, "Phone number"] = None,
) -> dict:
    """Create a new contact in Apollo."""
    client = ctx.lifespan_context["apollo"]
    body: dict = {"first_name": first_name, "last_name": last_name}
    if email:
        body["email"] = email
    if organization_name:
        body["organization_name"] = organization_name
    if title:
        body["title"] = title
    if phone:
        body["phone_numbers"] = [{"raw_number": phone}]
    return await client.post("/api/v1/contacts", json=body)


@contacts_server.tool
async def update_contact(
    ctx: Context,
    contact_id: Annotated[str, "The Apollo contact ID"],
    first_name: Annotated[str | None, "First name"] = None,
    last_name: Annotated[str | None, "Last name"] = None,
    email: Annotated[str | None, "Email address"] = None,
    title: Annotated[str | None, "Job title"] = None,
    organization_name: Annotated[str | None, "Company name"] = None,
) -> dict:
    """Update an existing contact's fields."""
    client = ctx.lifespan_context["apollo"]
    body: dict = {}
    for key, val in [
        ("first_name", first_name),
        ("last_name", last_name),
        ("email", email),
        ("title", title),
        ("organization_name", organization_name),
    ]:
        if val is not None:
            body[key] = val
    return await client.patch(f"/api/v1/contacts/{contact_id}", json=body)


@contacts_server.tool
async def delete_contact(
    ctx: Context,
    contact_id: Annotated[str, "The Apollo contact ID"],
) -> dict:
    """Delete a contact by ID."""
    client = ctx.lifespan_context["apollo"]
    return await client.delete(f"/api/v1/contacts/{contact_id}")


@contacts_server.tool
async def bulk_create_contacts(
    ctx: Context,
    contacts: Annotated[
        list[dict],
        "List of contact dicts (max 100). Each should have first_name, last_name, and optionally email, organization_name, title.",
    ],
) -> dict:
    """Bulk create up to 100 contacts at once."""
    if len(contacts) > 100:
        return {"error": "Maximum 100 contacts per bulk request"}
    client = ctx.lifespan_context["apollo"]
    return await client.post("/api/v1/contacts/bulk_create", json={"contacts": contacts})
