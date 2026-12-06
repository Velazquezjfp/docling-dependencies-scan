"""Inspect every non-tensor file: is it plain text, does it parse strictly, and does
any string in it look like code, a template, a URL or an embedded binary blob?
"""
import base64
import json
import re
import struct
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bytescan
import common

# Keys that make the Hugging Face loaders fetch code, run code or render a template.
# `_attn_implementation_internal` is the trigger of CVE-2026-4372 (transformers < 5.3.0).
RISKY_KEYS = {"auto_map", "chat_template", "custom_pipelines", "trust_remote_code",
              "_attn_implementation_internal", "_attn_implementation",
              "_target_", "__class__", "__reduce__", "py/object", "py/reduce"}
# Keys whose value names a class that ships inside the installed Python package.
CLASS_KEYS = {"architectures", "model_type", "tokenizer_class", "image_processor_type",
              "processor_class", "feature_extractor_type"}
NAME_KEYS = {"_name_or_path", "name_or_path"}

# Each pattern needs syntax (a space, a bracket, a slash) that a single vocabulary
# word cannot contain, so ordinary tokens such as "import" or "curl" do not match.
PATTERNS = {name: re.compile(regex) for name, regex in {
    "python call (eval, exec, system ...)": r"\b(?:eval|exec|compile|__import__|system|popen|getattr)\s*\(",
    "python import statement": r"\b(?:import|from)\s+[A-Za-z_][\w.]*",
    "dunder name (__x__)": r"__[a-z]{3,}__",
    "template syntax ({{ or {%)": r"\{\{|\{%|%\}",
    "html or javascript": r"<script|javascript:|\bon(?:error|load)\s*=",
    "shell command": r"\$\(|`[^`]+`|\|\s*(?:sh|bash)\b|\b(?:curl|wget|nc|bash|sh|powershell|cmd)\s+-",
    "url": r"[A-Za-z][A-Za-z0-9+.-]{1,10}://[^\s\"'<>]{3,}",
    "ipv4 address": r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
    "path traversal (../)": r"\.\.[/\\]",
    "absolute file path": r"(?:^|[\s\"'=])(?:/(?:home|etc|usr|tmp|var|root|opt|mnt|data)/|[A-Za-z]:\\)",
    "base64-like blob (120+ chars)": r"[A-Za-z0-9+/]{120,}={0,2}",
}.items()}

# Paths whose strings are vocabulary entries (word pieces), not settings.
VOCABULARY_PATHS = ("model.vocab", "added_tokens", "dataset_wordmap")

# Building blocks that the `tokenizers` library implements itself. A tokenizer.json
# can only select and configure these; it cannot define new behaviour.
KNOWN_COMPONENTS = {
    "BertNormalizer", "NFC", "NFD", "NFKC", "NFKD", "Sequence", "Lowercase", "Strip",
    "StripAccents", "Replace", "Prepend", "Precompiled", "Nmt", "ByteLevel",
    "BertPreTokenizer", "CharDelimiterSplit", "Digits", "Metaspace", "Punctuation",
    "Split", "UnicodeScripts", "Whitespace", "WhitespaceSplit", "FixedLength",
    "BertProcessing", "RobertaProcessing", "TemplateProcessing",
    "BPEDecoder", "CTC", "WordPiece", "Fuse", "ByteFallback",
    "BPE", "WordLevel", "Unigram",
}
EMBED_LIMIT = 8192  # files up to this size are quoted in full in the report


def encoding_facts(raw):
    try:
        raw.decode("utf-8")
        valid = True
    except UnicodeDecodeError:
        valid = False
    control = sum(raw.count(bytes([c])) for c in range(32) if c not in (9, 10, 13))
    return {"utf8": valid, "bom": raw.startswith(b"\xef\xbb\xbf"),
            "nul_bytes": raw.count(b"\0"), "control_bytes": control + raw.count(b"\x7f")}


