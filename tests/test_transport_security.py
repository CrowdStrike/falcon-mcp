"""Host and Origin validation for HTTP transports."""

import asyncio
import os
import sys
from unittest.mock import MagicMock, patch

from mcp.server.transport_security import TransportSecurityMiddleware
from starlette.requests import Request

from falcon_mcp.server import FalconMCPServer, parse_args


def _server(**kwargs):
    """Construct a server without contacting the Falcon API."""
    with (
        patch("falcon_mcp.server.FalconClient") as client_class,
        patch("falcon_mcp.server.registry") as registry,
    ):
        client_class.return_value = MagicMock()
        client_class.return_value.authenticate.return_value = True
        registry.get_module_names.return_value = []
        registry.get_available_modules.return_value = {}
        return FalconMCPServer(**kwargs)


def _status(server, host, origin=None):
    """Apply the SDK's HTTP request validator to synthetic headers."""
    headers = [(b"host", host.encode())]
    if origin is not None:
        headers.append((b"origin", origin.encode()))
    request = Request({"type": "http", "headers": headers, "method": "GET", "path": "/mcp"})
    middleware = TransportSecurityMiddleware(server.server.settings.transport_security)
    response = asyncio.run(middleware.validate_request(request))
    return response.status_code if response else 200


def test_unkeyed_nonloopback_rejects_foreign_host_and_origin():
    """A network bind without a key rejects foreign Host and Origin headers."""
    server = _server(host="0.0.0.0")
    assert _status(server, "attacker.example", "http://attacker.example") == 421
    assert _status(server, "localhost:8000", "http://attacker.example") == 403


def test_configured_hosts_and_origins_are_allowed():
    """Explicit Host and Origin entries permit an unkeyed network client."""
    server = _server(
        host="0.0.0.0",
        allowed_hosts=["mcp.example:8000"],
        allowed_origins=["https://client.example"],
    )
    assert _status(server, "attacker.example") == 421
    assert _status(server, "mcp.example:8000", "https://client.example") == 200
    assert _status(server, "mcp.example:8000", "https://attacker.example") == 403


def test_loopback_and_keyed_deployments_keep_sdk_defaults():
    """The new guard applies only to unkeyed non-loopback binds."""
    assert _status(_server(host="0.0.0.0"), "attacker.example") == 421
    loopback = _server(host="127.0.0.1")
    assert _status(loopback, "attacker.example") == 421
    assert _status(loopback, "localhost:8000", "http://localhost:8000") == 200
    keyed = _server(host="0.0.0.0", api_key="secret")
    assert _status(keyed, "attacker.example", "http://attacker.example") == 200


def test_allowed_headers_cli_overrides_environment():
    """The CLI lists override the corresponding environment defaults."""
    with (
        patch.dict(os.environ, {
            "FALCON_MCP_ALLOWED_HOSTS": "env.example:8000",
            "FALCON_MCP_ALLOWED_ORIGINS": "https://env.example",
        }),
        patch.object(sys, "argv", ["falcon-mcp"]),
    ):
        args = parse_args()
        assert args.allowed_hosts == ["env.example:8000"]
        assert args.allowed_origins == ["https://env.example"]
        with patch.object(sys, "argv", [
            "falcon-mcp",
            "--allowed-hosts", "cli.example:8000",
            "--allowed-origins", "https://cli.example",
        ]):
            args = parse_args()
        assert args.allowed_hosts == ["cli.example:8000"]
        assert args.allowed_origins == ["https://cli.example"]
