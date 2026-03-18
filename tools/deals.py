"""Apollo.io Deal (opportunity) tools."""

from __future__ import annotations

from typing import Annotated

from fastmcp import FastMCP, Context

deals_server = FastMCP("Deals")


@deals_server.tool
async def search_deals(
    ctx: Context,
    q_keywords: Annotated[str | None, "Search keywords"] = None,
    sort_by_field: Annotated[str | None, "Field to sort by"] = None,
    sort_ascending: Annotated[bool, "Sort ascending"] = False,
    page: Annotated[int, "Page number"] = 1,
    per_page: Annotated[int, "Results per page"] = 25,
) -> dict:
    """Search deals (opportunities) in Apollo. Requires master API key."""
    client = ctx.lifespan_context["apollo"]
    params: dict = {"page": page, "per_page": per_page, "sort_ascending": sort_ascending}
    if q_keywords:
        params["q_keywords"] = q_keywords
    if sort_by_field:
        params["sort_by_field"] = sort_by_field
    return await client.get("/api/v1/opportunities/search", params=params)


@deals_server.tool
async def create_deal(
    ctx: Context,
    name: Annotated[str, "Deal name"],
    contact_id: Annotated[str, "Primary contact ID"],
    amount: Annotated[float | None, "Deal amount in dollars"] = None,
    stage_name: Annotated[str | None, "Pipeline stage name"] = None,
    close_date: Annotated[str | None, "Expected close date (ISO 8601, e.g. '2025-12-31')"] = None,
) -> dict:
    """Create a new deal (opportunity). Requires master API key."""
    client = ctx.lifespan_context["apollo"]
    body: dict = {"name": name, "contact_id": contact_id}
    if amount is not None:
        body["amount"] = amount
    if stage_name:
        body["stage_name"] = stage_name
    if close_date:
        body["close_date"] = close_date
    return await client.post("/api/v1/opportunities", json=body)
