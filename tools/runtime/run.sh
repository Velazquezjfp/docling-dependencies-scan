#!/usr/bin/env bash
# Runs the scanner and runtime tests in the throwaway container and leaves the raw
# output in evidence/runtime/. Usage: run.sh <test document.pdf>
set -uo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../.." && pwd)"
out="$root/evidence/runtime"
pdf="$(realpath "${1:?usage: run.sh <test document.pdf>}")"
image=hf-review-runtime
mkdir -p "$out"
docker build -q -t "$image" "$here" >/dev/null

user=(--user "$(id -u):$(id -g)" -e HOME=/tmp)
files=(-v "$root/artifacts:/artifacts:ro" -v "$here:/tools:ro" -v "$out:/out")
offline=(-e HF_HUB_OFFLINE=1 -e TRANSFORMERS_OFFLINE=1 -e HF_HUB_DISABLE_TELEMETRY=1
         -e DO_NOT_TRACK=1 -e LITELLM_LOCAL_MODEL_COST_MAP=True)
trace=(strace -f -qq -e trace=connect,execve,openat)

echo "1/5 isolated: no network interface, offline switches set"
docker run --rm --network none "${user[@]}" "${offline[@]}" "${files[@]}" -v "$pdf:/in/doc.pdf:ro" "$image" \
  "${trace[@]}" -o /out/isolated.strace python /tools/probe.py local /artifacts /in/doc.pdf /out/isolated.json \
  >"$out/isolated.log" 2>&1

echo "2/5 defaults: no network interface, library defaults"
docker run --rm --network none "${user[@]}" "${files[@]}" -v "$pdf:/in/doc.pdf:ro" "$image" \
  "${trace[@]}" -o /out/defaults.strace python /tools/probe.py local /artifacts /in/doc.pdf /out/defaults.json \
  >"$out/defaults.log" 2>&1

echo "3/5 hub: network on, tokenizers requested by repository name"
docker run --rm "${user[@]}" -e HF_HOME=/tmp/hf -v "$here:/tools:ro" -v "$out:/out" "$image" \
  python /tools/probe.py hub /tmp/hf /out/hub.json >"$out/hub.log" 2>&1

echo "4/5 ModelAudit scan of all downloaded files (no network)"
docker run --rm --network none -e PROMPTFOO_DISABLE_TELEMETRY=1 "${user[@]}" "${files[@]}" "$image" \
  modelaudit scan /artifacts --no-triage --format json --output /out/modelaudit.json >"$out/modelaudit.log" 2>&1

echo "5/5 pip-audit: known vulnerabilities in the installed Python packages"
docker run --rm "${user[@]}" -v "$out:/out" "$image" \
  sh -c 'cp /opt/venv/freeze.txt /out/freeze.txt; pip-audit --format json --output /out/pip-audit.json' \
  >"$out/pip-audit.log" 2>&1
echo "done: $out"
