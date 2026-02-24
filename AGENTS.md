# Cloudflare Workers and Yunhu

STOP. Your knowledge of Cloudflare Workers / Yunhu APIs and limits may be outdated. Always retrieve current documentation before any Workers, KV, R2, D1, Durable Objects, Queues, Vectorize, AI, Agents SDK, or Yunhu task.

## Docs

You MUST use Playwright MCP Server to view the all docs. Please follow the steps one by one, as you ONLY have one browser.

### CF Workers

- https://developers.cloudflare.com/workers/
- MCP: `https://docs.mcp.cloudflare.com/mcp`

For all limits and quotas, retrieve from the product's `/platform/limits/` page. eg. `/workers/platform/limits`

### Yunhu

The Bot API and User API for Yunhu are entirely different. Please read carefully.

 - Bot API Introduction: `https://www.yhchat.com/document/1-3` (For all APIs, check the sidebar)
 - Subscribe to Message Events (Example in official SDK): `https://github.com/yhchat/bot-python-sdk/raw/refs/heads/main/yunhu/subscription.py`
 - User API: Check the SIDEBAR of `https://yh-api.yyyyt.top/api/v1/` for all APIs.

For limits, see `https://www.yhchat.com/document/1-4`.

## Commands

| Command | Purpose |
|---------|---------|
| `npx wrangler dev` | Local development |
| `npx wrangler deploy` | Deploy to Cloudflare |
| `npx wrangler types` | Generate TypeScript types |

Run `wrangler types` after changing bindings in wrangler.jsonc.

## Node.js Compatibility

https://developers.cloudflare.com/workers/runtime-apis/nodejs/

## Errors

- **Error 1102** (CPU/Memory exceeded): Retrieve limits from `/workers/platform/limits/`
- **All errors**: https://developers.cloudflare.com/workers/observability/errors/

## Product Docs

Retrieve API references and limits from:
`/kv/` · `/r2/` · `/d1/` · `/durable-objects/` · `/queues/` · `/vectorize/` · `/workers-ai/` · `/agents/`
