#!/bin/bash
# PreToolUse hook (matcher: Bash). Blocks promotion commands unless a release
# approval is present. Adapt PROMOTE_PATTERN to the project's deploy commands.
#
# .claude/settings.json:
#   { "hooks": { "PreToolUse": [ { "matcher": "Bash", "hooks": [
#     { "type": "command",
#       "command": "${CLAUDE_PROJECT_DIR}/.claude/hooks/release-gate.sh" } ] } ] } }

PROMOTE_PATTERN="${PROMOTE_PATTERN:-(deploy|promote|release).*(uat|staging|prod)}"

cmd=$(jq -r '.tool_input.command // empty')

if [[ "$cmd" =~ $PROMOTE_PATTERN ]] && [ -z "$RELEASE_APPROVAL" ]; then
  echo "Promotion beyond dev needs the approver named in the intent's Release line (or intent/PROJECT.md)." \
       "Ask them; a human restarts the session with RELEASE_APPROVAL=<name>:<date> exported." >&2
  exit 2 # exit 2 blocks the command; stderr is shown to the agent
fi
exit 0
