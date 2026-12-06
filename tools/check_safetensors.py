"""Parse each .safetensors file by hand (stdlib only) and check that it holds nothing
but a JSON index and the numeric arrays that index describes.

Layout of the format: 8 bytes (index length N) | N bytes JSON index | raw numbers.
"""
import array
import bisect
import csv
import json
import math
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bytescan
import common

ITEMSIZE = {"BOOL": 1, "U8": 1, "I8": 1, "I16": 2, "U16": 2, "F16": 2, "BF16": 2,
            "I32": 4, "U32": 4, "F32": 4, "I64": 8, "U64": 8, "F64": 8}
HIST_LO, HIST_HI, HIST_BINS = -1.0, 1.0, 200
EDGES = [HIST_LO + i * (HIST_HI - HIST_LO) / HIST_BINS for i in range(HIST_BINS + 1)]


def read_structure(data):
    """Return (index, index length, list of structural checks)."""
    checks = []

    def check(name, passed, detail):
        checks.append({"check": name, "pass": bool(passed), "detail": detail})

    length = struct.unpack_from("<Q", data)[0]
    check("Index length field is plausible", 2 <= length <= min(len(data) - 8, 100_000_000),
          f"{length:,} bytes")
    raw = data[8:8 + length]
    duplicates = []

    def pairs_hook(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            duplicates.append(len(pairs) - len(obj))
        return obj

    index = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs_hook)
    padding = len(raw) - len(raw.rstrip(b" "))
    check("Index is one UTF-8 JSON object", raw[:1] == b"{" and raw.rstrip(b" ")[-1:] == b"}",
          f"{padding} trailing space(s) as padding")
    check("Index has no duplicate names", not duplicates, f"{sum(duplicates)} duplicates")
    metadata = index.pop("__metadata__", None) or {}
    check("Free-text metadata holds only text", all(isinstance(v, str) for v in metadata.values()),
          json.dumps(metadata))

    unknown = [n for n, t in index.items() if t["dtype"] not in ITEMSIZE]
    check("Every array has a known numeric type", not unknown,
          ", ".join(f"{k}: {v}" for k, v in Counter(t["dtype"] for t in index.values()).items()))
    wrong = [n for n, t in index.items()
             if t["data_offsets"][1] - t["data_offsets"][0] != math.prod(t["shape"]) * ITEMSIZE[t["dtype"]]]
    check("Every array's byte length equals its shape times its type size", not wrong,
          f"{len(index) - len(wrong)} of {len(index)} arrays")
    spans = sorted(tuple(t["data_offsets"]) for t in index.values())
    joined = spans[0][0] == 0 and all(a[1] == b[0] for a, b in zip(spans, spans[1:]))
    check("Arrays are back to back: start at 0, no gaps, no overlaps", joined, f"{len(spans)} arrays")
    leftover = len(data) - 8 - length - spans[-1][1]
    check("Arrays end exactly at the end of the file", leftover == 0, f"{leftover} unexplained bytes")
    return index, length, metadata, checks


def float_stats(chunk):
    values = array.array("f")
    values.frombytes(chunk)
    ordered = sorted(values)
    marks = [bisect.bisect_left(ordered, edge) for edge in EDGES]
    return {
        "nonfinite": len(values) - sum(map(math.isfinite, values)),
        "zeros": values.count(0.0),
        "min": ordered[0], "max": ordered[-1],
        "sum": math.fsum(values), "sumsq": math.sumprod(values, values),
        "hist": [b - a for a, b in zip(marks, marks[1:])],
        "below": marks[0], "above": len(values) - marks[-1],
    }


def mean_std(total, squares, count):
    mean = total / count
    return mean, math.sqrt(max(squares / count - mean * mean, 0.0))


def group_depth(names):
    """Smallest name depth that splits the model into at least three components."""
    for depth in (1, 2, 3):
        if len({".".join(n.split(".")[:depth]) for n in names}) >= 3:
            return depth
    return 1


def entropy_bits(chunk):
    total = len(chunk)
    return -sum(c / total * math.log2(c / total) for c in Counter(chunk).values())