def parse_json(text):
    """Strict parse that also reports duplicate keys and non-standard constants."""
    duplicates, constants = [], []

    def pairs_hook(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            seen = set()
            duplicates.extend(k for k, _ in pairs if k in seen or seen.add(k))
        return obj

    doc = json.loads(text, object_pairs_hook=pairs_hook, parse_constant=constants.append)
    return doc, duplicates, constants


def walk(node, path=""):
    """Yield (path, text) for every key and every string value."""
    if isinstance(node, dict):
        for key, value in node.items():
            yield path, key
            yield from walk(value, f"{path}.{key}" if path else key)
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from walk(value, f"{path}[{index}]")
    elif isinstance(node, str):
        yield path, node


def walk_keys(node, path=""):
    """Yield (path, key) for every setting name. Vocabulary tables are skipped,
    because their keys are word pieces rather than settings."""
    if isinstance(node, dict):
        for key, value in node.items():
            here = f"{path}.{key}" if path else key
            if not here.startswith(VOCABULARY_PATHS):
                yield path, key
                yield from walk_keys(value, here)
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from walk_keys(value, f"{path}[{index}]")


def find_keys(node, wanted, path=""):
    """Yield (path, value) for every key in `wanted`, at any depth."""
    if isinstance(node, dict):
        for key, value in node.items():
            here = f"{path}.{key}" if path else key
            if key in wanted:
                yield here, value
            yield from find_keys(value, wanted, here)
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from find_keys(value, wanted, f"{path}[{index}]")


def scan_strings(strings, all_vocabulary=False):
    """Pattern hits and length facts for a list of (path, text)."""
    hits = {name: {"count": 0, "outside_vocabulary": 0, "inside": [], "outside": []}
            for name in PATTERNS}
    longest, over_256, invisible, invisible_outside = ("", ""), 0, 0, 0
    for path, text in strings:
        in_vocabulary = all_vocabulary or path.startswith(VOCABULARY_PATHS)
        if len(text) > len(longest[1]):
            longest = (path, text)
        over_256 += len(text) > 256
        if any(unicodedata.category(c) in ("Cc", "Cf") for c in text):
            invisible += 1
            invisible_outside += not in_vocabulary
        for name, regex in PATTERNS.items():
            if regex.search(text):
                hit = hits[name]
                hit["count"] += 1
                hit["outside_vocabulary"] += not in_vocabulary
                bucket = hit["inside" if in_vocabulary else "outside"]
                if len(bucket) < 5:
                    bucket.append({"where": path, "text": text[:80]})
    patterns = {name: {"count": h["count"], "outside_vocabulary": h["outside_vocabulary"],
                       "examples": (h["outside"] + h["inside"])[:5]}
                for name, h in hits.items()}
    return {
        "strings_scanned": len(strings),
        "longest_string": {"where": longest[0], "length": len(longest[1]), "start": longest[1][:60]},
        "strings_over_256_chars": over_256,
        "strings_with_invisible_characters": invisible,
        "invisible_characters_outside_vocabulary": invisible_outside,
        "patterns": patterns,
    }


def charsmap_facts(encoded):
    """The SentencePiece `Precompiled` normalizer stores its lookup table as base64:
    a 4-byte size, a trie of 32-bit integers, then the replacement strings."""
    blob = base64.b64decode(encoded, validate=True)
    trie_bytes = struct.unpack_from("<I", blob)[0]
    replacements = blob[4 + trie_bytes:]
    try:
        pieces = [p for p in replacements.decode("utf-8").split("\0") if p]
        text_ok = True
    except UnicodeDecodeError:
        pieces, text_ok = [], False
    return {
        "base64_chars": len(encoded),
        "decoded_bytes": len(blob),
        "trie_bytes": trie_bytes,
        "trie_is_whole_32bit_units": trie_bytes % 4 == 0 and 4 + trie_bytes <= len(blob),
        "replacement_bytes": len(replacements),
        "replacements_are_utf8_text": text_ok,
        "replacement_strings": len(pieces),
        "replacement_samples": pieces[:12],
        "byte_scan": bytescan.scan(blob),
    }


def tokenizer_facts(doc):
    components, regexes = [], []

    def collect(node, section):
        if isinstance(node, dict):
            if isinstance(node.get("type"), str):
                components.append({"section": section, "type": node["type"]})
            if "Regex" in node:
                regexes.append({"section": section, "regex": node["Regex"]})
            for value in node.values():
                collect(value, section)
        elif isinstance(node, list):
            for value in node:
                collect(value, section)

    for section in ("normalizer", "pre_tokenizer", "post_processor", "decoder"):
        collect(doc.get(section), section)
    model = doc["model"]
    vocab = model["vocab"]
    if isinstance(vocab, dict):
        tokens = [t for t, _ in sorted(vocab.items(), key=lambda item: item[1])]
    else:
        tokens = [entry[0] for entry in vocab]
    types = [c["type"] for c in components] + [model.get("type")]
    charsmaps = [value for _, value in find_keys(doc, {"precompiled_charsmap"})]
    step = max(len(tokens) // 12, 1)
    return {
        "model_type": model.get("type"),
        "vocabulary_size": len(tokens),
        "longest_token_chars": max(map(len, tokens)),
        "tokens_over_40_chars": sum(len(t) > 40 for t in tokens),
        "token_samples": tokens[step // 2::step][:12],
        "components": components,
        "unknown_component_types": sorted(set(types) - KNOWN_COMPONENTS),
        "regex_patterns": regexes,
        "special_tokens": [t["content"] for t in doc.get("added_tokens", [])],
        "truncation": doc.get("truncation"),
        "padding": doc.get("padding"),
        "precompiled_charsmap": charsmap_facts(charsmaps[0]) if charsmaps else None,
        "tokens": tokens,
    }


def vocabulary_facts(lines, sibling_tokens):
    return {
        "lines": len(lines),
        "unique_lines": len(set(lines)),
        "longest_line_chars": max(map(len, lines)),
        "line_samples": lines[len(lines) // 24::len(lines) // 12][:12],
        "identical_to_tokenizer_json": lines == sibling_tokens if sibling_tokens else None,
    }


def inspect(repo, name, path, tokens_by_repo):
    raw = path.read_bytes()
    text = raw.decode("utf-8")
    record = {"repo": repo, "path": name, "bytes": len(raw), "encoding": encoding_facts(raw),
              "content": text if len(raw) <= EMBED_LIMIT else None}
    if name.endswith(".json"):
        doc, duplicates, constants = parse_json(text)
        record.update({
            "kind": "tokenizer" if "model" in doc and "added_tokens" in doc else "config",
            "json": {"valid": True, "duplicate_keys": duplicates, "nonstandard_constants": constants,
                     "top_level_keys": list(doc)},
            "risky_keys": [p for p, _ in find_keys(doc, RISKY_KEYS)],
            "internal_keys": sorted({k for _, k in walk_keys(doc) if k.startswith("_")}),
            "class_references": dict(find_keys(doc, CLASS_KEYS)),
            "name_references": dict(find_keys(doc, NAME_KEYS)),
            "strings": scan_strings(list(walk(doc))),
        })
        if record["kind"] == "tokenizer":
            facts = tokenizer_facts(doc)
            tokens_by_repo[repo] = facts.pop("tokens")
            record["tokenizer"] = facts
    else:
        lines = text.split("\n")
        if lines[-1] == "":
            lines.pop()
        record.update({
            "kind": "vocabulary",
            "vocabulary": vocabulary_facts(lines, tokens_by_repo.get(repo)),
            "strings": scan_strings([(f"line {i + 1}", line) for i, line in enumerate(lines)],
                                    all_vocabulary=True),
        })
    return record


def main():
    todo = [e for e in common.entries() if not e[2].endswith(".safetensors")]
    todo.sort(key=lambda e: not e[2].endswith("tokenizer.json"))  # tokenizers first
    tokens_by_repo, records = {}, []
    for repo, _commit, name, path in todo:
        records.append(inspect(repo, name, path, tokens_by_repo))
        print(f"inspected {repo}/{name}")
    common.save("text.json", records)


if __name__ == "__main__":
    main()
