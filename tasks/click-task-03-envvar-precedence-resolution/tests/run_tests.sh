#!/usr/bin/env bash
set -euo pipefail

cd /workspace
git apply /tests/test.patch
pytest -q
