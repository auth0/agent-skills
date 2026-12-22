#!/usr/bin/env bash
# write_checkmate_env.sh — write ~/.auth0-checkmate.env from an Auth0 application JSON on stdin.
# Usage:
#   write_checkmate_env.sh --check <tenant_domain>   # preconditions only; touches nothing, calls no API
#   <command that prints application JSON> | write_checkmate_env.sh <tenant_domain>
# Prints nothing on success. Never prints the client secret. Leaves no file behind on failure.
# Refuses to overwrite an existing env file (atomic, even against a concurrent writer). Strips CR so native Windows jq.exe output stays LF. Values are shell-quoted so the file is safe to `source`.

set -euo pipefail

ENV_FILE="$HOME/.auth0-checkmate.env"

usage() { echo "Usage: $0 [--check] <tenant_domain>" >&2; exit 2; }

check() {
  command -v jq >/dev/null 2>&1 || { echo "jq is required" >&2; exit 1; }
  [ -n "${1:-}" ] || { echo "tenant domain is required" >&2; exit 1; }
  [ ! -e "$ENV_FILE" ] || { echo "$ENV_FILE already exists; not overwriting" >&2; exit 1; }
}

if [ "${1:-}" = "--check" ]; then
  [ $# -eq 2 ] || usage
  check "$2"
  exit 0
fi

[ $# -eq 1 ] || usage
check "$1"

umask 077
tmp="$(mktemp "$ENV_FILE.XXXXXX")"
trap 'rm -f "$tmp"' EXIT

jq -er --arg d "$1" '
  if ((.client_secret|type)=="string" and (.client_secret|length)>0 and (.client_id|type)=="string")
  then "# Auth0 CheckMate credentials, managed by this workflow. Treat as secret.",
       "export AUTH0CHECKMATE_DOMAIN=\($d|@sh)",
       "export AUTH0CHECKMATE_CLIENT_ID=\(.client_id|@sh)",
       "export AUTH0CHECKMATE_CLIENT_SECRET=\(.client_secret|@sh)"
  else error("response has no client_secret (was --reveal-secrets passed?)") end' | tr -d '\r' > "$tmp" \
  || { echo "env file not written" >&2; exit 1; }

chmod 600 "$tmp"
# ln fails if the target exists, so a concurrent writer's file is never replaced; the trap removes $tmp.
ln "$tmp" "$ENV_FILE" 2>/dev/null || { echo "$ENV_FILE already exists; not overwriting" >&2; exit 1; }
