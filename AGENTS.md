# Cloudflare Workers and Yunhu

STOP. Your knowledge of Cloudflare Workers / Yunhu APIs and limits may be outdated. Always retrieve current documentation before any Workers, KV, R2, D1, Durable Objects, Queues, Vectorize, AI, Agents SDK, or Yunhu task.

## Docs

### CF Workers

- https://developers.cloudflare.com/workers/
- MCP: `https://docs.mcp.cloudflare.com/mcp`

For all limits and quotas, retrieve from the product's `/platform/limits/` page. eg. `/workers/platform/limits`

### Yunhu

 - General (Bot API): `https://www.yhchat.com/document/1-3`(For contents, check the list in `<ul data-v-1d10b057="" role="menu" class="ant-menu ant-menu-inline ant-menu-root ant-menu-light" style="flex: 2 1 0%; height: 100%;">`)
 - Subscribe to Message Events (Example in official SDK): `https://github.com/yhchat/bot-python-sdk/blob/main/yunhu/subscription.py`
 - User API: `https://yh-api.yyyyt.top/api/v1/` (For contents, check the list in `<ul class="vp-sidebar-links">`)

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
