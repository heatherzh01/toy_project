#!/usr/bin/env bash
set -euo pipefail

API_URL=${API_URL:-http://localhost:8000}
DATA_DIR=${DATA_DIR:-./data}

mkdir -p "$DATA_DIR"
cat > "$DATA_DIR"/consent.md <<'EOF'
# Consent Basics
Consent is an ongoing, enthusiastic, and informed agreement between participants.
EOF

cat > "$DATA_DIR"/sti_prevention.txt <<'EOF'
Safer sex practices include condoms, dental dams, regular testing, and honest communication.
EOF

curl -s -X POST "$API_URL/ingest" -H 'Content-Type: application/json' \
  -d "{\"paths\":[\"$DATA_DIR/consent.md\",\"$DATA_DIR/sti_prevention.txt\"]}"
echo
