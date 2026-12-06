"""Shared helpers: the catalog of approved files and where things live. Stdlib only."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARTIFACTS = ROOT / "artifacts"
EVIDENCE = ROOT / "evidence"
REPORTS = ROOT / "reports"


def catalog():
    return json.loads((ROOT / "tools" / "catalog.json").read_text(encoding="utf-8"))


def folder(repo):
    """Local folder name of a repository, e.g. org/name -> org--name."""
    return repo.replace("/", "--")


def entries():
    """Yield (repo, commit, path_in_repo, local_path) for every catalogued file."""
    for item in catalog():
        for name in item["files"]:
            yield item["repo"], item["commit"], name, ARTIFACTS / folder(item["repo"]) / name


def save(name, data):
    EVIDENCE.mkdir(exist_ok=True)
    text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    (EVIDENCE / name).write_text(text, encoding="utf-8")
    print(f"wrote evidence/{name}")


def load(name):
    return json.loads((EVIDENCE / name).read_text(encoding="utf-8"))
