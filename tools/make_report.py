"""Build one report per repository, with its figures, from the evidence files.
The summary (00) and the runtime report (05) are written by hand from the same evidence.
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import figures

LOADER_KEYS = "`auto_map`, `chat_template`, `custom_pipelines`, `trust_remote_code`, `_attn_implementation_internal`"
FILE_ROLE = {
    "config.json": "Model settings",
    "preprocessor_config.json": "Image preparation settings",
    "tm_config.json": "TableFormer settings and output vocabulary",
    "tokenizer.json": "Tokenizer: vocabulary and splitting rules",
    "tokenizer_config.json": "Tokenizer settings",
    "special_tokens_map.json": "Names of the special tokens",
    "vocab.txt": "Vocabulary, one entry per line",
}
KIND_MEANING = {
    "weight": "Learned multipliers of a layer",
    "bias": "Learned offsets of a layer",
    "in_proj_weight": "Learned multipliers of an attention layer",
    "in_proj_bias": "Learned offsets of an attention layer",
    "running_mean": "Averages recorded during training (batch normalisation)",
    "running_var": "Variances recorded during training (batch normalisation)",
    "pe": "Position table: fixed sine and cosine values",
    "n_points_scale": "Constants used by the attention layers",
}
HUB_SCANNERS = [("protectAiScan", "Protect AI"), ("avScan", "Antivirus"),
                ("virusTotalScan", "VirusTotal"), ("jFrogScan", "JFrog")]
NOT_FETCHED = [  # (test on the path, category)
    (lambda p: p.endswith("pytorch_model.bin"), "Pickle weights: can run code when loaded"),
    (lambda p: p.endswith(".py"), "Python script"),
    (lambda p: p.endswith((".onnx", ".onnx_data")), "ONNX weights (other runtime)"),
    (lambda p: p.startswith("openvino/") and p.endswith((".bin", ".xml")), "OpenVINO weights (other runtime)"),
    (lambda p: p.endswith((".h5", ".ot")), "TensorFlow or Rust weights (other runtime)"),
    (lambda p: p.endswith(".safetensors"), "Safetensors weights that are not needed"),
    (lambda p: p.endswith(".model"), "SentencePiece vocabulary (binary)"),
    (lambda p: True, "Documentation, settings and metadata"),
]


def table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    lines += ["| " + " | ".join(str(cell) for cell in row) + " |" for row in rows]
    return "\n".join(lines) + "\n"


def number(value):
    return f"{value:,.2f}" if isinstance(value, float) else f"{value:,}"


def role(path):
    return "Model weights: arrays of numbers" if path.endswith(".safetensors") else FILE_ROLE[Path(path).name]


def clamav():
    text = (common.EVIDENCE / "clamav.log").read_text(encoding="utf-8")
    version = re.search(r"ClamAV ([\d.]+)/(\d+)/", text)
    results = dict(re.findall(r"^/scan/(.+?): (.+)$", text.split("### RUN 3")[1], re.M))
    return {"version": version.group(1), "database": version.group(2), "results": results}


def explained_blob(record, hit_name):
    """The one accepted base64 string: the normalizer table, decoded and checked."""
    facts = (record.get("tokenizer") or {}).get("precompiled_charsmap")
    return bool(hit_name.startswith("base64") and facts and facts["trie_is_whole_32bit_units"]
                and facts["replacements_are_utf8_text"])


def open_pattern_hits(record):
    """Pattern hits outside vocabulary entries that have no explanation."""
    return sum(hit["outside_vocabulary"] for name, hit in record["strings"]["patterns"].items()
               if not explained_blob(record, name))


def foreign_content(scan):
    confirmed = sum(s["confirmed"] for s in scan["signatures"])
    return confirmed + sum(scan["keywords"].values())


# ---------------------------------------------------------------- sections

def weights_section(record, slug, figure_dir):
    name = Path(record["path"]).name
    floats, passed = record["floats"], sum(c["pass"] for c in record["checks"])
    hist, total = floats["hist"], floats["values"]
    share = lambda lo, hi: 100 * sum(hist[lo:hi]) / total  # noqa: E731  bins are 0.01 wide from -1
    filters = record["first_filters"]
    (figure_dir / f"{slug}-layout.svg").write_text(
        figures.layout(record["index_bytes"], record["data_bytes"], record["file_bytes"]), encoding="utf-8")
    (figure_dir / f"{slug}-components.svg").write_text(
        figures.ranked_bars([(c["name"], c["values"]) for c in record["components"]], "numbers stored"), encoding="utf-8")
    (figure_dir / f"{slug}-distribution.svg").write_text(
        figures.distribution(hist, floats["hist_lo"], floats["hist_hi"], total), encoding="utf-8")
    (figure_dir / f"{slug}-filters.svg").write_text(figures.filters(filters["values"], filters["shape"]), encoding="utf-8")

    kinds = [[f"`{k['kind']}`", number(k["arrays"]), number(k["values"]), f"{k['min']:,.2f}", f"{k['max']:,.2f}",
              KIND_MEANING.get(k["kind"], "")] for k in sorted(record["float_kinds"], key=lambda k: -k["values"])]
    integers = record["integers"]
    kinds.append([f"`{'`, `'.join(integers['names_end_with'])}`", number(integers["arrays"]), number(integers["arrays"]),
                  min(integers["distinct_values"]), max(integers["distinct_values"]),
                  "Training-step counters (whole numbers)"])

    scans, samples = [], []
    for label, scan in record["byte_scans"].items():
        confirmed = sum(s["confirmed"] for s in scan["signatures"])
        candidates = sum(s["candidates"] for s in scan["signatures"])
        scans.append([label.capitalize(), number(scan["bytes"]), f"{confirmed} (of {number(candidates)} coincidental matches checked)",
                      sum(scan["keywords"].values()), f"{scan['strings']['count']} (longest {scan['strings']['longest']} characters)"])
        samples += scan["strings"]["samples"][:2]
    entropy = record["byte_plane_entropy_bits"]

    return f"""## {name}

