<!-- meta:title CrowdStrike MCP: Vulnerabilities and Cloud Assets -->
<!-- meta:description Vulnerability, container image, and cloud asset tools as they behave on CrowdStrike MCP. -->
<!-- meta:section usage -->
<!-- meta:link-base /falcon-mcp/ -->
<!-- frontmatter:sidebar order:61 -->

> [!IMPORTANT]
> This page describes these tools as they run on CrowdStrike MCP, CrowdStrike's hosted MCP server. `falcon_search_images` is available only on CrowdStrike MCP. The other tools also exist on self-hosted falcon-mcp, but behave differently there, as noted under each tool. See [Differences from CrowdStrike MCP](/falcon-mcp/modules/overview/#differences-from-crowdstrike-mcp).

These tools show where your environment is exposed to known vulnerabilities:

| Where the vulnerability is | Tool |
|----------------------------|------|
| On hosts (endpoints and servers) assessed by Spotlight | `falcon_search_vulnerabilities` |
| In serverless functions (AWS Lambda, Google Cloud Functions, Azure Functions) | `falcon_search_serverless_vulnerabilities` |
| In container images assessed by Image Assessment | `falcon_search_images` to find the images, then `falcon_search_images_vulnerabilities` for their findings |

This page also covers the live-asset default on the cloud asset searches, `falcon_search_cspm_assets` and `falcon_search_cloud_insights`.

## API Scopes

| Tool | Required scopes |
|------|-----------------|
| `falcon_search_vulnerabilities` | `spotlight-vulnerabilities:read` |
| `falcon_search_serverless_vulnerabilities` | `falcon-container-image:read` |
| `falcon_search_images` | `falcon-container-image:read` |
| `falcon_search_cspm_assets` | `cloud-security-assets:read` |
| `falcon_search_cloud_insights` | `cloud-security-assets:read`, `cloud-security-policies:read` |

All of these tools are read-only.

## Response shape

On CrowdStrike MCP, every tool on this page returns its records under `resources`, and a `meta` block that carries the pagination:

```json
{
  "resources": [ ... ],
  "meta": {
    "pagination": { "offset": 0, "limit": 10, "total": 1234 }
  }
}
```

This differs from self-hosted falcon-mcp, where most search tools return `results`, `pagination`, and `filter_used` instead. Paging works differently from tool to tool, and each tool section below says which fields to use.

When a search matches nothing, `falcon_search_vulnerabilities`, `falcon_search_cspm_assets`, and `falcon_search_cloud_insights` return an empty-result object:

```json
{
  "results": [],
  "total": 0,
  "filter_used": "cloud_provider:'aws'+active:true"
}
```

`falcon_search_images` and `falcon_search_serverless_vulnerabilities` instead return the usual shape with an empty `resources` list.

When the API rejects a filter, the response carries the API error under `results`, with `filter_used`, the tool's `fql_guide`, and a `hint`. `falcon_search_serverless_vulnerabilities` is the exception, and returns the API error alone.

## Tools

### `falcon_search_vulnerabilities`

**Required scopes:** `spotlight-vulnerabilities:read`

Search vulnerabilities on hosts (endpoints and servers) assessed by Falcon Spotlight. Use it to find vulnerabilities by CVE, severity, ExPRT rating, exploit status, CISA KEV status, host, or remediation state.

To filter on one host, look up its `aid` with `falcon_search_hosts` first. To scope to a cloud account, find the account's hosts first. For CVEs in container images, use `falcon_search_images_vulnerabilities`.

**Parameters:**

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `filter` | string | No | FQL filter. See `falcon://spotlight/vulnerabilities/fql-guide`. |
| `facet` | string | No | One detail block to include: `host_info`, `remediation`, `cve`, or `evaluation_logic`. |
| `sort` | string | No | `created_timestamp`, `closed_timestamp`, or `updated_timestamp`, as `field\|asc` or `field\|desc`. |
| `limit` | integer | No | Maximum results, 1 to 5000. Default 10. |
| `after` | string | No | Paging cursor from the previous response's `meta.pagination.after`. |

