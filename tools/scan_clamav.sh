#!/usr/bin/env bash
# Scans artifacts/ with ClamAV in a container and writes evidence/clamav.log.
# Run 1 uses default settings and shows the size limit: files above it are reported
# OK without being scanned. Run 3 raises the limit so the model files are scanned.
set -uo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
docker run --rm --entrypoint sh -v "$root/artifacts:/scan:ro" clamav/clamav:stable -c '
  freshclam --quiet
  echo "### VERSION"; clamscan --version
  echo "### LIMIT OPTIONS"; clamscan --help | grep -E "max-(filesize|scansize)"
  echo "### RUN 1: default settings"; clamscan -r /scan
  echo "### RUN 2: default limits, alert when a limit is exceeded"; clamscan -r --alert-exceeds-max=yes /scan
  echo "### RUN 3: limits raised to 2000M"; clamscan -r --max-filesize=2000M --max-scansize=2000M --alert-exceeds-max=yes /scan
' > "$root/evidence/clamav.log" 2>&1
grep -E "^### |Scanned files|Infected files|Data scanned|FOUND|max-" "$root/evidence/clamav.log"
