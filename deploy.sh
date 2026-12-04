#!/usr/bin/env bash
# Deploys public/ to https://guzerchuk.site/demo/redgroom/
exec "$(dirname "$0")/../deploy.sh" redgroom "$@"
