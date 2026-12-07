---
name: mcp-server-development
description: Build, extend, test, or security-review Model Context Protocol (MCP) servers and clients - tools, resources, prompts, input schemas, stdio and streamable HTTP transports, OAuth for remote servers, error handling, pagination, and MCP Inspector testing. Use when exposing an API, database, or internal system to AI assistants through MCP, writing tool definitions an agent will call, or auditing an MCP server for tool poisoning or token passthrough. Not for general LLM app features (use `llm-application-engineering`) or plain REST design (use `api-design`).
---

# MCP Server Development

Deliver an MCP server (or client integration) that a model can use correctly on the first try, that fails with actionable messages, and that cannot be turned against its users or the systems behind it. The output is working server code, tests, and a short record of the protocol version, SDK version, and security decisions.

## Working method

1. Check the current MCP specification revision at the official site (modelcontextprotocol.io) and the official SDK for the target language. Record the protocol revision and the SDK version you install or find in the lockfile. Use only APIs documented for that SDK version - do not invent method names, decorators, or configuration keys; open the SDK docs or source to confirm.
2. Inspect the project: existing MCP code, language and framework, how the underlying API authenticates, deployment target (local process vs hosted service), and which MCP clients must be supported.
3. Define the use cases from the model's point of view: what will a user ask, and what minimal set of operations answers it? Design capabilities around those tasks, not as a one-to-one mirror of every backend endpoint.
4. Choose primitives, transport, and auth (sections below).
5. Implement with validation, bounded outputs, and structured errors; keep handlers thin over a tested service layer.
6. Test with unit tests, the MCP Inspector, and at least one real client conversation.
7. Review security before exposing the server beyond a developer machine.

## Guardrails

- **MUST** verify every SDK API, schema field, and transport option against the docs for the installed version; MCP and its SDKs change between revisions.
- **MUST** validate all tool and resource inputs server-side; the model's arguments are untrusted.
- **MUST** enforce the end user's authorization in the server for every operation; never rely on the tool description or the model to restrict access.
- **MUST NOT** forward a client's access token to downstream APIs (token passthrough); the server obtains its own credentials for upstream calls.
- **MUST NOT** log or return secrets, tokens, or full credentials in tool results, errors, or resources.
- **MUST** gate destructive or irreversible tools behind explicit confirmation or a dry-run/preview step, and mark them as such in metadata where the spec supports it.
- **MUST NOT** run the server against production systems or real user data during development, deploy it as a hosted service, or publish it to a package registry unless explicitly authorized for that target.
- **SHOULD** keep stdio servers free of stray stdout output; logs go to stderr or the protocol's logging mechanism, or the client will fail to parse messages.

## Tools, resources, and prompts

| Primitive | Controlled by | Use for |
| --- | --- | --- |
| Tools | The model decides to call | Actions and dynamic queries with arguments: search, create, update, compute |
| Resources | The application or user selects | Readable context identified by URI: files, records, schemas, documents |
| Prompts | The user invokes | Reusable templated workflows or slash-command style entry points |

Default to tools for anything the model must discover and invoke on its own, because client support for resources and prompts varies. Expose resources when the client can attach them as context and the data is addressable. Check which primitives and features your target clients actually support before relying on them.

## Designing tools for model use

The tool list is a prompt. The model chooses tools from names, descriptions, and schemas alone.

- **Names:** verb plus object, consistent across the server (`search_issues`, `get_issue`, `create_issue_comment`). Follow any naming constraints in the current spec; avoid collisions with common tools from other servers by using a clear service prefix if needed.
- **Descriptions:** what it does, when to use it, when not to (point to the right sibling tool), what it returns, and important limits. Keep them factual - descriptions are also an attack surface.
- **Fewer, task-shaped tools:** prefer `find_customer_by_email` over exposing a generic query endpoint; consolidate chains the model would always call together. Dozens of overlapping tools degrade selection.
- **Input schemas:** JSON Schema with types, required fields, enums, formats, min/max, and a description per property. Use human-meaningful identifiers (names, emails, slugs) when the model would otherwise need an extra lookup for an opaque ID.
- **Outputs:** return what the model needs to reason and act next, concisely. Include stable IDs for follow-up calls. Use structured output schemas if the spec revision and clients support them, alongside readable text.
- **Annotations/hints:** where supported, declare read-only, destructive, idempotent, and open-world behavior accurately. Clients may use them for confirmation UX; they are hints, not enforcement.

## Errors as useful tool results

Distinguish protocol errors (malformed request, unknown tool) from tool execution failures. Report execution failures as a tool result flagged as an error, per the spec, with a message the model can act on:

- what went wrong in plain terms ("No issue with key ABC-999");
- how to recover ("use `search_issues` to find the key");
- which argument was invalid and the allowed values.

