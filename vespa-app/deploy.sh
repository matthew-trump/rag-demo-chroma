#!/usr/bin/env bash
set -euo pipefail

VESPA_CONFIG_ENDPOINT="${VESPA_CONFIG_ENDPOINT:-http://localhost:19071}"
APP_NAME="${VESPA_APPLICATION:-rag-demo}"
ZIP_PATH="$(cd "$(dirname "$0")" && pwd)/package.zip"

if ! command -v zip >/dev/null 2>&1; then
  echo "zip is required to package the application" >&2
  exit 1
fi

rm -f "$ZIP_PATH"
(cd "$(dirname "$0")" && zip -qr package.zip .)

curl -s -X POST \
  -H "Content-Type: application/zip" \
  --data-binary @"$ZIP_PATH" \
  "${VESPA_CONFIG_ENDPOINT%/}/application/v2/tenant/default/prepareandactivate" \
  | sed -e 's/^/deploy: /'

rm -f "$ZIP_PATH"
