"""Streamable HTTP entry point for a read-only CoinSpot MCP deployment.

Added in the zabiz1239-collab fork. It wraps the upstream server unchanged and
refuses to start if trading or withdrawal tools could be exposed.
"""

from __future__ import annotations

import os
import sys

from starlette.requests import Request
from starlette.responses import JSONResponse

from mcp.server.transport_security import TransportSecuritySettings

from coinspot_mcp.client import env_flag
from coinspot_mcp.server import (
    TRADING_TOOL_NAMES,
    WITHDRAWAL_TOOL_NAMES,
    apply_tool_exposure_policy,
    mcp,
)

FORBIDDEN_TOOL_NAMES = frozenset(TRADING_TOOL_NAMES + WITHDRAWAL_TOOL_NAMES)

# Read-only tools that call CoinSpot's full-access API. They cannot trade, but
# with a read-only key they only return errors, so this deployment hides them.
FULL_ACCESS_ONLY_TOOL_NAMES = (
    "quote_buy_now",
    "quote_sell_now",
    "quote_swap_now",
    "get_coin_deposit_address",
    "get_buy_now_coin_list",
    "get_sell_now_coin_list",
)


def registered_tool_names() -> set[str]:
    return {tool.name for tool in mcp._tool_manager.list_tools()}  # noqa: SLF001


def assert_read_only() -> None:
    """Exit if any switch or registered tool would allow trading or withdrawals."""
    for flag in ("COINSPOT_ALLOW_TRADING", "COINSPOT_ALLOW_WITHDRAWALS"):
        if env_flag(flag):
            sys.exit(f"Refusing to start: {flag} must be false for this deployment.")
    apply_tool_exposure_policy()
    leaked = registered_tool_names() & FORBIDDEN_TOOL_NAMES
    if leaked:
        sys.exit(f"Refusing to start: privileged tools registered: {sorted(leaked)}")


@mcp.custom_route("/healthz", methods=["GET"])
async def healthz(_: Request) -> JSONResponse:
    return JSONResponse(
        {
            "ok": True,
            "service": "coinspot-mcp",
            "read_only": not (FORBIDDEN_TOOL_NAMES & registered_tool_names()),
        }
    )


def _allowed_hosts() -> list[str]:
    raw = os.getenv("COINSPOT_MCP_ALLOWED_HOSTS", "")
    return [h.strip() for h in raw.split(",") if h.strip()]


def hide_full_access_only_tools() -> None:
    for name in FULL_ACCESS_ONLY_TOOL_NAMES:
        if name in registered_tool_names():
            mcp.remove_tool(name)


def main() -> None:
    assert_read_only()
    hide_full_access_only_tools()
    hosts = _allowed_hosts()
    security = TransportSecuritySettings(
        enable_dns_rebinding_protection=bool(hosts),
        allowed_hosts=hosts,
        allowed_origins=[f"https://{h.split(':')[0]}" for h in hosts],
    )
    mcp.run(
        transport="streamable-http",
        host=os.getenv("COINSPOT_MCP_HOST", "0.0.0.0"),
        port=int(os.getenv("COINSPOT_MCP_PORT", "8000")),
        streamable_http_path="/mcp",
        stateless_http=True,
        json_response=True,
        transport_security=security,
    )


if __name__ == "__main__":
    main()
