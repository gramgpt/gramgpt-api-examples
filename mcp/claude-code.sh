# Claude Code — every project (-s user). Use this OR the plugin, not both.
claude mcp add -s user --transport http gramgpt https://gramgpt.io/mcp/ \
  --header "Authorization: Bearer ggk_live_..."

# Plugin: the same server + a skill with the full tool map; the key is asked once.
#   /plugin marketplace add gramgpt/gramgpt-claude-plugin
#   /plugin install gramgpt@gramgpt
