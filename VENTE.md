# OpenAPI to MCP starter: turn your API into MCP tools

No sale is open. No price is announced and no payment link exists. The files of this repository are public and free to read.

## The promise

A small Python server that takes one public OpenAPI 3 JSON document and exposes each operation as an MCP tool over stdio. It is a starting point you can adapt, instead of building the MCP layer from scratch.

## For whom

Developers and SaaS or API publishers who want AI agents to use their API and need a simple, safe starting point.

## What is included

- mcp_kit.py: the server (one file, Python standard library only).
- test_mcp_kit.py: the tests, which need mcp_kit.py in the same folder.
- GUIDE.md: step-by-step setup, how to connect an MCP client, and a security checklist.
- README.md, VENTE.md, CONDITIONS.md, PUBLIER.md and RESERVE.txt.

## Frequently asked questions

Do I need an API key? No. The code has none. You pass a token with --token if your API needs one.

Do I need a licence? No licence is required.

Which languages? Python only.

Can it read a local spec file? Not in this version. The spec is read from an https address.

Does it run as a hosted service? No. It runs as a local process. Hosting is up to you.

## Limits

- $ref entries are not resolved, so schemas are loose.
- Only path and query parameters are mapped.
- No OAuth.
- Redirects are not followed.
- The token appears on the command line.
- The tests do not call a real API, and no real API run is shown.
- This is not a security audit. Read the checklist in GUIDE.md.
