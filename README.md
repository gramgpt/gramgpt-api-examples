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
| [`python/modules.py`](python/modules.py) | every module below from one CLI, dry run by default |
| [`python/task_control.py`](python/task_control.py) | list, pause, resume, add targets, change config, cancel; your AI prompts |
| [`python/shop.py`](python/shop.py) | read-only: accounts on sale per country, proxy catalog and price |
| [`python/webhook_receiver.py`](python/webhook_receiver.py) | `task.completed` / `dm.received` / `keyword.matched` with signature check and dedupe |
| [`mcp/`](mcp) | configs for Claude Code, Claude Desktop, Codex, Cursor |
| [`server.json`](server.json) | the entry in the [MCP Registry](https://registry.modelcontextprotocol.io) |
| [`check_endpoints.py`](check_endpoints.py) | fails if an example drifts from the live spec: paths, tools, fields, enums |

```bash
export GRAMGPT_API_KEY=ggk_live_...
python3 python/quickstart.py                          # dry run, starts nothing
python3 python/modules.py                             # list module examples
python3 python/modules.py neuro_commenting 101 102    # dry run on accounts 101, 102
python3 python/modules.py neuro_commenting 101 102 --launch
```

## Modules

| Example | Tool | What it does |
|---|---|---|
| `warming` | `launch_warming` | warm-up: reading, light actions; reactions and joins off |
| `check_spamblock` | `launch_account_op` | asks @SpamBot whether each account is limited |
| `bulk_join` | `launch_bulk_join` | joins a list of channels and chats |
| `neuro_commenting` | `launch_neuro_commenting` | AI comments under new posts of channels |
| `neuro_chatting` | `launch_neuro_chatting` | AI messages in group chats |
| `keyword_watch` | `launch_neuro_chatting` | watches chats for keywords, posts nothing; matches come as `keyword.matched` |
| `neuro_dialogs` | `launch_neuro_dialogs` | AI answers incoming DMs |
| `neuro_shilling_preflight` | `launch_neuro_shilling_preflight` | which chats fit NeuroShilling, no joins |
| `mass_react` | `launch_mass_react` | reactions to messages in groups and to comments in channels' discussion groups — never to channel posts |
| `mass_looking` | `launch_mass_looking` | views (and sometimes likes) stories of chat members |
| `dm_broadcast` | `launch_spam_pm` | message chain to a list of users, spintax |
| `group_broadcast` | `launch_group_spammer` | message chain into chats |
| `inviter_preflight` → `inviter` | `launch_inviter_preflight`, `launch_inviter` | checks rights and targets, then invites into your channel or group |
| `parse_channels` / `parse_members` / `parse_commenters` | `launch_parsing` | channels by keywords; chat members; people commenting under posts |
| `check_links` / `check_channels` / `check_numbers` | `launch_check_*` | live links; channel size and activity; numbers with Telegram |

Left out on purpose — they spend money or can't be undone, so read the docs first:
buying accounts and proxies, the paid channel-database search, `delete_accounts`,
and `launch_account_op` ops other than `check_spamblock` (`reset_sessions` can kill
fresh tdata accounts). NeuroShilling itself needs a scenario set up in the panel.

Every `launch_*` tool takes `dry_run`, `skip_unavailable`, `queue_if_busy`, `tags` and
`external_id`. Send an `Idempotency-Key` on POSTs so a retry never runs a tool twice.
Limit: 100 requests/minute per key, `429` comes with `Retry-After`.

## Guides per module (RU)

Setup logic plus a script with ready configs:
[neurocommenting](https://github.com/gramgpt/telegram-neurocommenting) ·
[neurochatting](https://github.com/gramgpt/telegram-neurochatting) ·
[mass reactions & masslooking](https://github.com/gramgpt/telegram-mass-reactions) ·
[parsers](https://github.com/gramgpt/telegram-parser) ·
[account warm-up](https://github.com/gramgpt/telegram-account-warmup)

## Claude Code plugin

The MCP server plus a skill with the full tool map:
[gramgpt/gramgpt-claude-plugin](https://github.com/gramgpt/gramgpt-claude-plugin).

## По-русски

Примеры для API и MCP GramGPT: нейрокомментинг, нейрочаттинг, масс-реакции, рассылки
в ЛС и по группам, инвайтинг, парсинг, прогрев аккаунтов, покупка аккаунтов и прокси —
из скриптов, n8n или Claude. Ключ — в панели, «Настройки → API-ключи». Документация
на русском: https://gramgpt.io/api/v1/docs/?lang=ru
