"""Apollo.io Task tools."""

from __future__ import annotations

from typing import Annotated

from fastmcp import FastMCP, Context

tasks_server = FastMCP("Tasks")


@tasks_server.tool
async def search_tasks(
    ctx: Context,
    open_factor_id: Annotated[str | None, "Filter by contact or deal ID"] = None,
    type: Annotated[str | None, "Task type filter (e.g. 'call', 'action_item', 'linkedin')"] = None,
    status: Annotated[str | None, "Task status filter"] = None,
    page: Annotated[int, "Page number"] = 1,
    per_page: Annotated[int, "Results per page"] = 25,
) -> dict:
    """Search tasks in Apollo. Requires master API key."""
    client = ctx.lifespan_context["apollo"]
    body: dict = {"page": page, "per_page": per_page}
    if open_factor_id:
        body["open_factor_id"] = open_factor_id
    if type:
        body["type"] = type
    if status:
        body["status"] = status
    return await client.post("/api/v1/tasks/search", json=body)


@tasks_server.tool
async def create_task(
    ctx: Context,
    contact_id: Annotated[str, "Contact ID the task is for"],
    type: Annotated[str, "Task type: 'call', 'action_item', or 'linkedin'"],
    priority: Annotated[str, "Priority: 'high', 'medium', or 'low'"] = "medium",
    due_at: Annotated[str | None, "Due date in ISO 8601 format (e.g. '2025-12-31T00:00:00Z')"] = None,
    note: Annotated[str | None, "Task note/description"] = None,
) -> dict:
    """Create a new task for a contact. Requires master API key."""
    client = ctx.lifespan_context["apollo"]
    body: dict = {"contact_id": contact_id, "type": type, "priority": priority}
    if due_at:
        body["due_at"] = due_at
    if note:
        body["note"] = note
    return await client.post("/api/v1/tasks", json=body)