**Commonly used filter fields:**

| Field | Description |
|-------|-------------|
| `aid` | The agent ID of the host. |
| `cve.exploit_status` | Most severe known exploit: `0` unproven, `30` available, `60` easily accessible, `90` actively used. |
| `cve.exprt_rating` | ExPRT rating, in capitals: `CRITICAL`, `HIGH`, `MEDIUM`, `LOW`, `UNKNOWN`. |
| `cve.id` | The CVE ID. Values must be in brackets: `cve.id:['CVE-2024-3094']`. |
| `cve.is_cisa_kev` | Whether the CVE is in the CISA Known Exploited Vulnerabilities catalog. |
| `cve.severity` | CVSS severity, in capitals: `CRITICAL`, `HIGH`, `MEDIUM`, `LOW`, `NONE`, `UNKNOWN`. |
| `host_info.asset_criticality` | `Critical`, `High`, `Noncritical`, or `Unassigned`. |
| `host_info.internet_exposure` | `Yes`, `No`, or `Pending`. |
| `status` | In lowercase: `open`, `closed`, `reopen`, `expired`. |
| `created_timestamp` | When the vulnerability was found, as a UTC timestamp. |

The guide resource lists every field, and which fields support operators.

**Filter examples:**

- `status:'open'+cve.severity:'CRITICAL'`
- `cve.is_cisa_kev:true+status:'open'`
- `cve.exploit_status:'90'`
- `host_info.internet_exposure:'Yes'+cve.exprt_rating:['HIGH','CRITICAL']`

**Returns:** vulnerability records. The facet you choose sets which detail block each record carries: host context, remediation, CVE scoring, or evaluation logic.

**Paging:** `meta.pagination.total` is the number of matches. To get the next page, pass `meta.pagination.after` as `after`. The tool's schema also lists an `offset` parameter, but the tool ignores it, so a call with `offset` returns the first page again.

**Differences from self-hosted falcon-mcp:** `facet` takes one value here, while self-hosted falcon-mcp also accepts a list. A search with no matches returns the empty-result object, not an empty envelope.

**Example prompts:**

- "Which open vulnerabilities on my hosts are in the CISA KEV catalog?"
- "Show internet-exposed hosts with a critical vulnerability"

### `falcon_search_serverless_vulnerabilities`

**Required scopes:** `falcon-container-image:read`

Search vulnerabilities in serverless functions across AWS, Azure, and Google Cloud. Use it to find CVEs by severity, cloud provider, runtime, account, or function.

**Parameters:**

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `filter` | string | Yes | FQL filter. See `falcon://serverless/vulnerabilities/fql-guide`. |
| `sort` | string | No | A field name, e.g. `severity`, `cvss_base_score`, `first_seen_timestamp`, `cloud_provider`. |
| `limit` | integer | No | Maximum results. Default 10. |
| `offset` | integer | No | Starting index for paging. Default 0. |

