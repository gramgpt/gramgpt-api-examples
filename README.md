# GramGPT API examples

Working examples for the [GramGPT](https://gramgpt.io) REST API and MCP server — run
Telegram accounts from scripts, n8n, Claude, Codex or Cursor: AI comments under posts
(NeuroCommenting), AI chatting and DM dialogs, mass reactions and story views, DM and
group broadcasts, inviting, parsers, account warm-up, buying accounts and proxies.

- **Reference:** https://gramgpt.io/api/v1/docs/ (the only source of truth; this repo is just examples)
- **OpenAPI:** https://gramgpt.io/api/v1/openapi.json
- **REST:** `https://gramgpt.io/api/v1/` · **MCP:** `https://gramgpt.io/mcp/` (Streamable HTTP)

## Key

Panel → **Settings → API keys**. One `ggk_live_…` key works for REST and MCP:

```
Authorization: Bearer ggk_live_...
```

Calling tools needs a subscription or the module you launch; `/me/` and `/accounts/`
work without either.

## What's here

| Path | What it does |
|---|---|
| [`curl/quickstart.sh`](curl/quickstart.sh) | profile, accounts, tool catalog, a dry-run launch |
| [`python/quickstart.py`](python/quickstart.py) | stdlib only: dry-run warm-up on two accounts, `--launch` runs it and waits for the result |
| [`python/webhook_receiver.py`](python/webhook_receiver.py) | `task.completed` / `dm.received` / `keyword.matched` with signature check and dedupe |
| [`mcp/`](mcp) | configs for Claude Code, Claude Desktop, Codex, Cursor |
| [`server.json`](server.json) | the entry in the [MCP Registry](https://registry.modelcontextprotocol.io) |
| [`check_endpoints.py`](check_endpoints.py) | fails if an example calls a path the live spec doesn't have |

```bash
export GRAMGPT_API_KEY=ggk_live_...
python3 python/quickstart.py            # dry run, starts nothing
python3 python/quickstart.py --launch   # real launch
```

Every `launch_*` tool takes `dry_run`, `skip_unavailable`, `queue_if_busy`, `tags` and
`external_id`. Send an `Idempotency-Key` on POSTs so a retry never runs a tool twice.
Limit: 100 requests/minute per key, `429` comes with `Retry-After`.

## Claude Code plugin

The MCP server plus a skill with the full tool map:
[gramgpt/gramgpt-claude-plugin](https://github.com/gramgpt/gramgpt-claude-plugin).

## По-русски

Примеры для API и MCP GramGPT: нейрокомментинг, нейрочаттинг, масс-реакции, рассылки
в ЛС и по группам, инвайтинг, парсинг, прогрев аккаунтов, покупка аккаунтов и прокси —
из скриптов, n8n или Claude. Ключ — в панели, «Настройки → API-ключи». Документация
на русском: https://gramgpt.io/api/v1/docs/?lang=ru
