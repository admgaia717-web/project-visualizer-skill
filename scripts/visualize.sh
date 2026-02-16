#!/usr/bin/env bash
# Project Visualizer CLI wrapper
# Usage: visualize.sh <project-path> [options]
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 "${SCRIPT_DIR}/visualize.py" "$@"
