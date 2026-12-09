"""The HTTP deployment must never expose trading or withdrawal tools."""

import pytest

from coinspot_mcp import http


def test_refuses_trading_flag(monkeypatch):
    monkeypatch.setenv("COINSPOT_ALLOW_TRADING", "true")
    with pytest.raises(SystemExit):
        http.assert_read_only()


def test_refuses_withdrawal_flag(monkeypatch):
    monkeypatch.setenv("COINSPOT_ALLOW_WITHDRAWALS", "1")
    with pytest.raises(SystemExit):
        http.assert_read_only()


def test_read_only_tool_list(monkeypatch):
    monkeypatch.setenv("COINSPOT_ALLOW_TRADING", "false")
    monkeypatch.setenv("COINSPOT_ALLOW_WITHDRAWALS", "false")
    http.assert_read_only()
    names = http.registered_tool_names()
    assert not names & http.FORBIDDEN_TOOL_NAMES
    assert {"get_latest_prices", "get_my_balances", "get_my_order_history"} <= names


def test_full_access_only_tools_hidden(monkeypatch):
    monkeypatch.delenv("COINSPOT_ALLOW_TRADING", raising=False)
    monkeypatch.delenv("COINSPOT_ALLOW_WITHDRAWALS", raising=False)
    manager = http.mcp._tool_manager  # noqa: SLF001
    monkeypatch.setattr(manager, "_tools", dict(manager._tools))  # restored after test
    http.assert_read_only()
    http.hide_full_access_only_tools()
    assert not http.registered_tool_names() & set(http.FULL_ACCESS_ONLY_TOOL_NAMES)
