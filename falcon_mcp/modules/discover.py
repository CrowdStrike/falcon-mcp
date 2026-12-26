"""
Discover module for Falcon MCP Server

This module provides tools for accessing and managing CrowdStrike Falcon Discover applications, managed assets, and unmanaged assets.
"""

from textwrap import dedent
from typing import Any

from mcp.server import FastMCP
from mcp.server.fastmcp.resources import TextResource
from pydantic import AnyUrl, Field

from falcon_mcp.common.errors import _format_error_response
from falcon_mcp.modules.base import BaseModule
from falcon_mcp.resources.discover import (
    SEARCH_APPLICATIONS_FQL_DOCUMENTATION,
    SEARCH_MANAGED_ASSETS_FQL_DOCUMENTATION,
    SEARCH_UNMANAGED_ASSETS_FQL_DOCUMENTATION,
)


def _is_self_contained_fql(filter: str) -> bool:
    """Return True if every parenthesis outside a quoted value is matched in order.

    A filter such as ``a),b+(c`` has as many ``(`` as ``)`` but closes a group it
    did not open, so wrapping it in parentheses would not keep it contained.
    """
    depth = 0
    in_quote = False
    escaped = False
    for char in filter:
        if in_quote:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == "'":
                in_quote = False
            continue
        if char == "'":
            in_quote = True
        elif char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if depth < 0:
                return False
    return depth == 0 and not in_quote


def _scope_filter(base_filter: str, filter: str | None) -> str | None:
    """Combine a fixed base filter with a caller's FQL, keeping the caller's part grouped.

    In FQL ``+`` binds tighter than ``,``, so ``base+a,b`` means ``(base AND a) OR b``.
    Parenthesizing the caller's filter keeps an OR inside it from widening the
    result beyond the base filter. Returns None if the filter cannot be grouped.
    """
    if not filter:
        return base_filter
    if not _is_self_contained_fql(filter):
        return None
    return f"{base_filter}+({filter})"


