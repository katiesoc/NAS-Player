#!/usr/bin/env bash
# One-command wrapper around export.py
#
#   ./export.sh             → clean copy: no songs, no covers, no files.json, empty thumbs/
#   ./export.sh --all       → full backup, songs and files.json included
#   ./export.sh --thumbs    → also include the cover images in thumbs/
#   ./export.sh --no-thumbs → don't even add the empty thumbs/ folder
#   ./export.sh --help      → all options
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
exec python3 "$HERE/export.py" "$@"