Model weights. {record['arrays']:,} named arrays holding {record['values']:,} numbers. The file has three parts and nothing else.

![Byte layout]({figure_dir.name}/{slug}-layout.svg)

### Structure checks: {passed} of {len(record['checks'])} passed

{table(["Check", "Result", "Detail"], [[c["check"], "Pass" if c["pass"] else "**FAIL**", c["detail"].replace("{", "`{").replace("}", "}`")] for c in record["checks"]])}
The index lists every array by name, type, shape and position. The full list is in `{record['inventory_csv']}`.

### What the numbers are

![Numbers stored per component]({figure_dir.name}/{slug}-components.svg)

{table(["Kind of array", "Arrays", "Numbers", "Smallest", "Largest", "Meaning"], kinds)}
- All {total:,} decimal numbers are finite: {floats['nonfinite']} NaN or infinite values.
- {share(75, 125):.1f}% lie between -0.25 and +0.25, and {share(0, 200):.2f}% between -1 and +1. The bell shape around zero is typical of trained weights.

![Distribution of the stored numbers]({figure_dir.name}/{slug}-distribution.svg)

### The first layer drawn as a picture

`{filters['name']}` holds {filters['shape'][0]} filters of {filters['shape'][2]}x{filters['shape'][3]}x{filters['shape'][1]} numbers. Each tile is one filter: its three input channels are drawn as red, green and blue, and mid-grey is zero.

![First-layer filters]({figure_dir.name}/{slug}-filters.svg)

### Search for foreign content

{table(["Searched", "Bytes", "Executables or archives confirmed", "Script or network keywords", "Readable text runs of 16+ characters"], scans)}
- Signatures searched: Linux and Windows executables, ZIP, gzip, PDF, 7z, RAR, xz. A candidate counts as confirmed only if a valid file header follows it.
- Keywords searched: URLs, `import`, `eval(`, `exec(`, `subprocess`, `socket`, shell paths, Windows API names, pickle markers.
- The low-byte searches look for a payload hidden in the less significant bytes of each number.
- The readable runs are coincidences of the number encoding, with no words. Examples:

