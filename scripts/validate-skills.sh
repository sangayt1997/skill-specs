#!/usr/bin/env bash
# Backward-compatible entry point. All checks live in validate_skills.py.
set -euo pipefail
repository_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
python3 "$repository_root/scripts/validate_skills.py" "$@"
python3 "$repository_root/scripts/build_marketplace.py" --check
python3 "$repository_root/scripts/build_catalog.py" --check