def low_bytes(payload, keep):
    """Drop the top bytes of every 4-byte float, keeping the `keep` low bytes.
    Finds payloads hidden in the less significant bytes of each weight."""
    out = bytearray(len(payload) // 4 * keep)
    for k in range(keep):
        out[k::keep] = payload[k::4]
    return bytes(out)


def analyse(repo, name, path):
    assert sys.byteorder == "little", "safetensors stores little-endian numbers"
    data = path.read_bytes()
    index, length, metadata, checks = read_structure(data)
    payload = data[8 + length:]
    file_bytes = len(data)
    del data

    depth = group_depth(index)
    components = defaultdict(lambda: {"arrays": 0, "values": 0, "bytes": 0})
    kinds = defaultdict(lambda: {"arrays": 0, "values": 0, "min": math.inf, "max": -math.inf,
                                 "sum": 0.0, "sumsq": 0.0})
    totals = {"values": 0, "nonfinite": 0, "zeros": 0, "min": math.inf, "max": -math.inf,
              "sum": 0.0, "sumsq": 0.0, "hist": [0] * HIST_BINS, "below": 0, "above": 0}
    integers, inventory, filters = [], [], None

    for tensor_name, tensor in sorted(index.items(), key=lambda item: item[1]["data_offsets"][0]):
        begin, end = tensor["data_offsets"]
        count = math.prod(tensor["shape"])
        row = {"name": tensor_name, "dtype": tensor["dtype"], "shape": tensor["shape"],
               "values": count, "bytes": end - begin}
        component = components[".".join(tensor_name.split(".")[:depth])]
        component["arrays"] += 1
        component["values"] += count
        component["bytes"] += end - begin
        if tensor["dtype"] == "F32":
            stats = float_stats(payload[begin:end])
            mean, std = mean_std(stats["sum"], stats["sumsq"], count)
            row.update(min=stats["min"], max=stats["max"], mean=mean, std=std)
            kind = kinds[tensor_name.rsplit(".", 1)[-1]]
            kind["arrays"] += 1
            for bucket in (kind, totals):
                bucket["values"] += count
                bucket["min"] = min(bucket["min"], stats["min"])
                bucket["max"] = max(bucket["max"], stats["max"])
                bucket["sum"] += stats["sum"]
                bucket["sumsq"] += stats["sumsq"]
            for key in ("nonfinite", "zeros", "below", "above"):
                totals[key] += stats[key]
            totals["hist"] = [a + b for a, b in zip(totals["hist"], stats["hist"])]
            if filters is None and len(tensor["shape"]) == 4 and tensor["shape"][1] == 3:
                values = array.array("f")
                values.frombytes(payload[begin:end])
                filters = {"name": tensor_name, "shape": tensor["shape"],
                           "values": [round(v, 5) for v in values]}
        elif tensor["dtype"] == "I64":
            values = array.array("q")
            values.frombytes(payload[begin:end])
            row.update(min=min(values), max=max(values))
            integers.append({"name": tensor_name, "shape": tensor["shape"], "values": list(values[:8])})
        inventory.append(row)

    for bucket in list(kinds.values()) + [totals]:
        bucket["mean"], bucket["std"] = mean_std(bucket.pop("sum"), bucket.pop("sumsq"), bucket["values"])

    csv_name = f"tensors-{common.folder(repo)}.csv"
    with (common.EVIDENCE / csv_name).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, ["name", "dtype", "shape", "values", "bytes", "min", "max", "mean", "std"])
        writer.writeheader()
        writer.writerows(inventory)

    aligned = all(ITEMSIZE[t["dtype"]] % 4 == 0 for t in index.values())
    return {
        "repo": repo, "path": name,
        "file_bytes": file_bytes, "index_bytes": length, "data_bytes": len(payload),
        "checks": checks, "metadata": metadata,
        "arrays": len(index), "values": sum(r["values"] for r in inventory),
        "dtypes": dict(Counter(t["dtype"] for t in index.values())),
        "components": [{"name": k, **v} for k, v in components.items()],
        "float_kinds": [{"kind": k, **v} for k, v in kinds.items()],
        "floats": {**totals, "hist_lo": HIST_LO, "hist_hi": HIST_HI},
        "integers": {"arrays": len(integers),
                     "names_end_with": sorted({i["name"].rsplit(".", 1)[-1] for i in integers}),
                     "distinct_values": sorted({v for i in integers for v in i["values"]})},
        "largest_arrays": sorted(inventory, key=lambda r: r["bytes"], reverse=True)[:5],
        "first_filters": filters,
        "byte_plane_entropy_bits": [round(entropy_bits(payload[k::4]), 3) for k in range(4)] if aligned else None,
        "byte_scans": {
            "all bytes of the numeric data": bytescan.scan(payload),
            "low 3 bytes of every number": bytescan.scan(low_bytes(payload, 3)) if aligned else None,
            "low 2 bytes of every number": bytescan.scan(low_bytes(payload, 2)) if aligned else None,
        },
        "inventory_csv": f"evidence/{csv_name}",
    }


def main():
    common.EVIDENCE.mkdir(exist_ok=True)
    results = []
    for repo, _commit, name, path in common.entries():
        if name.endswith(".safetensors"):
            print(f"analysing {repo}/{name} ...", flush=True)
            results.append(analyse(repo, name, path))
    common.save("safetensors.json", results)


if __name__ == "__main__":
    main()
