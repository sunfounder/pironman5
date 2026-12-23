"""Local REST API client for the SunFounder Pironman 5 software stack."""

from __future__ import annotations

import asyncio

import aiohttp


class PironmanApiError(Exception):
    """Raised when the local Pironman 5 API cannot be reached or reports an error."""


class PironmanApi:
    """Thin client for http://<host>:34001/api/v1.0/."""

    def __init__(self, session: aiohttp.ClientSession, host: str, port: int = 34001, timeout: float = 10) -> None:
        self._session = session
        self._base = f"http://{host}:{port}/api/v1.0"
        self._timeout = aiohttp.ClientTimeout(total=timeout)

    async def _request(self, method: str, path: str, payload: dict | None = None):
        try:
            async with self._session.request(
                method, f"{self._base}/{path}", json=payload, timeout=self._timeout
            ) as response:
                if response.status != 200:
                    raise PironmanApiError(f"{path}: HTTP {response.status}")
                body = await response.json(content_type=None)
        except (aiohttp.ClientError, asyncio.TimeoutError, ValueError) as err:
            raise PironmanApiError(str(err)) from err
        if isinstance(body, dict) and body.get("status") is False:
            raise PironmanApiError(str(body.get("error") or f"{path} failed"))
        return body

    async def async_get_device_info(self) -> dict:
        body = await self._request("GET", "get-device-info")
        return body.get("data") or {}

    async def async_get_data(self) -> dict:
        body = await self._request("GET", "get-data")
        return body.get("data") or {}

    async def async_get_config(self) -> dict:
        body = await self._request("GET", "get-config")
        data = body.get("data") or {}
        return data.get("system", data)

    async def async_post(self, path: str, payload: dict | None = None) -> None:
        await self._request("POST", path, payload if payload is not None else {})