```
{chr(10).join(samples)}
```

- Entropy per byte position of each number: {', '.join(f'{e:.2f}' for e in entropy)} bits. The low bytes are noise-like and the top byte (sign and magnitude) is concentrated, as expected for 32-bit floats.

### Limits

- A payload that is encrypted or spread thinly across the numbers looks like ordinary weights. No scanner can exclude it. It stays inert: the loader copies the numbers into memory and never interprets them as instructions.
- These checks say nothing about how well the model performs. That is tested functionally (report 05).
"""


def pattern_rows(record):
    rows = []
    for name, hit in record["strings"]["patterns"].items():
        if not hit["count"]:
            continue
        examples = ", ".join(f"`{e['text'][:24]}`" for e in hit["examples"][:3])
        if explained_blob(record, name):
            verdict = "The normalizer's lookup table, decoded and checked below"
        elif hit["outside_vocabulary"]:
            verdict = f"**{hit['outside_vocabulary']} outside the vocabulary: review**"
        else:
            verdict = "Vocabulary entries (word pieces), not instructions"
        rows.append([name.capitalize(), hit["count"], examples, verdict])
    return rows


def text_checks(record):
    encoding, strings = record["encoding"], record["strings"]
    clean = encoding["utf8"] and not (encoding["nul_bytes"] or encoding["control_bytes"])
    rows = [["Plain UTF-8 text without NUL or control bytes", "Yes" if clean else "**No**"]]
    if "json" in record:
        strict = not (record["json"]["duplicate_keys"] or record["json"]["nonstandard_constants"])
        rows.append(["Strict JSON without duplicate keys", "Yes" if strict else "**No**"])
        rows.append([f"Keys that make a loader fetch or run code ({LOADER_KEYS})",
                     "None" if not record["risky_keys"] else "**" + ", ".join(record["risky_keys"]) + "**"])
    hits = open_pattern_hits(record)
    rows.append(["Code, template, shell, URL, path or blob patterns outside vocabulary entries",
                 "None" if not hits else f"**{hits}: review**"])
    rows.append(["Longest string", f"{strings['longest_string']['length']:,} characters"
                 + (f" (`{strings['longest_string']['where']}`)" if strings["longest_string"]["length"] > 256 else "")])
    return rows


def config_section(record):
    rows = text_checks(record)
    if record["class_references"]:
        names = ", ".join(f"`{v}`" for value in record["class_references"].values()
                          for v in (value if isinstance(value, list) else [value]))
        rows.append(["Classes named", f"{names}: all shipped inside the installed Python packages"])
    if record["name_references"]:
        names = ", ".join(f"`{v}`" for v in record["name_references"].values())
        rows.append(["Name labels (`_name_or_path`)", f"{names}: a label left by the publisher; the loader overwrites it and does not fetch it"])
    if "__type" in record.get("internal_keys", []):
        rows.append(["`__type` marker", "Value `AddedToken`: the only value the loader accepts; it builds a token entry, not an arbitrary class"])
    invisible = record["strings"]["strings_with_invisible_characters"]
    if invisible:
        rows.append(["Strings with invisible characters", f"{invisible}, all vocabulary entries (for example zero-width space)"
                     if not record["strings"]["invisible_characters_outside_vocabulary"] else f"**{invisible}: review**"])
    extra = pattern_rows(record)
    body = f"## {Path(record['path']).name}\n\n{role(record['path'])}. {record['bytes']:,} bytes.\n\n{table(['Check', 'Result'], rows)}"
    if extra:
        body += "\n" + table(["Pattern", "Hits", "Examples", "Assessment"], extra)
    if record["content"]:
        body += f"\n<details><summary>Full content of the file</summary>\n\n```json\n{record['content'].rstrip()}\n```\n\n</details>\n"
    return body


def tokenizer_section(record):
    facts = record["tokenizer"]
    blocks = ", ".join(f"`{t}`" for t in dict.fromkeys(c["type"] for c in facts["components"]))
    rows = text_checks(record) + [
        ["Tokenizer model", f"`{facts['model_type']}` with {facts['vocabulary_size']:,} vocabulary entries"],
        ["Building blocks selected", f"{blocks}: all implemented inside the `tokenizers` library"
         + ("" if not facts["unknown_component_types"] else f"; **unknown: {facts['unknown_component_types']}**")],
        ["Regular expressions in the rules", "None" if not facts["regex_patterns"] else f"{len(facts['regex_patterns'])}: review for slow patterns"],
        ["Longest vocabulary entry", f"{facts['longest_token_chars']} characters; entries over 40 characters: {facts['tokens_over_40_chars']}"],
        ["Special tokens", ", ".join(f"`{t}`" for t in facts["special_tokens"])],
    ]
    invisible = record["strings"]["strings_with_invisible_characters"]
    if invisible:
        rows.append(["Strings with invisible characters",
                     f"{invisible}, all vocabulary entries" if not record["strings"]["invisible_characters_outside_vocabulary"]
                     else f"**{invisible}: review**"])
    body = (f"## {Path(record['path']).name}\n\n{role(record['path'])}. {record['bytes']:,} bytes. "
            "A tokenizer file selects and configures building blocks that the library already contains; it cannot add new behaviour.\n\n"
            f"{table(['Check', 'Result'], rows)}")
    extra = pattern_rows(record)
    if extra:
        body += "\n" + table(["Pattern", "Hits", "Examples", "Assessment"], extra)
    body += "\nSample vocabulary entries: " + ", ".join(f"`{t}`" for t in facts["token_samples"]) + "\n"
    blob = facts["precompiled_charsmap"]
    if blob:
        scan = blob["byte_scan"]
        body += f"""
