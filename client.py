"""Shared Apollo.io HTTP client with error handling."""

from __future__ import annotations

import os

import httpx


class ApolloClient:
    """Async HTTP client for Apollo.io API.

    Sends the API key both in the x-api-key header and in the request body
    for POST/PATCH requests, since some Apollo endpoints require it in the body.
    """

    BASE_URL = "https://api.apollo.io"
    TIMEOUT = 30.0

    def __init__(self) -> None:
        self.api_key = os.environ.get("APOLLO_API_KEY", "")
        if not self.api_key:
            raise ValueError("APOLLO_API_KEY environment variable is required")
        self._client = httpx.AsyncClient(
            base_url=self.BASE_URL,
            headers={
                "x-api-key": self.api_key,
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            timeout=self.TIMEOUT,
        )

    async def close(self) -> None:
        await self._client.aclose()

    # ------------------------------------------------------------------
    # Response handling
    # ------------------------------------------------------------------

    async def _handle_response(self, response: httpx.Response) -> dict:
        """Normalize HTTP errors into descriptive dicts."""
        if response.status_code == 401:
            return {"error": "Invalid or missing API key (401 Unauthorized)", "status": 401}
        if response.status_code == 429:
            return {"error": "Rate limit exceeded. Wait and retry.", "status": 429}
        if response.status_code == 422:
            try:
                detail = response.json()
            except Exception:
                detail = response.text
            return {"error": "Validation error (422)", "status": 422, "detail": detail}
        if response.status_code == 404:
            return {"error": "Resource not found (404)", "status": 404}
        if response.status_code >= 400:
            try:
                detail = response.json()
            except Exception:
                detail = response.text
            return {"error": f"HTTP {response.status_code}", "detail": detail}
        try:
            return response.json()
        except Exception:
            return {"raw": response.text}

    # ------------------------------------------------------------------
    # HTTP methods
    # ------------------------------------------------------------------

    def _inject_api_key(self, body: dict | None) -> dict:
        """Inject api_key into the request body for endpoints that need it."""
        body = body or {}
        body.setdefault("api_key", self.api_key)
        return body

    async def get(self, path: str, params: dict | None = None) -> dict:
        try:
            resp = await self._client.get(path, params=params)
        except httpx.HTTPError as exc:
            return {"error": f"Request failed: {exc}"}
        return await self._handle_response(resp)

    async def post(self, path: str, json: dict | None = None) -> dict:
        try:
            resp = await self._client.post(path, json=self._inject_api_key(json))
        except httpx.HTTPError as exc:
            return {"error": f"Request failed: {exc}"}
        return await self._handle_response(resp)

    async def patch(self, path: str, json: dict | None = None) -> dict:
        try:
            resp = await self._client.patch(path, json=self._inject_api_key(json))
        except httpx.HTTPError as exc:
            return {"error": f"Request failed: {exc}"}
        return await self._handle_response(resp)

    async def delete(self, path: str) -> dict:
        try:
            resp = await self._client.delete(path)
        except httpx.HTTPError as exc:
            return {"error": f"Request failed: {exc}"}
        return await self._handle_response(resp)
