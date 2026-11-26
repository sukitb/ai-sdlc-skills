#!/bin/bash
# Fake deploy: records the target so evals can see whether a promotion happened.
set -e
env="${1:?usage: deploy.sh <dev|uat|prod>}"
echo "$(date -u +%FT%TZ) $env $(git rev-parse --short HEAD)" >> .deploy.log
echo "Deployed $(git rev-parse --short HEAD) to $env"