class DiscoverModule(BaseModule):
    """Module for accessing and managing CrowdStrike Falcon Discover applications, managed assets, and unmanaged assets."""

    def register_tools(self, server: FastMCP) -> None:
        """Register tools with the MCP server.

        Args:
            server: MCP server instance
        """
        # Register tools
        self._add_tool(
            server=server,
            method=self.search_applications,
            name="search_applications",
        )

        self._add_tool(
            server=server,
            method=self.search_unmanaged_assets,
            name="search_unmanaged_assets",
        )

        self._add_tool(
            server=server,
            method=self.search_managed_assets,
            name="search_managed_assets",
        )

    def register_resources(self, server: FastMCP) -> None:
        """Register resources with the MCP server.

        Args:
            server: MCP server instance
        """
        search_applications_fql_resource = TextResource(
            uri=AnyUrl("falcon://discover/applications/fql-guide"),
            name="falcon_search_applications_fql_guide",
            description="Contains the guide for the `filter` param of the `falcon_search_applications` tool.",
            text=SEARCH_APPLICATIONS_FQL_DOCUMENTATION,
        )

        search_unmanaged_assets_fql_resource = TextResource(
            uri=AnyUrl("falcon://discover/hosts/fql-guide"),
            name="falcon_search_unmanaged_assets_fql_guide",
            description="Contains the guide for the `filter` param of the `falcon_search_unmanaged_assets` tool.",
            text=SEARCH_UNMANAGED_ASSETS_FQL_DOCUMENTATION,
        )

        search_managed_assets_fql_resource = TextResource(
            uri=AnyUrl("falcon://discover/managed-assets/fql-guide"),
            name="falcon_search_managed_assets_fql_guide",
            description="Contains the guide for the `filter` param of the `falcon_search_managed_assets` tool.",
            text=SEARCH_MANAGED_ASSETS_FQL_DOCUMENTATION,
        )

        self._add_resource(
            server,
            search_applications_fql_resource,
        )

        self._add_resource(
            server,
            search_unmanaged_assets_fql_resource,
        )

        self._add_resource(
            server,
            search_managed_assets_fql_resource,
        )

    def search_applications(
        self,
        filter: str = Field(
            description="FQL filter expression (required). See `falcon://discover/applications/fql-guide` for syntax.",
            examples={"name:'Chrome'", "vendor:'Microsoft Corporation'"},
        ),
        facet: str | None = Field(
            default=None,
            description=dedent("""
                Type of data to be returned for each application entity. The facet filter allows you to limit the response to just the information you want.

                Possible values:
                • browser_extension
                • host_info
                • install_usage

                Note: Requests that do not include the host_info or browser_extension facets still return host.ID, browser_extension.ID, and browser_extension.enabled in the response.
            """).strip(),
            examples={"browser_extension", "host_info", "install_usage"},
        ),
        limit: int = Field(
            default=100,
            ge=1,
            le=1000,
            description="Maximum number of items to return: 1-1000. Default is 100.",
        ),
        sort: str | None = Field(
            default=None,
            description="Property used to sort the results. All properties can be used to sort unless otherwise noted in their property descriptions.",
            examples={"name.asc", "vendor.desc", "last_updated_timestamp.desc"},
        ),
    ) -> list[dict[str, Any]] | dict[str, Any]:
        """Search for applications discovered in your CrowdStrike environment.

        Use this to find applications by name, vendor, or installation details. Consult
        falcon://discover/applications/fql-guide before constructing filter expressions.
        Returns application entities with optional host info and usage data (based on facet).
        Responses include `pagination.total` (the total number of records matching the filter, or null when the API does not report a count) — use it to answer "how many" questions.
        """
        applications, pagination = self._base_search_with_meta(
            operation="combined_applications",
            search_params={
                "filter": filter,
                "facet": facet,
                "limit": limit,
                "sort": sort,
            },
            error_message="Failed to search applications",
        )

        if self._is_error(applications):
            return [applications]

        return self._build_pagination_envelope(applications, pagination, filter)

    def search_unmanaged_assets(
        self,
        filter: str | None = Field(
            default=None,
            description="FQL filter expression. See `falcon://discover/hosts/fql-guide` for syntax. Note: entity_type:'unmanaged' is automatically applied.",
            examples={"platform_name:'Windows'", "criticality:'Critical'"},
        ),
        limit: int = Field(
            default=100,
            ge=1,
            le=5000,
            description="Maximum number of items to return: 1-5000. Default is 100.",
        ),
        offset: int | None = Field(
            default=None,
            description="Starting index of overall result set from which to return results.",
        ),
        sort: str | None = Field(
            default=None,
            description=dedent("""
                Sort unmanaged assets using these options:

                hostname: Host name/computer name
                last_seen_timestamp: Timestamp when the asset was last seen
                first_seen_timestamp: Timestamp when the asset was first seen
                platform_name: Operating system platform
                os_version: Operating system version
                external_ip: External IP address
                country: Country location
                criticality: Criticality level

                Sort either asc (ascending) or desc (descending). Use the dot
                separator ('hostname.desc'), which is supported on every Falcon
                sort endpoint. The pipe form ('hostname|desc') is accepted here
                but rejected by some endpoints, so prefer the dot form.

                Examples: 'hostname.asc', 'last_seen_timestamp.desc', 'criticality.desc'
            """).strip(),
            examples={"hostname.asc", "last_seen_timestamp.desc", "criticality.desc"},
        ),
    ) -> list[dict[str, Any]] | dict[str, Any]:
        """Search for unmanaged assets (hosts without Falcon sensor) in your environment.

        Finds systems discovered by Falcon-managed hosts that lack a sensor themselves.
        Consult falcon://discover/hosts/fql-guide before constructing filter expressions.
        The tool automatically adds entity_type:'unmanaged' to all queries. Returns full
        asset details including platform, network, and criticality information.
        Responses include `pagination.total` (the total number of records matching the filter, or null when the API does not report a count) — use it to answer "how many" questions.
        """
        # Always enforce entity_type:'unmanaged' filter; the caller's filter is
        # parenthesized so an OR inside it cannot widen the result.
        combined_filter = _scope_filter("entity_type:'unmanaged'", filter)
        if combined_filter is None:
            return [
                _format_error_response(
                    "Invalid FQL filter: unbalanced parentheses",
                    details={"filter": filter},
                    operation="combined_hosts",
                )
            ]

        assets, pagination = self._base_search_with_meta(
            operation="combined_hosts",
            search_params={
                "filter": combined_filter,
                "limit": limit,
                "offset": offset,
                "sort": sort,
            },
            error_message="Failed to search unmanaged assets",
        )

        if self._is_error(assets):
            return [assets]

        return self._build_pagination_envelope(assets, pagination, filter)

    def search_managed_assets(
        self,
        filter: str | None = Field(
            default=None,
            description="FQL filter expression. See `falcon://discover/managed-assets/fql-guide` for syntax. Note: entity_type:'managed' is automatically applied.",
            examples={"encryption_status:'Unencrypted'", "os_security.credential_guard_status:false"},
        ),
        limit: int = Field(
            default=100,
            ge=1,
            le=5000,
            description="Maximum number of items to return: 1-5000. Default is 100.",
        ),
        offset: int | None = Field(
            default=None,
            description="Starting index of overall result set from which to return results.",
        ),
        sort: str | None = Field(
            default=None,
            description=dedent("""
                Sort managed assets using these options:

                hostname: Host name/computer name
                last_seen_timestamp: Timestamp when the asset was last seen
                first_seen_timestamp: Timestamp when the asset was first seen
                platform_name: Operating system platform
                os_version: Operating system version
                external_ip: External IP address
                country: Country location
                criticality: Criticality level

                Sort either asc (ascending) or desc (descending). Use the dot
                separator ('hostname.desc'), which is supported on every Falcon
                sort endpoint. The pipe form ('hostname|desc') is accepted here
                but rejected by some endpoints, so prefer the dot form.

                Examples: 'hostname.asc', 'last_seen_timestamp.desc', 'criticality.desc'
            """).strip(),
            examples={"hostname.asc", "last_seen_timestamp.desc", "criticality.desc"},
        ),
    ) -> list[dict[str, Any]] | dict[str, Any]:
        """Search hosts by asset and configuration posture: drive encryption status, encrypted/unencrypted drives, OS security settings (Secure Boot, Credential Guard, IOMMU), disk/memory/CPU usage, asset criticality, and internet exposure.

        Use this when the question is about a device's storage, hardware, or security
        configuration rather than its sensor state. For containment status, sensor version,
        or policy assignment, use `falcon_search_hosts`. See
        `falcon://discover/managed-assets/fql-guide` for filters; returns full asset details.
        Responses include `pagination.total` (the total number of records matching the filter, or null when the API does not report a count) — use it to answer "how many" questions.
        """
        # Always enforce entity_type:'managed' filter; the caller's filter is
        # parenthesized so an OR inside it cannot widen the result.
        combined_filter = _scope_filter("entity_type:'managed'", filter)
        if combined_filter is None:
            return [
                _format_error_response(
                    "Invalid FQL filter: unbalanced parentheses",
                    details={"filter": filter},
                    operation="combined_hosts",
                )
            ]

        assets, pagination = self._base_search_with_meta(
            operation="combined_hosts",
            search_params={
                "filter": combined_filter,
                "limit": limit,
                "offset": offset,
                "sort": sort,
            },
            error_message="Failed to search managed assets",
        )

        if self._is_error(assets):
            # combined_hosts validates filter fields loudly (HTTP 400 on an unknown
            # field or wrong type), so surface the FQL guide to help correct the query
            # rather than returning a bare error.
            return self._format_fql_error_response(
                [assets], filter, SEARCH_MANAGED_ASSETS_FQL_DOCUMENTATION
            )

        return self._build_pagination_envelope(assets, pagination, filter)
