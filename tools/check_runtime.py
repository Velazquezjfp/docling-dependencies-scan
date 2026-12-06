"""Summarise the container runs in evidence/runtime/ (see tools/runtime/run.sh):
what each run connected to, which programs it started, which downloaded files it
opened, what the Hub was asked for, and what the scanners reported.
"""
import ipaddress
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common

RUNTIME = common.EVIDENCE / "runtime"
STACK = ("docling", "docling-core", "docling-ibm-models", "docling-graph", "transformers",
         "tokenizers", "safetensors", "torch", "huggingface_hub", "litellm", "tiktoken", "modelaudit")
RUNS = {
    "isolated": "No network interface; offline switches set",
    "defaults": "No network interface; library defaults, no switches",
}
INET = re.compile(r'sin6?_port=htons\((\d+)\).*?(?:inet_addr\("|inet_pton\(AF_INET6, ")([^"]+)"')


def connections(lines):
    """Split connect() calls into network attempts and local (same-machine) sockets."""
    network, local = Counter(), Counter()
    for line in lines:
        match = re.search(r"connect\(\d+, \{sa_family=(\w+)", line)
        if not match:
            continue
        address = INET.search(line)
        if match.group(1) == "AF_UNIX":
            local[re.search(r'sun_path=@?"([^"]*)"', line).group(1)] += 1
        elif address and ipaddress.ip_address(address.group(2)).is_loopback:
            local[f"{address.group(2)}:{address.group(1)}"] += 1
        else:
            network[f"{address.group(2)}:{address.group(1)}" if address else match.group(1)] += 1
    return dict(network), dict(local)


def trace_summary(name):
    lines = (RUNTIME / f"{name}.strace").read_text(errors="replace").splitlines()
    network, local = connections(lines)
    programs = Counter(re.search(r'execve\("([^"]+)"', line).group(1)
                       for line in lines if "execve(" in line and line.rstrip().endswith("= 0"))
    opened = {m.group(1) for line in lines for m in [re.search(r'openat\(AT_FDCWD, "/artifacts/([^"]+)"', line)] if m}
    wanted = [f"{common.folder(repo)}/{path}" for repo, _commit, path, _local in common.entries()]
    return {
        "network_connection_attempts": network,
        "local_socket_attempts": local,
        "programs_started": dict(programs),
        "files_opened": [f for f in wanted if f in opened],
        "files_never_opened": [f for f in wanted if f not in opened],
        "system_calls_traced": len(lines),
    }


def main():
    freeze = dict(line.split("==", 1) for line in (RUNTIME / "freeze.txt").read_text().splitlines() if "==" in line)
    versions = {k.lower().replace("_", "-"): v for k, v in freeze.items()}
    result = {"stack": {name: versions.get(name.replace("_", "-"), "?").split("+")[0] for name in STACK},
              "packages_installed": len(freeze), "runs": [], "hub": []}
    for name, description in RUNS.items():
        steps = json.loads((RUNTIME / f"{name}.json").read_text())
        result["runs"].append({"name": name, "description": description, "steps": steps, **trace_summary(name)})
    for step in json.loads((RUNTIME / "hub.json").read_text()):
        result["hub"].append({"step": step["step"], "ok": step["ok"], "detail": step["detail"],
                              "downloaded": step["downloaded"], "asked_but_absent": step["asked_but_absent"]})

    audit = json.loads((RUNTIME / "pip-audit.json").read_text())
    vulnerable = [{"package": d["name"], "version": d["version"],
                   "advisories": sorted({v["id"] for v in d["vulns"]})}
                  for d in audit["dependencies"] if d.get("vulns")]
    skipped = [d["name"] for d in audit["dependencies"] if d.get("skip_reason")]
    result["pip_audit"] = {"packages_listed": len(audit["dependencies"]), "not_audited": skipped,
                           "vulnerable": vulnerable}

    scan = json.loads((RUNTIME / "modelaudit.json").read_text())
    result["modelaudit"] = {key: scan[key] for key in ("files_scanned", "bytes_scanned", "total_checks",
                                                        "passed_checks", "failed_checks", "scanner_names")}
    result["modelaudit"]["issues"] = [{"severity": i["severity"], "message": i["message"],
                                       "files": [f.replace("/artifacts/", "") for f in i.get("details", {}).get("files", [])]}
                                      for i in scan["issues"]]
    common.save("runtime.json", result)


if __name__ == "__main__":
    main()