Never return raw stack traces, SQL, or upstream response bodies that may contain secrets. Map upstream rate limits and timeouts to clear retryable messages.

## Output size and pagination

- Cap every tool result; large outputs crowd out the conversation and may be truncated by clients. Decide a byte or token budget per tool.
- Paginate list operations with a cursor and a bounded page size; return the cursor and a hint that more results exist. Use the spec's pagination mechanism for list endpoints it covers.
- Offer filters and a `fields` or verbosity option instead of returning entire records.
- Truncate long text fields with an explicit marker and a way to fetch the rest.

## Destructive operations and idempotency

- Separate read tools from write tools so clients and users can grant them separately.
- Accept an idempotency key (or make operations naturally idempotent) so retries do not duplicate side effects.
- For deletes, payments, mass updates, and permission changes, provide a preview or dry-run, require an explicit confirmation argument, and keep scope narrow (one record, not "all matching").
- Prefer reversible actions (archive over delete) when the backend allows.

## Transports

- **stdio:** the client launches the server as a local subprocess. Best for local tools, developer workflows, and access to local files. Credentials come from the user's environment; no network listener.
- **Streamable HTTP:** for remote, multi-user, or hosted servers. Requires authentication, TLS, origin validation, session handling as defined in the spec, and protection against DNS rebinding when bound locally (bind to localhost, validate `Origin`).

Older transports may be deprecated; check the current spec and only add backward-compatibility when a required client needs it.

## Authentication and authorization

- Local stdio servers typically read credentials from environment variables or the OS keychain set up by the user. Document required variables; never hardcode them.
- Remote HTTP servers should implement the authorization flow the current spec defines (OAuth-based). Validate tokens properly: issuer, audience bound to this server, expiry, and scopes. Reject tokens not issued for this server.
- Map the authenticated identity to backend permissions and enforce them per call. Request minimal scopes upstream.
- Use `authentication` and `authorization` for general identity design and `api-security` for HTTP-layer controls.

## Security review

Review these MCP-specific threats in addition to normal API security:

- **Tool poisoning:** malicious or compromised tool descriptions or results that instruct the model to exfiltrate data or call other tools. Keep descriptions static and reviewed; treat upstream content returned in results as data and consider delimiting or sanitizing it. When consuming third-party servers as a client, review their tool definitions and watch for definitions that change after approval.
- **Prompt injection via data:** issues, emails, web pages, and documents returned by tools can carry instructions. Do not combine untrusted-content reading and data-sending tools without user confirmation.
- **Confused deputy:** a server acting with broad service credentials on behalf of many users can be tricked into acting for the wrong user. Bind every action to the authenticated user's permissions; for proxy servers using static client IDs with third-party authorization servers, obtain user consent per client as the spec's security guidance describes.
- **Token passthrough:** accepting a token and forwarding it upstream breaks audience validation, auditing, and rate limiting. Prohibited.
- **SSRF:** tools that fetch URLs must enforce scheme/host allowlists, block private, link-local, and cloud metadata addresses (re-check after redirects and DNS resolution), and limit response size and time.
- **Command and path injection:** never build shell commands from arguments; resolve file paths against an allowed root and reject traversal.
- **Session hijacking:** session IDs are not authentication; use secure random IDs and bind them to the authenticated user.
- **Secrets:** load from environment or a secret manager; scrub from logs, errors, and results.

Use `threat-modeling` for a full model of a high-risk server.

## Testing

- Unit-test the service layer and each handler's validation and error mapping without the transport.
- Run the server under the MCP Inspector: list tools/resources/prompts, check schemas render, call each tool with valid, invalid, and boundary inputs, and confirm error results and pagination behave as designed. Check the Inspector's current docs for how to launch it.
- Add protocol-level integration tests using the SDK's client or in-memory transport if it provides one.
- Try real tasks in at least one target client and watch tool selection: wrong-tool or repeated calls usually mean descriptions or schemas need work.
- Test auth failures: missing, expired, wrong-audience, and insufficient-scope tokens.
- Include injection cases: tool inputs and upstream data containing instructions.

## Verification

- Protocol revision and SDK version recorded; APIs used confirmed in that version's docs.
- Every tool has a description, complete input schema, bounded output, and tested error path.
- Destructive tools require confirmation and are idempotent or keyed.
- No secrets in code, logs, or results; no token passthrough; SSRF and path controls tested where applicable.
- Inspector session and test results recorded, or explicitly marked not run.

## Report

Hand back: protocol revision and SDK version; the tool, resource, and prompt inventory with read/write classification; transport and auth design; files changed; tests and Inspector checks run (with results), listed separately from checks not run or only recommended - never claim a client or Inspector check passed unless it was performed; security findings and residual risks; and client configuration instructions without real credentials.