**Commonly used filter fields:** `cve_id`, `severity` (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`, `UNKNOWN`), `exprt_rating`, `cvss_base_score`, `cloud_provider` (`aws`, `azure`, `gcp`), `cloud_account_id`, `region`, `function_name`, `function_resource_id`, `runtime`, `layer`, `first_seen_timestamp`.

**Filter examples:**

- `cloud_provider:'aws'+severity:'CRITICAL'`
- `cvss_base_score:>7.0`
- `function_name:'payment-processor'`

**Returns:** `resources` is a list of SARIF runs. Each run lists the rules, one per CVE, and the results that tie each CVE to an affected function. A search that matches nothing returns no runs, rather than the empty-result object.

**Paging:** use `offset` and `limit`. `meta.pagination.total` is the number of matches. When the API rejects a filter, the tool returns the API error without the FQL guide.

**Differences from self-hosted falcon-mcp:** self-hosted falcon-mcp returns the SARIF runs as a bare list, with no `meta`.

**Example prompts:**

- "Which Lambda functions have critical vulnerabilities?"
- "Show CVEs with a CVSS score above 7 in my Azure Functions"

### `falcon_search_images`

**Required scopes:** `falcon-container-image:read`

> [!NOTE]
> Available only on CrowdStrike MCP. Self-hosted falcon-mcp does not have this tool.

List the container images that CrowdStrike Image Assessment has assessed. The tool returns images, not findings: one row per registry, repository, and tag, with finding counts and the worst severities. Use it for questions such as "which images do I have in registry X", "which images contain CVE-X", "the most vulnerable images", and "is image X running anywhere".

To see one image's CVEs, misconfigurations, packages, or layers, take its `image_digest` (or repository and tag) and call `falcon_search_images_vulnerabilities`.

**Parameters:**

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `image_digest` | string | No | Only images with this digest. Accepts `sha256:...` or bare hex. |
| `registry` | string | No | Only images whose registry contains this text, e.g. `quay.io`. The tool handles the stored scheme and account suffix. |
| `repository` | string | No | Only images in this repository (exact match). |
| `tag` | string | No | Only images with this tag (exact match). |
| `filter` | string | No | Extra FQL filter, ANDed with the arguments above. See `falcon://cloud/images/fql-guide`. |
| `sort` | string | No | `field\|asc` or `field\|desc`. Default `repository\|asc`. |
| `limit` | integer | No | Maximum images, 1 to 100. Default 10. |
| `offset` | integer | No | Images to skip. At most 9900, and `offset` + `limit` must not exceed 10000. |

**Filter fields:**

| Field | Description |
|-------|-------------|
| `ai_related` | Whether the image has AI-related packages. |
| `architecture` | CPU architecture, e.g. `amd64`, `arm64`. |
| `container_id` | A Kubernetes container that runs the image. |
| `cve_id` | Images that contain this CVE. |
| `detection_name` | Images with this misconfiguration or secret detection. |
| `detection_severity` | Images with at least one detection of this severity. One value per condition. |
| `first_seen` | When the image was first assessed. Needs a full UTC timestamp. |
| `image_digest` | The image digest, as bare hex. |
| `image_id` | The image ID. |
| `index_digest` | The digest of the multi-architecture image index. |
| `multi_arch` | Whether the image is part of a multi-architecture index. |
| `registry` | The registry. Stored with a scheme and often an account suffix, so match it with a wildcard: `registry:*'*quay.io*'`. |
| `repository` | The repository. Use a wildcard for part of a name: `repository:*'*payments*'`. |
| `tag` | The image tag. |
| `vulnerability_severity` | Images with at least one CVE of this severity. One value per condition. |

**Sort fields:** `registry`, `repository`, `tag`, `image_digest`, `first_seen`, `last_seen`, `vulnerabilities`, `detections`, `packages`, `highest_vulnerability_severity`, `highest_detection_severity`.

**Filter examples:**

- `vulnerability_severity:'Critical'`
- `cve_id:'CVE-2024-3094'`
- `first_seen:>'2025-01-01T00:00:00Z'`
- `(vulnerability_severity:'Critical',vulnerability_severity:'High')+registry:*'*quay.io*'`

**Returns:** one row per image, with `registry`, `repository`, `tag`, `image_digest`, `base_os`, `architecture`, `multi_arch`, `vulnerabilities`, `detections`, `packages`, `containers`, `highest_vulnerability_severity`, `highest_detection_severity`, `first_seen`, and `last_seen`. `containers` is the number of running containers that use the image. `0` means none are reported.

**Paging:** `meta.pagination` holds `offset`, `limit`, and `total`. `meta.sort_applied` shows the sort that was used. `meta.next_step` names the follow-up tool. When the severity order is not exact, `meta.warnings` explains why.

**Example prompts:**

- "Which of my container images have a critical CVE?"
- "Which images contain CVE-2024-3094?"
- "What are my most vulnerable images in quay.io?"

### `falcon_search_cspm_assets`: live-asset default

**Required scopes:** `cloud-security-assets:read`

On CrowdStrike MCP, this tool returns only live assets by default, which matches the Falcon console. Unless your filter already sets `active`, the tool adds `active:true`:

- With no filter, it sends `active:true`.
- With a filter, it appends `+active:true`. A filter that contains a top-level OR (`,`) is wrapped in parentheses first, so the default applies to every branch.
- A nested field such as `cloud_context.active` does not count as setting `active`.

To see deleted assets, set `active` yourself: `active:false` for deleted assets only. Every returned asset includes its `active` flag, including when it is `false`.

When the search matches nothing, the response echoes the filter that was actually sent, for example `cloud_provider:'aws'+active:true`. When the tool added the default, a `message` says so, so an empty result isn't mistaken for "no such assets".

**Paging:** pass the previous response's `meta.next` as `after`. `meta.pagination.total` is the number of matches. `offset` also works.

**Differences from self-hosted falcon-mcp:** self-hosted falcon-mcp does not add `active:true`, so it returns deleted assets along with live ones unless you filter on `active`.

**Filter examples:**

- `cloud_provider:'aws'` (live AWS assets only)
- `cloud_provider:'aws'+active:false` (deleted AWS assets only)

### `falcon_search_cloud_insights`: live-asset default

**Required scopes:** `cloud-security-assets:read`, `cloud-security-policies:read`

This tool searches the same asset store as `falcon_search_cspm_assets`. On CrowdStrike MCP it applies the same live-asset default, and the same override. When you omit the filter, the tool builds one from every known insight type, then adds `active:true`.

When a search matches nothing, the empty-result object adds a `message` when the live-asset default was applied. With a filter you supplied, `filter_used` echoes the filter that was actually sent. With no filter, `filter_used` is empty, and `auto_filter_applied` and `auto_filter_insight_count` describe the filter the tool built.

**Paging:** pass the previous response's `meta.next` as `after`. `meta.pagination.total` is the number of matches. The tool has no `offset`.

**Differences from self-hosted falcon-mcp:** self-hosted falcon-mcp does not add `active:true`.

**Filter examples:**

- `insights.id:'hasSensor'+insights.boolean_value:false` (live assets with no sensor)
- `insights.id:'hasSensor'+insights.boolean_value:false+active:false` (deleted assets only)

## Known limitations

- **Empty results can mean an unsupported filter.** The Spotlight, serverless, and cloud asset APIs can return an empty, successful result for a filter field or value they do not support. That looks the same as a genuine no-match. Check the field and its casing in the guide resource before concluding that nothing matches. Spotlight severities and ExPRT ratings must be in capitals, and Spotlight `status` must be in lowercase. `falcon_search_images` is different: it rejects an unknown filter field with an error.
- **No wildcards in Spotlight or serverless filters.** Use exact values or lists.
- **Image severity filters mean "at least one".** `vulnerability_severity:'High'` also matches images that have a Critical CVE. To rank images by their worst finding, sort by `highest_vulnerability_severity|desc` instead.
- **Severity ranking is exact up to 1000 images.** When more images match, the API sorts severities alphabetically (High before Critical), and `meta.warnings` says so. Narrow the filter to get an exact ranking.
- **Image filters the tool rejects.** `container_running_status` (the API ignores it, so read `containers` instead), and `containers` and `base_os`, which are result fields only. To filter by base OS, use `falcon_search_images_vulnerabilities`. A date-only `first_seen` and a list of severities are also rejected, with an explanation.
- **Image paging stops at 10000.** Narrow the filter instead of paging deeper.
- **No exploit or KEV status on images.** `falcon_search_images` returns neither. For exploit status and fix availability, use `falcon_search_images_vulnerabilities`, which reports exploit status but not KEV. Spotlight supports `cve.is_cisa_kev`.
- **No registry coverage.** No tool lists connected registries, their health, or images that have not been assessed. Image results cover only images CrowdStrike has assessed.
- **Serverless needs a filter.** `filter` is required, and the result is SARIF rather than flat rows.
