"""Launch any GramGPT module from the command line — dry run by default.

    export GRAMGPT_API_KEY=ggk_live_...
    python modules.py                                # list the examples
    python modules.py neuro_commenting 101 102       # dry run on accounts 101, 102
    python modules.py neuro_commenting 101 102 --launch

Replace the @your_… placeholders with your own targets first. Every payload is
the body of POST /api/v1/tools/<tool>/ — full field list in the docs:
https://gramgpt.io/api/v1/docs/
"""

import json
import os
import sys
import urllib.error
import urllib.request
import uuid

# name: (tool, payload without account_ids, what it does)
EXAMPLES = {
    # ── Accounts ─────────────────────────────────────────────────────────────
    "warming": ("launch_warming", {
        "duration_minutes": 60,
        "config": {"warming_intensity": "careful", "enable_reactions": False, "enable_groups": False,
                   "enable_contact_sync": False, "enable_use_saved_messages": False},
    }, "warm-up: reading channels and light actions, no reactions or joins"),
    "check_spamblock": ("launch_account_op", {
        "op": "check_spamblock",
    }, "ask @SpamBot whether each account is limited (no dry run here: runs only with --launch)"),
    "bulk_join": ("launch_bulk_join", {
        "channels": ["@your_channel", "https://t.me/your_group"],
    }, "join a list of channels and chats"),

    # ── AI modules ───────────────────────────────────────────────────────────
    "neuro_commenting": ("launch_neuro_commenting", {
        "channels": ["@your_target_channel"],
        "config": {"comment_mode": "all", "max_comments_per_account": 5},
        # "config": {..., "ai_prompt_id": <id from GET /api/v1/prompts/>},
    }, "AI comments under new posts of the channels"),
    "neuro_chatting": ("launch_neuro_chatting", {
        "chats": ["@your_target_chat"],
        "config": {"reaction_mode": "interval", "max_messages": 10},
    }, "AI messages in group chats"),
    "keyword_watch": ("launch_neuro_chatting", {
        "chats": ["@your_target_chat"],
        "config": {"reaction_mode": "keywords", "keywords": ["buy", "price"], "keyword_alert_only": True},
    }, "watch chats for keywords, post nothing — matches arrive as keyword.matched webhooks"),
    "neuro_dialogs": ("launch_neuro_dialogs", {
        "config": {"ai_enabled": True, "work_mode": "time", "duration_minutes": 120},
    }, "AI answers incoming DMs (ai_enabled false = only collect them as dm.received)"),
    "neuro_shilling_preflight": ("launch_neuro_shilling_preflight", {
        "targets": ["@your_target_chat"],
    }, "which chats are alive and fit NeuroShilling — no joins; the scenario itself is set up in the panel"),

    # ── Reactions and stories ────────────────────────────────────────────────
    # MassReact reacts to messages in groups and to comments in channels'
    # discussion groups — never to the channel posts themselves.
    "mass_react": ("launch_mass_react", {
        "channels": ["@your_target_group"],
        "reactions": ["👍", "🔥", "❤"],
        "config": {"max_reactions_per_account": 20},
    }, "reactions to messages in groups and to comments in discussion groups"),
    "mass_looking": ("launch_mass_looking", {
        "peers": ["@your_target_chat"],
        "config": {"like_enabled": True, "like_probability": 0.3, "max_total_views": 500},
    }, "view (and sometimes like) stories of chat members"),

    # ── Broadcasts ───────────────────────────────────────────────────────────
    "dm_broadcast": ("launch_spam_pm", {
        "targets": ["@your_target_user"],
        "send_mode": "direct",
        "chain": [
            {"type": "text", "text": "{Hi|Hello}! Saw you in the chat about …"},
            {"type": "text", "text": "Here is the link: https://example.com", "pause_min": 20, "pause_max": 60},
        ],
    }, "DM a message chain to a list — spintax {a|b} allowed"),
    "group_broadcast": ("launch_group_spammer", {
        "targets": ["@your_target_chat"],
        "chain": [{"type": "text", "text": "{Hi|Hello} everyone! …"}],
    }, "post a message chain into chats"),

    # ── Inviting ─────────────────────────────────────────────────────────────
    "inviter_preflight": ("launch_inviter_preflight", {
        "destination": "@your_channel",
        "targets": ["@your_target_user"],
        "invite_mode": "admin",
    }, "check the destination, admin rights and targets before inviting"),
    "inviter": ("launch_inviter", {
        "destination": "@your_channel",
        "targets": ["@your_target_user"],
        "invite_mode": "admin",
        "config": {"max_invites_per_account": 15},
    }, "invite users; admin mode: the FIRST account must be an admin of the destination"),

    # ── Parsers ──────────────────────────────────────────────────────────────
    "parse_channels": ("launch_parsing", {
        "kind": "channels",
        "search_keywords": ["crypto", "trading"],
        "config": {"results_limit": 200},
    }, "find channels by keywords"),
    "parse_members": ("launch_parsing", {
        "kind": "users",
        "targets": ["@your_target_chat"],
        "config": {"members_limit": 1000, "skip_bots": True},
    }, "collect members of chats"),
    "parse_commenters": ("launch_parsing", {
        "kind": "comments",
        "targets": ["@your_target_channel"],
        "config": {"posts_limit": 20, "comments_per_post": 100},
    }, "collect people who comment under a channel's posts"),

    # ── Checkers ─────────────────────────────────────────────────────────────
    "check_links": ("launch_check_links", {
        "targets": ["@your_channel", "https://t.me/your_group"],
    }, "which links and usernames are alive — resolve only, no joins"),
    "check_channels": ("launch_check_channels", {
        "targets": ["@your_target_channel"],
    }, "filter channels by size, comments and activity — no joins"),
    "check_numbers": ("launch_check_numbers", {
        "targets": ["+15550000000"],
    }, "which phone numbers have Telegram"),
}


def call(tool, payload, key):
    req = urllib.request.Request(
        f"https://gramgpt.io/api/v1/tools/{tool}/",
        data=json.dumps(payload).encode(),
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "Idempotency-Key": str(uuid.uuid4()),
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        return json.load(e)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) < 2 or args[0] not in EXAMPLES:
        for name, (tool, _, what) in EXAMPLES.items():
            print(f"{name:26} {tool:34} {what}")
        sys.exit(0 if not args else 1)
    key = os.environ.get("GRAMGPT_API_KEY") or sys.exit("set GRAMGPT_API_KEY=ggk_live_...")
    tool, payload, _ = EXAMPLES[args[0]]
    body = {**payload, "account_ids": [int(a) for a in args[1:]],
            "dry_run": "--launch" not in sys.argv, "skip_unavailable": True}
    print(json.dumps(call(tool, body, key), ensure_ascii=False, indent=2))
