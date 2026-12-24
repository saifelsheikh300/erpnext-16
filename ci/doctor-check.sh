#!/usr/bin/env bash
set -x
cd "$GITHUB_WORKSPACE" || exit 1
INSTALL_HR=0 bash install-bench-ubuntu.sh > /tmp/install.log 2>&1
echo "INSTALL_RC=$?" | tee /tmp/install.rc
tail -60 /tmp/install.log
echo "=== TOOLCHAIN ==="
{ node -v; yarn --version; bench --version; uv --version; } 2>&1
echo "=== YARN SMOKE ==="
mkdir -p /tmp/ysmoke && cd /tmp/ysmoke && printf '{"name":"x","version":"1.0.0"}\n' > package.json
yarn install --check-files > /tmp/yarn.log 2>&1; echo "YARN_RC=$?"; tail -20 /tmp/yarn.log
cd "$GITHUB_WORKSPACE" || true
{
  echo '## install diagnostics'
  echo '```'
  echo "--- toolchain ---"
  node -v 2>&1; yarn --version 2>&1; bench --version 2>&1; uv --version 2>&1
  echo "--- yarn smoke tail ---"
  tail -15 /tmp/yarn.log 2>/dev/null
  echo "--- install log errors ---"
  grep -n -i -E "error|failed" /tmp/install.log | tail -25
  echo "--- install log tail 60 ---"
  tail -60 /tmp/install.log
  echo '```'
} >> "$GITHUB_STEP_SUMMARY"
B="$HOME/frappe/frappe-bench"
echo "=== DOCTOR ==="
DOCTOR_STARTUP_WAIT=10 DOCTOR_POLL=5 bash doctor.sh --site site1.local --bench "$B" --no-repair 2>&1 | tee /tmp/doc.txt
echo "=== DOCTOR_TAIL ==="
tail -30 /tmp/doc.txt
{
  echo '## doctor.sh'
  echo '```'
  cat /tmp/doc.txt
  echo '```'
} >> "$GITHUB_STEP_SUMMARY"
