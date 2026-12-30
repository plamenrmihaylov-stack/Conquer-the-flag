#!/usr/bin/env bash
# Select the embedded Codex TUI explicitly for GCP sign-in.
set -eu
exec codex --no-daemon "$@"
