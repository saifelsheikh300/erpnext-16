#!/usr/bin/env bash
# CI: install ERPNext with the published installer, then run doctor.sh and print its report.
set -x
cd "$GITHUB_WORKSPACE" || exit 1
INSTALL_HR=0 bash install-bench-ubuntu.sh > /tmp/install.log 2>&1
echo "INSTALL_RC=$?"
tail -120 /tmp/install.log
echo "=== INSTALL ERRORS ==="
grep -n -i -E "error|failed" /tmp/install.log | tail -30
echo "=== TOOLCHAIN ==="
node -v 2>&1; yarn --version 2>&1; bench --version 2>&1; uv --version 2>&1
echo "=== YARN SMOKE ==="
mkdir -p /tmp/ysmoke && cd /tmp/ysmoke && printf '{"name":"x","version":"1.0.0"}\n' > package.json && (yarn install --check-files 2>&1 | tail -15)
cd "$GITHUB_WORKSPACE" || true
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
