<!-- meta:title CrowdStrike MCP: Cloud Compliance -->
<!-- meta:description Cloud compliance framework, control, and posture tools available only on CrowdStrike MCP. -->
<!-- meta:section usage -->
<!-- meta:link-base /falcon-mcp/ -->
<!-- frontmatter:sidebar order:60 -->

> [!IMPORTANT]
> These tools are available only on CrowdStrike MCP, CrowdStrike's hosted MCP server. The self-hosted falcon-mcp server does not include them. See [Differences from CrowdStrike MCP](/falcon-mcp/modules/overview/#differences-from-crowdstrike-mcp).

The cloud compliance tools score your cloud estate against compliance frameworks such as PCI DSS, SOC 2, HIPAA, ISO 27001, NIST 800-53, and the CIS benchmarks. A framework is organized as framework, then section, then requirement, then control. An agent can resolve a framework by name, list its controls, and report posture for the whole tenant or for one account, environment, region, or tag.

## How the tools fit together

The tools cannot start from a framework name. Resolve the name first:

1. `falcon_search_compliance_frameworks` turns a name such as "PCI DSS" into its framework UUID.
2. `falcon_get_compliance_posture` scores that UUID, optionally scoped with a filter.
3. `falcon_search_compliance_controls` lists the controls behind a framework or a topic.

## API Scopes

| Tool | Required scopes |
|------|-----------------|
| `falcon_search_compliance_frameworks` | `cloud-security-policies:read` |
| `falcon_search_compliance_controls` | `cloud-security-policies:read` |
| `falcon_get_compliance_posture` | `cloud-security-assets:read` |

All three tools are read-only.

## Response shape

Every tool returns the API's records under `resources`, and the Falcon API's own `meta` block unchanged:

```json
{
  "resources": [ ... ],
  "meta": {
    "pagination": { "offset": 0, "limit": 100, "total": 42 }
  }
}
```

`meta.pagination.total` is the number of records that match the filter. To answer a "how many" question without fetching every record, call the search tool with `limit` set to `1` and read the total.

When `falcon_search_compliance_frameworks` or `falcon_search_compliance_controls` matches nothing, the tool returns an empty-result object instead, which echoes the filter it sent and includes the FQL guide:

```json
{
  "results": [],
  "total": 0,
  "filter_used": "compliance_framework_name:'SOC 2'",
  "fql_guide": "...",
  "hint": "No results matched this filter. Review the FQL guide above ..."
}
```

When the API rejects a filter, the response carries the API error under `results`, along with `filter_used`, `fql_guide`, and a `hint`.

`falcon_get_compliance_posture` does not return the empty-result object. When nothing matches, it returns an empty `resources` list.

## Tools

### `falcon_search_compliance_frameworks`

**Required scopes:** `cloud-security-policies:read`

> [!NOTE]
> Available only on CrowdStrike MCP. The self-hosted falcon-mcp server does not have this tool.

Search compliance frameworks to resolve a framework name to its UUID and catalog details. This is the entry point for every compliance workflow: use it first, then pass the UUID to `falcon_get_compliance_posture`.

**Parameters:**

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `filter` | string | No | FQL filter. See the fields below. |
| `sort` | string | No | `field\|asc` or `field\|desc` on any filter field, e.g. `compliance_framework_name\|asc`. |
| `limit` | integer | No | Maximum frameworks to return, 1 to 500. Default 100. |
| `offset` | integer | No | Starting index for paging. |

**Filter fields:**

| Field | Description |
|-------|-------------|
| `compliance_framework_authority` | The publishing authority's short code, e.g. `PCI`, `SOC2`, `CIS`, `NIST`, `HIPAA`, `ISO 27001`, `NCSC`, `OWASP`, `SCF`, `NYDFS`. |
| `compliance_framework_name` | The full framework name, including its version, e.g. `PCI DSS v4.0`. |
| `compliance_framework_version` | The framework version, e.g. `v4.0`. |

Filter by authority when the user names a well-known standard. "SOC 2", "PCI", and "NIST" are authority values. The name field holds a longer, versioned string: SOC 2's name is `TSC 2017 rev 2020`, so `compliance_framework_name:'SOC 2'` returns nothing. Names are versioned (`PCI DSS v4.0`, `PCI DSS v3.2.1`), so a bare `compliance_framework_name:'PCI DSS'` does not match either. Use the authority, include the version, or use a wildcard: `compliance_framework_name:*'*Cyber Essentials*'`.

**Filter examples:**

- `compliance_framework_authority:'SOC2'`
- `compliance_framework_authority:'PCI'`
- `compliance_framework_name:'PCI DSS v4.0'`
- `compliance_framework_name:*'*Cyber Essentials*'`

**Returns:** one record per framework, with `name`, `version`, `authority`, and `uuid`, plus `description` and `active` when the API sets them. An inactive framework has no `active` key, rather than `active: false`.

**Example prompts:**

- "Which compliance frameworks can I check my cloud against?"
- "Find the PCI DSS v4.0 framework"

### `falcon_search_compliance_controls`

**Required scopes:** `cloud-security-policies:read`

> [!NOTE]
> Available only on CrowdStrike MCP. The self-hosted falcon-mcp server does not have this tool.

Search compliance controls and return their definitions, including the frameworks each control maps to. Use it to list the controls that make up a framework, or to find controls on a topic such as identity or encryption.