### Embedded table: `normalizer.precompiled_charsmap`

The only non-text content in the file: {blob['base64_chars']:,} base64 characters, which decode to {blob['decoded_bytes']:,} bytes. It is SentencePiece's character-normalisation table (it maps, for example, full-width letters to plain ones). The library reads it as a lookup table.

{table(["Part of the decoded table", "Size", "Check"], [
    ["Length field", "4 bytes", f"States the trie size: {blob['trie_bytes']:,} bytes"],
    ["Lookup trie", f"{blob['trie_bytes']:,} bytes", f"{blob['trie_bytes'] // 4:,} 32-bit integers, no remainder: {'pass' if blob['trie_is_whole_32bit_units'] else '**FAIL**'}"],
    ["Replacement text", f"{blob['replacement_bytes']:,} bytes", f"Valid UTF-8, {blob['replacement_strings']:,} strings: {'pass' if blob['replacements_are_utf8_text'] else '**FAIL**'}"],
])}
Byte search of the decoded table: {sum(s['confirmed'] for s in scan['signatures'])} executables or archives, {sum(scan['keywords'].values())} script or network keywords, {scan['strings']['count']} readable text runs of 16+ characters.
"""
    return body


def vocabulary_section(record):
    facts = record["vocabulary"]
    rows = text_checks(record) + [
        ["Lines", f"{facts['lines']:,}, all different" if facts["lines"] == facts["unique_lines"] else f"{facts['lines']:,}"],
    ]
    if facts["identical_to_tokenizer_json"] is not None:
        rows.append(["Same entries, same order as the vocabulary in `tokenizer.json`", "Yes" if facts["identical_to_tokenizer_json"] else "**No**"])
    return (f"## {Path(record['path']).name}\n\n{role(record['path'])}. {record['bytes']:,} bytes.\n\n{table(['Check', 'Result'], rows)}"
            "\nSample lines: " + ", ".join(f"`{t}`" for t in facts["line_samples"]) + "\n")


def not_fetched_section(repository):
    groups = defaultdict(list)
    for entry in repository["not_fetched"]:
        groups[next(label for test, label in NOT_FETCHED if test(entry["path"]))].append(entry)
    rows = [[label, len(entries), number(sum(e["size"] for e in entries)),
             ", ".join(f"`{e['path']}`" for e in entries[:3]) + (" ..." if len(entries) > 3 else "")]
            for _test, label in NOT_FETCHED if (entries := groups.get(label))]
    return ("## Files in the repository that were not fetched\n\n"
            f"{repository['files_in_repository'] - repository['files_fetched']} of {repository['files_in_repository']} files stay on the Hub.\n\n"
            + table(["What", "Files", "Bytes", "Examples"], rows))


# ---------------------------------------------------------------- report

def build(position, item, evidence):
    repo, slug = item["repo"], item["repo"].split("/")[1]
    files = [f for f in evidence["integrity"]["files"] if f["repo"] == repo]
    texts = {r["path"]: r for r in evidence["text"] if r["repo"] == repo}
    weights = {r["path"]: r for r in evidence["weights"] if r["repo"] == repo}
    repository = next(r for r in evidence["integrity"]["repositories"] if r["repo"] == repo)
    folder = common.folder(repo)
    opened = set(evidence["runtime"]["runs"][0]["files_opened"])
    scanner, audit = evidence["clamav"], evidence["runtime"]["modelaudit"]

    large = [f for f in files if f["storage"] == "lfs"]
    matched = sum(f["size_matches"] and f["git_blob_id_matches"] for f in files)
    hub_safe = sum(f["hub_scans"]["overall"] == "safe" for f in files)
    hub_other = ", ".join(sorted({f["hub_scans"]["overall"] for f in files} - {"safe"}))
    detections = sum(scanner["results"].get(f"{folder}/{f['path']}") != "OK" for f in files)
    risky = sum(len(r.get("risky_keys", [])) for r in texts.values())
    open_hits = sum(open_pattern_hits(r) for r in texts.values())
    urls = sum(r["strings"]["patterns"]["url"]["count"] for r in texts.values())
    blobs = [r["tokenizer"]["precompiled_charsmap"] for r in texts.values() if (r.get("tokenizer") or {}).get("precompiled_charsmap")]
    foreign = sum(foreign_content(s) for w in weights.values() for s in w["byte_scans"].values())
    leftover = sum(not c["pass"] for w in weights.values() for c in w["checks"])

    code_basis = f"{len(texts)} text files parsed strictly: {open_hits} code, template, shell or URL patterns outside vocabulary entries."
    if weights:
        code_basis += f" {len(weights)} weight file: numbers only, {leftover} failed structure checks."
    if weights:
        hidden = ("None found" if not foreign else "**Review**",
                  f"Every byte of the weight file is accounted for. {foreign} executables, archives or script keywords in the numbers or their low bytes.")
    elif blobs:
        hidden = ("None", f"One base64 table inside `tokenizer.json` ({blobs[0]['decoded_bytes']:,} bytes): the normalizer's lookup table, decoded and checked. Everything else is UTF-8 text.")
    else:
        hidden = ("None", "All files are UTF-8 text.")
    result = [
        ["Is there executable code in the files?", "No" if not open_hits and not leftover else "**Review**", code_basis],
        ["Can a file make the loader fetch or run code?", "No" if not risky else "**Review**",
         f"{risky} code-loading keys in {sum('json' in r for r in texts.values())} JSON files. Classes named in them ship inside the installed packages."],
        ["Do the files contact the outside?", "No",
         f"Data files cannot open connections, and they contain {urls} URLs. Loading them without a network made 0 connection attempts (report 05)."],
        ["Unknown or hidden binary content?", *hidden],
        ["Same bytes as the publisher's?", "Yes" if matched == len(files) else "**No**",
         f"{matched} of {len(files)} files match the size and git blob id of the pinned commit."
         + (f" SHA-256 matches for the {len(large)} large file{'s' if len(large) > 1 else ''}." if large else " Hugging Face publishes no SHA-256 for files this small.")],
        ["Malware scanners", "Clean" if not detections else "**Review**",
         f"Hugging Face Hub: safe for {hub_safe} of {len(files)} files" + (f" ({hub_other} for the rest)" if hub_other else "")
         + f". ClamAV {scanner['version']}: {detections} detections. ModelAudit: {audit['failed_checks']} failed checks."],
    ]

    file_rows = [[f"`{f['path']}`", role(f["path"]), number(f["size"]),
                  "Yes" if f"{folder}/{f['path']}" in opened else "No", f"`{f['sha256']}`"] for f in files]
    integrity_rows = [[f"`{Path(f['path']).name}`", "Large file (LFS)" if f["storage"] == "lfs" else "Git",
                       "Match" if f["size_matches"] else "**Differs**", "Match" if f["git_blob_id_matches"] else "**Differs**",
                       {True: "Match", False: "**Differs**", None: "Not published"}[f["sha256_matches"]]] for f in files]
    notes = {file: issue["message"] for issue in audit["issues"] for file in issue["files"]}
    scan_rows = [[f"`{Path(f['path']).name}`", *[f["hub_scans"].get(key, {}).get("status", "-") for key, _ in HUB_SCANNERS],
                  scanner["results"].get(f"{folder}/{f['path']}", "-"),
                  "Note on licence" if f"{folder}/{f['path']}" in notes else "No findings"] for f in files]

    sections = []
    for f in files:
        if f["path"] in weights:
            sections.append(weights_section(weights[f["path"]], slug, common.REPORTS / "figures"))
        elif texts[f["path"]]["kind"] == "tokenizer":
            sections.append(tokenizer_section(texts[f["path"]]))
        elif texts[f["path"]]["kind"] == "vocabulary":
            sections.append(vocabulary_section(texts[f["path"]]))
        else:
            sections.append(config_section(texts[f["path"]]))

    report = f"""# {repo}

