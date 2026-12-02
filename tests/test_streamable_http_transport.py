"""
Tests for streamable-http transport functionality.
"""

import unittest
from unittest.mock import MagicMock, patch

from falcon_mcp.server import FalconMCPServer


class TestStreamableHttpTransport(unittest.TestCase):
    """Test cases for streamable-http transport."""

    @patch("falcon_mcp.server.FalconClient")
    @patch("falcon_mcp.server.FastMCP")
    @patch("falcon_mcp.server.uvicorn")
    @patch("falcon_mcp.server.strip_trailing_slash_middleware", side_effect=lambda app: app)
    @patch("falcon_mcp.server.normalize_content_type_middleware", side_effect=lambda app: app)
    def test_streamable_http_transport_initialization(
        self,
        _mock_ct_mw,
        _mock_slash_mw,
        mock_uvicorn,
        mock_fastmcp,
        mock_client,
    ):
        """Test streamable-http transport initialization."""
        # Setup mocks
        mock_client_instance = MagicMock()
        mock_client_instance.authenticate.return_value = True
        mock_client.return_value = mock_client_instance

        mock_server_instance = MagicMock()
        mock_app = MagicMock()
        mock_server_instance.streamable_http_app.return_value = mock_app
        mock_fastmcp.return_value = mock_server_instance

        # Create server with custom host/port
        server = FalconMCPServer(debug=True, host="0.0.0.0", port=8080)

        # Test streamable-http transport
        server.run("streamable-http")

        # Verify uvicorn was called with correct parameters
        mock_uvicorn.run.assert_called_once_with(
            mock_app, host="0.0.0.0", port=8080, log_level="debug"
        )

        # Verify streamable_http_app was called
        mock_server_instance.streamable_http_app.assert_called_once()

    @patch("falcon_mcp.server.FalconClient")
    @patch("falcon_mcp.server.FastMCP")
    @patch("falcon_mcp.server.uvicorn")
    def test_streamable_http_with_stateless_http_enabled(
        self,
        mock_uvicorn,
        mock_fastmcp,
        mock_client,
    ):
        """Test streamable-http transport with stateless_http enabled."""
        # Setup mocks
        mock_client_instance = MagicMock()
        mock_client_instance.authenticate.return_value = True
        mock_client.return_value = mock_client_instance

        mock_server_instance = MagicMock()
        mock_app = MagicMock()
        mock_server_instance.streamable_http_app.return_value = mock_app
        mock_fastmcp.return_value = mock_server_instance

        # Create server with stateless_http enabled
        server = FalconMCPServer(stateless_http=True)

        # Verify FastMCP was initialized with stateless_http=True
        call_kwargs = mock_fastmcp.call_args[1]
        self.assertTrue(call_kwargs["stateless_http"])

        # Test streamable-http transport
        server.run("streamable-http")

        # Verify streamable_http_app was called (without stateless_http param)
        mock_server_instance.streamable_http_app.assert_called_once()

    @patch("falcon_mcp.server.FalconClient")
    @patch("falcon_mcp.server.FastMCP")
    @patch("falcon_mcp.server.uvicorn")
    def test_streamable_http_with_stateless_http_disabled(
        self,
        mock_uvicorn,
        mock_fastmcp,
        mock_client,
    ):
        """Test streamable-http transport with stateless_http disabled (default)."""
        # Setup mocks
        mock_client_instance = MagicMock()
        mock_client_instance.authenticate.return_value = True
        mock_client.return_value = mock_client_instance

        mock_server_instance = MagicMock()
        mock_app = MagicMock()
        mock_server_instance.streamable_http_app.return_value = mock_app
        mock_fastmcp.return_value = mock_server_instance

        # Create server without stateless_http (defaults to False)
        server = FalconMCPServer()

        # Verify FastMCP was initialized with stateless_http=False
        call_kwargs = mock_fastmcp.call_args[1]
        self.assertFalse(call_kwargs["stateless_http"])

        # Test streamable-http transport
        server.run("streamable-http")

        # Verify streamable_http_app was called (without stateless_http param)
        mock_server_instance.streamable_http_app.assert_called_once()

    @patch("falcon_mcp.server.FalconClient")
    @patch("falcon_mcp.server.FastMCP")
    @patch("falcon_mcp.server.uvicorn")
    def test_sse_transport_with_stateless_http_enabled(
        self,
        mock_uvicorn,
        mock_fastmcp,
        mock_client,
    ):
        """Test sse transport with stateless_http enabled."""
        # Setup mocks
        mock_client_instance = MagicMock()
        mock_client_instance.authenticate.return_value = True
        mock_client.return_value = mock_client_instance

        mock_server_instance = MagicMock()
        mock_app = MagicMock()
        mock_server_instance.sse_app.return_value = mock_app
        mock_fastmcp.return_value = mock_server_instance

        # Create server with stateless_http enabled
        server = FalconMCPServer(stateless_http=True)

        # Verify FastMCP was initialized with stateless_http=True
        call_kwargs = mock_fastmcp.call_args[1]
        self.assertTrue(call_kwargs["stateless_http"])

        # Test sse transport
        server.run("sse")

        # Verify sse_app was called (without stateless_http param)
        mock_server_instance.sse_app.assert_called_once()

    @patch("falcon_mcp.server.FalconClient")
    @patch("falcon_mcp.server.FastMCP")
    @patch("falcon_mcp.server.uvicorn")
    def test_sse_transport_with_stateless_http_disabled(
        self,
        mock_uvicorn,
        mock_fastmcp,
        mock_client,
    ):
        """Test sse transport with stateless_http disabled (default)."""
        # Setup mocks
        mock_client_instance = MagicMock()
        mock_client_instance.authenticate.return_value = True
        mock_client.return_value = mock_client_instance

        mock_server_instance = MagicMock()
        mock_app = MagicMock()
        mock_server_instance.sse_app.return_value = mock_app
        mock_fastmcp.return_value = mock_server_instance

        # Create server without stateless_http (defaults to False)
        server = FalconMCPServer()

        # Verify FastMCP was initialized with stateless_http=False
        call_kwargs = mock_fastmcp.call_args[1]
        self.assertFalse(call_kwargs["stateless_http"])

        # Test sse transport
        server.run("sse")

        # Verify sse_app was called (without stateless_http param)
        mock_server_instance.sse_app.assert_called_once()

    @patch("falcon_mcp.server.FalconClient")
    @patch("falcon_mcp.server.FastMCP")
    @patch("falcon_mcp.server.uvicorn")
    @patch("falcon_mcp.server.strip_trailing_slash_middleware", side_effect=lambda app: app)
    @patch("falcon_mcp.server.normalize_content_type_middleware", side_effect=lambda app: app)
    def test_streamable_http_default_parameters(
        self,
        _mock_ct_mw,
        _mock_slash_mw,
        mock_uvicorn,
        mock_fastmcp,
        mock_client,
    ):
        """Test streamable-http transport with default parameters."""
        # Setup mocks
        mock_client_instance = MagicMock()
        mock_client_instance.authenticate.return_value = True
        mock_client.return_value = mock_client_instance

        mock_server_instance = MagicMock()
        mock_app = MagicMock()
        mock_server_instance.streamable_http_app.return_value = mock_app
        mock_fastmcp.return_value = mock_server_instance

        # Create server
        server = FalconMCPServer(debug=False)

        # Test streamable-http transport with defaults
        server.run("streamable-http")

        # Verify uvicorn was called with default parameters
        mock_uvicorn.run.assert_called_once_with(
            mock_app,
            host="127.0.0.1",
            port=8000,
            log_level="info",
        )

    @patch("falcon_mcp.server.FalconClient")
    @patch("falcon_mcp.server.FastMCP")
    def test_non_streamable_http_transport_unchanged(
        self,
        mock_fastmcp,
        mock_client,
    ):
        """Test that non-streamable-http transports use the original method."""
        # Setup mocks
        mock_client_instance = MagicMock()
        mock_client_instance.authenticate.return_value = True
        mock_client.return_value = mock_client_instance

        mock_server_instance = MagicMock()
        mock_fastmcp.return_value = mock_server_instance

        # Create server
        server = FalconMCPServer()

        # Test stdio transport (should use original method)
        server.run("stdio")

        # Verify the original run method was called
        mock_server_instance.run.assert_called_once_with("stdio")

        # Verify streamable_http_app was NOT called
        mock_server_instance.streamable_http_app.assert_not_called()

    @patch("falcon_mcp.server.FalconClient")
    @patch("falcon_mcp.server.FastMCP")
    @patch("falcon_mcp.server.uvicorn")
    @patch("falcon_mcp.server.strip_trailing_slash_middleware", side_effect=lambda app: app)
    @patch("falcon_mcp.server.normalize_content_type_middleware", side_effect=lambda app: app)
    def test_streamable_http_custom_parameters(
        self,
        _mock_ct_mw,
        _mock_slash_mw,
        mock_uvicorn,
        mock_fastmcp,
        mock_client,
    ):
        """Test streamable-http transport with custom parameters."""
        # Setup mocks
        mock_client_instance = MagicMock()
        mock_client_instance.authenticate.return_value = True
        mock_client.return_value = mock_client_instance

        mock_server_instance = MagicMock()
        mock_app = MagicMock()
        mock_server_instance.streamable_http_app.return_value = mock_app
        mock_fastmcp.return_value = mock_server_instance

        # Create server with custom host/port
        server = FalconMCPServer(debug=True, host="192.168.1.100", port=9000)

        # Test streamable-http transport with custom parameters
        server.run("streamable-http")

        # Verify uvicorn was called with custom parameters
        mock_uvicorn.run.assert_called_once_with(
            mock_app,
            host="192.168.1.100",
            port=9000,
            log_level="debug",
        )

    @patch("falcon_mcp.server.FalconClient")
    @patch("falcon_mcp.server.FastMCP")
    @patch("falcon_mcp.server.uvicorn")
    @patch("falcon_mcp.server.strip_trailing_slash_middleware", side_effect=lambda app: app)
    @patch("falcon_mcp.server.normalize_content_type_middleware", side_effect=lambda app: app)
    def test_streamable_http_logging_levels(
        self,
        _mock_ct_mw,
        _mock_slash_mw,
        mock_uvicorn,
        mock_fastmcp,
        mock_client,
    ):
        """Test streamable-http transport logging level configuration."""
        # Setup mocks
        mock_client_instance = MagicMock()
        mock_client_instance.authenticate.return_value = True
        mock_client.return_value = mock_client_instance

        mock_server_instance = MagicMock()
        mock_app = MagicMock()
        mock_server_instance.streamable_http_app.return_value = mock_app
        mock_fastmcp.return_value = mock_server_instance

        # Test with debug=True
        server_debug = FalconMCPServer(debug=True)
        server_debug.run("streamable-http")

        # Verify debug log level
        mock_uvicorn.run.assert_called_with(
            mock_app,
            host="127.0.0.1",
            port=8000,
            log_level="debug",
        )

        # Reset mock
        mock_uvicorn.reset_mock()

        # Test with debug=False
        server_info = FalconMCPServer(debug=False)
        server_info.run("streamable-http")

        # Verify info log level
        mock_uvicorn.run.assert_called_with(
            mock_app,
            host="127.0.0.1",
            port=8000,
            log_level="info",
        )

    @patch("falcon_mcp.server.FalconClient")
    @patch("falcon_mcp.server.FastMCP")
    @patch("falcon_mcp.server.uvicorn")
    def test_empty_api_key_refuses_to_start(
        self,
        mock_uvicorn,
        mock_fastmcp,
        mock_client,
    ):
        """An API key that is set but empty must not start an open server."""
        mock_client_instance = MagicMock()
        mock_client_instance.authenticate.return_value = True
        mock_client.return_value = mock_client_instance
        mock_fastmcp.return_value = MagicMock()

        for empty in ("", "   "):
            for transport in ("streamable-http", "sse"):
                server = FalconMCPServer(api_key=empty)
                with self.assertRaises(ValueError):
                    server.run(transport)

        mock_uvicorn.run.assert_not_called()

    @patch("falcon_mcp.server.FalconClient")
    @patch("falcon_mcp.server.FastMCP")
    @patch("falcon_mcp.server.uvicorn")
    def test_unset_api_key_still_starts(
        self,
        mock_uvicorn,
        mock_fastmcp,
        mock_client,
    ):
        """No API key at all keeps the existing behaviour."""
        mock_client_instance = MagicMock()
        mock_client_instance.authenticate.return_value = True
        mock_client.return_value = mock_client_instance
        mock_fastmcp.return_value = MagicMock()

        FalconMCPServer(api_key=None).run("streamable-http")

        mock_uvicorn.run.assert_called_once()


if __name__ == "__main__":
    unittest.main()