**Parameters:**

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `filter` | string | No | FQL filter. See the fields below. |
| `sort` | string | No | `field\|asc` or `field\|desc` on any filter field, e.g. `compliance_control_section\|asc`. |
| `limit` | integer | No | Maximum controls to return, 1 to 500. Default 100. |
| `offset` | integer | No | Starting index for paging. |

**Filter fields:**

| Field | Description |
|-------|-------------|
| `compliance_control_authority` | The publishing authority's short code, e.g. `CIS`, `SCF`, `PCI`, `NIST`. |
| `compliance_control_benchmark_name` | The full benchmark name, including its version, e.g. `CIS 3.0.0 Amazon Web Services Foundations`. |
| `compliance_control_benchmark_version` | The benchmark version, e.g. `v4.0`. |
| `compliance_control_name` | The control name. Free text that varies by authority. |
| `compliance_control_requirement` | The requirement code the control maps to, e.g. `1.1` or `IAM-24`. A code, not free text. |
| `compliance_control_section` | The section the control belongs to. The best field for topic searches. |
| `compliance_control_type` | The control type, e.g. `automated`. |

To scope controls to one framework, get its exact versioned name from `falcon_search_compliance_frameworks` first. An unversioned benchmark name returns nothing. To get every control from one authority without guessing a version, filter on `compliance_control_authority`.

For topic searches, filter on `compliance_control_section`. Requirement is a code, so `compliance_control_requirement` will not match a word like "multi-factor", and control names vary too much between authorities for one keyword to match broadly.

**Filter examples:**

- `compliance_control_authority:'CIS'`
- `compliance_control_benchmark_name:'CIS 3.0.0 Amazon Web Services Foundations'`
- `compliance_control_section:'Identity and Access Management'`
- `compliance_control_requirement:'IAM-24'`

**Returns:** one record per control, with `name`, `code`, `authority`, `control_type`, `section_name`, `requirement`, `uuid`, and `security_framework`, the list of frameworks the control maps to (each with `name`, `version`, `authority`, and `uuid`). The control's free-text description is not returned.

**Example prompts:**

- "List the CIS AWS Foundations controls"
- "Which compliance controls cover identity and access management?"

### `falcon_get_compliance_posture`

**Required scopes:** `cloud-security-assets:read`

> [!NOTE]
> Available only on CrowdStrike MCP. The self-hosted falcon-mcp server does not have this tool.

Get the compliance posture of one or more frameworks: an overall score, plus per-section scores. Use it to answer "what is our posture for framework X in account, environment, or business unit Y".

**Parameters:**

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `ids` | list of strings | Yes | Framework UUIDs, 1 to 20. Get them from `falcon_search_compliance_frameworks`. |
| `filter` | string | No | FQL filter that scopes posture to part of the environment. Omit it for tenant-wide posture. |
| `detail` | boolean | No | Default `false`. Set `true` to add the per-requirement breakdown under each section. |

Pass one UUID per call. The posture API returns 404 for some requests with several UUIDs, so to compare two versions of a framework, such as PCI DSS v4.0 and v3.2.1, call the tool once for each.

**Filter fields:** `account_id`, `account_name`, `business_impact`, `cloud_label`, `cloud_label_id`, `cloud_provider`, `environment`, `groups`, `region`, `resource_gcrn`, `resource_type`, `resource_type_name`, `tag_key`, `tag_value`, `tags_string`. Values are case-sensitive. Combine terms with `+`.

**Filter examples:**

- `account_id:'123456789012'`
- `environment:'production'`
- `business_impact:'high'`
- `account_id:'123456789012'+cloud_provider:'aws'+region:'us-east-1'`

**Returns:** one record per framework, with `name`, `version`, `authority`, `id`, `posture`, and `sections`. Each section has its own `name` and `posture`. With `detail` set to `true`, each section also lists its `requirements`, each with `name`, `version`, `id`, and `posture`. Expect a much larger response.

The `posture` object holds:

| Field | Description |
|-------|-------------|
| `score` | 0 to 100, or null when not scored. Always present at framework, section, and requirement level. |
| `passing` | Optional. Often absent. |
| `failing` | Optional. Often absent. |
| `suppressed` | Optional. Often absent. |

**Example prompts:**

- "What is our PCI DSS v4.0 compliance score?"
- "How do we score against SOC 2 in the production environment?"

## Known limitations

- **Posture counts are often missing.** `passing`, `failing`, and `suppressed` are left out when they are zero or when the tenant does not report them. When only `score` is returned, report the score and say that per-control counts were not reported. Do not try to work out a failing count from other tools, such as the IOM findings search: that data is different and will not match.
- **A null score means not scored.** A framework or section `score` can be null. Null is not 0, and not a failure. Report it as not scored rather than guessing a cause.
- **Empty results can mean a wrong filter.** All filter values are case-sensitive, and framework and benchmark names include their version. `compliance_framework_authority:'soc2'` and an unversioned benchmark name both return zero rows, which looks the same as a genuine no-match. Check the field and its casing before concluding that nothing matches.
- **One UUID per posture call.** Several UUIDs in one call can return 404.
- **No trend history.** The tools return current posture only, not a score over time.
- **No custom benchmarks.** Creating or editing a benchmark is not supported.