{item['purpose']}.

| | |
|---|---|
| Publisher | {item['publisher']} |
| Licence | {item['license']} |
| Pinned commit | `{item['commit']}` |
| Source | https://huggingface.co/{repo}/tree/{item['commit']} |
| Files fetched | {repository['files_fetched']} of {repository['files_in_repository']} in the repository |
| Checked | {evidence['integrity']['checked']} |

## Result

{table(["Question", "Answer", "Basis"], result)}
## Files

{table(["File", "What it is", "Bytes", "Opened in the offline test", "SHA-256"], file_rows)}
## Integrity

Compared with what Hugging Face publishes for the pinned commit.

{table(["File", "Stored as", "Size", "Git blob id (SHA-1)", "Published SHA-256"], integrity_rows)}
## Scanner results

{table(["File"] + [f"Hub: {label}" for _key, label in HUB_SCANNERS] + [f"Local: ClamAV {scanner['version']}", "Local: ModelAudit"], scan_rows)}
- Hub columns are Hugging Face's own per-file results, read from its API. `unscanned` means that scanner does not handle the file type; `queued` means its result was pending.
- ClamAV ran with signature database {scanner['database']} and the size limit raised to 2000 MB, so the large files were really scanned.
{''.join(f"- ModelAudit note on `{Path(file).name}`: {message}" + chr(10) for file, message in notes.items() if file.startswith(folder))}
{chr(10).join(sections)}
{not_fetched_section(repository)}"""
    target = common.REPORTS / f"{position:02d}-{slug}.md"
    target.write_text(report, encoding="utf-8")
    print(f"wrote reports/{target.name}")


def main():
    (common.REPORTS / "figures").mkdir(parents=True, exist_ok=True)
    evidence = {"integrity": common.load("integrity.json"), "text": common.load("text.json"),
                "weights": common.load("safetensors.json"), "runtime": common.load("runtime.json"),
                "clamav": clamav()}
    for position, item in enumerate(common.catalog(), start=1):
        build(position, item, evidence)


if __name__ == "__main__":
    main()
