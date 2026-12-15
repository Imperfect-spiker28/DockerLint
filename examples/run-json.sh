#!/usr/bin/env bash
set -euo pipefail
echo 'Running DockerLint checks'
pytest -q
