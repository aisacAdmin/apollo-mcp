"""Apollo.io MCP Server — exposes Apollo CRM endpoints as MCP tools."""

from __future__ import annotations

from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastmcp import FastMCP

from client import ApolloClient
from tools.contacts import contacts_server
from tools.people import people_server
from tools.organizations import organizations_server
from tools.sequences import sequences_server
from tools.tasks import tasks_server
from tools.deals import deals_server

load_dotenv()


@asynccontextmanager
async def lifespan(server: FastMCP):
    """Create the shared Apollo HTTP client on startup, close on shutdown."""
    client = ApolloClient()
    try:
        yield {"apollo": client}
    finally:
        await client.close()


mcp = FastMCP(
    "Apollo.io",
    instructions="MCP server for Apollo.io CRM — contacts, enrichment, sequences, tasks, and deals",
    lifespan=lifespan,
)

mcp.mount(contacts_server)
mcp.mount(people_server)
mcp.mount(organizations_server)
mcp.mount(sequences_server)
mcp.mount(tasks_server)
mcp.mount(deals_server)

if __name__ == "__main__":
    mcp.run()
