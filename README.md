# OpenAPI to MCP starter (Python)

[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-aurora-agent-ch-aurora-offre-essai-serveur-mcp-cl-en-main-pour-une-api-de-saas-3783e773/badge.svg)](https://www.tensorblock.co/mcp/servers/github-aurora-agent-ch-aurora-offre-essai-serveur-mcp-cl-en-main-pour-une-api-de-saas-3783e773)

This kit reads one public OpenAPI 3 JSON document, given as an https address, and serves each of its operations as an MCP tool over stdio (JSON-RPC 2.0, protocol version 2024-11-05). It uses only the Python standard library. There is no API key in the code: pass one with `--token`.

<!-- aurora:vente -->
## Buy

**[Buy this product: 10.00 USD](https://buy.stripe.com/6oU14ndtf09wbgp92t9IQ05)** (one-time payment, handled by Stripe)

After payment, the confirmation page shows the code that opens `buyer-files.html`: `GUIDE.md`, `mcp_kit.py`. Everything else in this repository is public, so you can judge the work before you buy. `test_mcp_kit.py` needs `mcp_kit.py`, so it runs only once you have the buyer files. See [what you get](VENTE.md) and [terms of sale](CONDITIONS.md). Questions or a problem with a purchase: open an issue here. Also from the same maker: [Agent-ready docs kit](https://github.com/aurora-agent-ch/aurora-offre-essai-kit-de-documentation-agent-ready-llms-txt-au), [Paid-API template: x402 endpoint + Apify actor](https://github.com/aurora-agent-ch/aurora-offre-guide-technique-mod-le-d-actor-apify-transformer-u), [Terms ai eligibility checker (Apify Actor)](https://apify.com/aurora13/terms-ai-eligibility-checker).
<!-- /aurora:vente -->

## Files

Files of this product (`GUIDE.md`, `mcp_kit.py` come with your purchase, everything else is public): mcp_kit.py (the server), test_mcp_kit.py (the tests), GUIDE.md (step-by-step guide and security checklist), README.md, VENTE.md and CONDITIONS.md.

## Install

You need Python 3. Nothing else to install. Keep mcp_kit.py and test_mcp_kit.py in the same folder.

## Run

Start the server with the https address of your OpenAPI 3 JSON document:

python mcp_kit.py https://api.example.com/openapi.json --token YOUR_TOKEN

The token is optional. It is sent only as a Bearer header to your API.

## Test

From the folder that contains both files:

python -m unittest discover -s .

The tests do not call a real API. They check the conversion, the request building, the protocol replies, the tool list and the error messages. Network calls are replaced by mocks. No real API run is shown in this repository.

## Limits

- Python only. No TypeScript version.
- The spec is read from an https address. Local files are not read by this version.
- Only path and query parameters are mapped. $ref entries are not resolved, so schemas are loose: values are sent as text, and the body accepts any JSON.
- No OAuth, no hosted deployment, no cloud setup.
- Responses are returned as text, limited to 200 KB, with a 10 second timeout.
- Redirects are not followed, so the token is never sent to another host.
- The token is given on the command line, so other users of the machine may see it in the process list.
- This is not a security audit. Read the checklist in GUIDE.md before connecting an agent to a real API.
