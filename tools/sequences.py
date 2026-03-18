"""Apollo.io Sequence (emailer campaign) tools."""

from __future__ import annotations

from typing import Annotated

from fastmcp import FastMCP, Context

sequences_server = FastMCP("Sequences")


@sequences_server.tool
async def search_sequences(
    ctx: Context,
    q_name: Annotated[str | None, "Sequence name to search for"] = None,
    page: Annotated[int, "Page number"] = 1,
    per_page: Annotated[int, "Results per page"] = 25,
) -> dict:
    """List or search email sequences (emailer campaigns). Requires master API key."""
    client = ctx.lifespan_context["apollo"]
    body: dict = {"page": page, "per_page": per_page}
    if q_name:
        body["q_name"] = q_name
    return await client.post("/api/v1/emailer_campaigns/search", json=body)


@sequences_server.tool
async def get_sequence(
    ctx: Context,
    sequence_id: Annotated[str, "The sequence (emailer campaign) ID"],
) -> dict:
    """Get details of a specific sequence."""
    client = ctx.lifespan_context["apollo"]
    return await client.get(f"/api/v1/emailer_campaigns/{sequence_id}")


@sequences_server.tool
async def add_contacts_to_sequence(
    ctx: Context,
    sequence_id: Annotated[str, "The sequence ID to add contacts to"],
    contact_ids: Annotated[list[str], "List of contact IDs to add"],
    email_account_id: Annotated[str, "Email account ID to send from (use list_email_accounts to find it)"],
) -> dict:
    """Add contacts to an email sequence. Requires master API key."""
    client = ctx.lifespan_context["apollo"]
    return await client.post(
        f"/api/v1/emailer_campaigns/{sequence_id}/add_contact_ids",
        json={
            "contact_ids": contact_ids,
            "emailer_campaign_id": sequence_id,
            "send_email_from_email_account_id": email_account_id,
        },
    )


@sequences_server.tool
async def remove_contacts_from_sequence(
    ctx: Context,
    sequence_id: Annotated[str, "The sequence ID"],
    contact_ids: Annotated[list[str], "Contact IDs to remove from the sequence"],
) -> dict:
    """Remove or stop contacts from a sequence. Requires master API key."""
    client = ctx.lifespan_context["apollo"]
    return await client.post(
        "/api/v1/emailer_campaigns/remove_or_stop_contact_ids",
        json={
            "contact_ids": contact_ids,
            "emailer_campaign_id": sequence_id,
        },
    )


@sequences_server.tool
async def list_email_accounts(
    ctx: Context,
) -> dict:
    """List all connected email accounts. Useful to get email_account_id for sequences. Requires master API key."""
    client = ctx.lifespan_context["apollo"]
    return await client.get("/api/v1/email_accounts")
