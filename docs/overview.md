<!-- meta:title Falcon MCP -->
<!-- meta:description Connect AI assistants to the CrowdStrike Falcon platform via the Model Context Protocol. -->
<!-- frontmatter:index sidebar hidden:true -->
<!-- frontmatter:overview sidebar label:"Overview" -->
<!-- meta:link-base /falcon-mcp/ -->

> [!IMPORTANT]
> **falcon-mcp is now in maintenance mode.** Development continues in [CrowdStrike MCP](https://docs.crowdstrike.com/r/en-US/pclqa2q2/tefc5682)<!-- link:external -->, CrowdStrike's hosted MCP server, and we recommend moving to it. falcon-mcp stays supported and will keep getting security fixes, but new features will only ship in CrowdStrike MCP. See [Moving to CrowdStrike MCP](https://github.com/CrowdStrike/falcon-mcp#moving-to-crowdstrike-mcp)<!-- link:external --> for details.

The Falcon MCP connects AI assistants to the CrowdStrike Falcon platform through the [Model Context Protocol](https://modelcontextprotocol.io)<!-- link:external -->.

This gives tools like Claude Desktop, VS Code, Gemini CLI, and custom agents direct access to your Falcon environment — enabling AI-powered threat investigation, detection triage, and security operations.

## What can your AI do with Falcon?

<!-- component:card-grid -->
| Title | Description |
|-------|-------------|
| [Investigate Threats](/falcon-mcp/modules/detections/) | Search detections by severity, time range, hostname, or MITRE ATT&CK technique. |
| [Query Your Fleet](/falcon-mcp/modules/hosts/) | Find hosts by platform, sensor version, network segment, or containment status. |
| [Hunt Vulnerabilities](/falcon-mcp/modules/spotlight/) | Pull Spotlight CVE data with ExPRT ratings and remediation priorities. |
| [Research Adversaries](/falcon-mcp/modules/intel/) | Look up threat actors, indicators, and intelligence reports. |
| [Monitor Cloud Posture](/falcon-mcp/modules/cloud/) | Search CSPM assets, container images, and Kubernetes workloads. |
| [Assess Identity Risk](/falcon-mcp/modules/idp/) | Investigate entities, analyze timelines, and map relationships. |
| [Execute CQL Queries](/falcon-mcp/modules/ngsiem/) | Run searches against CrowdStrike Next-Gen SIEM. |
| [Manage IOCs](/falcon-mcp/modules/ioc/) | Search, create, and remove custom indicators of compromise. |
| [Audit Firewall Rules](/falcon-mcp/modules/firewall/) | Search and manage Falcon firewall rule groups. |
<!-- /component:card-grid -->

Plus Real Time Response, Scheduled Reports, Shield, and more — [see all modules](/falcon-mcp/modules/overview/).

The cloud compliance tools and `falcon_search_images` are available only on CrowdStrike MCP, and some vulnerability and cloud asset tools behave differently there. See the pages for [cloud compliance](/falcon-mcp/usage/crowdstrike-mcp-compliance/) and for [vulnerabilities and cloud assets](/falcon-mcp/usage/crowdstrike-mcp-vulnerabilities/).

Ready to get started? Follow the [quickstart guide](/falcon-mcp/getting-started/quickstart/) to connect your first AI assistant in under 5 minutes.
