#!/usr/bin/env bash
echo '### DockerLint Verification' >> "$GITHUB_STEP_SUMMARY"
pytest -q >> "$GITHUB_STEP_SUMMARY"
