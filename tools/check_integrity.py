"""Compare each downloaded file with what Hugging Face publishes for the pinned commit.

Hugging Face publishes a SHA-256 only for large (LFS) files. Every file, large or
small, has a git blob id (SHA-1) that the commit hash pins, so both are checked.
The per-file results of Hugging Face's own scanners are recorded alongside.
"""
import hashlib
import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common


def digests(path):
    """Return (size, sha256, git blob id) of a local file."""
    size = path.stat().st_size
    sha256, blob = hashlib.sha256(), hashlib.sha1(b"blob %d\0" % size)
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            sha256.update(block)
            blob.update(block)
    return size, sha256.hexdigest(), blob.hexdigest()


def lfs_pointer_blob_id(sha256, size):
    """Git stores a small pointer for an LFS file; this is that pointer's blob id."""
    pointer = f"version https://git-lfs.github.com/spec/v1\noid sha256:{sha256}\nsize {size}\n".encode()
    return hashlib.sha1(b"blob %d\0" % len(pointer) + pointer).hexdigest()


def published(repo, commit):
    """File listing of the repository at the commit, as served by the Hub API.
    The Hub occasionally leaves out the scan status, so ask up to three times."""
    url = f"https://huggingface.co/api/models/{repo}/tree/{commit}?recursive=true&expand=true"
    request = urllib.request.Request(url, headers={"User-Agent": "curl"})
    for _attempt in range(3):
        with urllib.request.urlopen(request, timeout=60) as response:
            listing = {e["path"]: e for e in json.load(response) if e["type"] == "file"}
        if all("securityFileStatus" in e for e in listing.values()):
            break
    return listing


def scans(entry):
    """Reduce the Hub's securityFileStatus to scanner -> {status, message}."""
    status = entry.get("securityFileStatus") or {}
    result = {"overall": status.get("status", "unknown")}
    for key, value in status.items():
        if isinstance(value, dict):
            result[key] = {"status": value.get("status"), "message": value.get("message", "")}
    return result


def main():
    files, repos = [], []
    for item in common.catalog():
        repo, commit = item["repo"], item["commit"]
        listing = published(repo, commit)
        for name in item["files"]:
            entry = listing[name]
            size, sha256, blob = digests(common.ARTIFACTS / common.folder(repo) / name)
            lfs = entry.get("lfs")
            files.append({
                "repo": repo,
                "commit": commit,
                "path": name,
                "url": f"https://huggingface.co/{repo}/resolve/{commit}/{name}",
                "storage": "lfs" if lfs else "git",
                "size": size,
                "size_matches": size == entry["size"],
                "sha256": sha256,
                "published_sha256": lfs["oid"] if lfs else None,
                "sha256_matches": (sha256 == lfs["oid"]) if lfs else None,
                "git_blob_id": lfs_pointer_blob_id(sha256, size) if lfs else blob,
                "published_git_blob_id": entry["oid"],
                "git_blob_id_matches": (lfs_pointer_blob_id(sha256, size) if lfs else blob) == entry["oid"],
                "hub_scans": scans(entry),
            })
        skipped = sorted(set(listing) - set(item["files"]))
        repos.append({
            "repo": repo,
            "commit": commit,
            "files_in_repository": len(listing),
            "files_fetched": len(item["files"]),
            "not_fetched": [{"path": p, "size": listing[p]["size"]} for p in skipped],
        })
    checked = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    common.save("integrity.json", {"checked": checked, "files": files, "repositories": repos})
    bad = [f["path"] for f in files if not (f["size_matches"] and f["git_blob_id_matches"])]
    print(f"{len(files)} files checked, {len(bad)} mismatches {bad or ''}")


if __name__ == "__main__":
    main()
