# Security review: Hugging Face files for the Docling pipeline

| | |
|---|---|
| Scope | 15 files from 4 repositories, 402,211,074 bytes, each fetched from a pinned commit |
| Date | 2026-12-05 |
| Tested with | Docling 2.156.0, docling-graph 1.10.0, transformers 5.26.0, tokenizers 0.23.3, safetensors 0.8.0, torch 2.15.0 (CPU), in a container |
| Detail | Reports 01 to 04, one per repository. Report 05 for runtime and network. |

## Verdict

The 15 files are passive data. They hold no executable code, no setting that makes a loader fetch or run code, and no foreign content that any check found. They are byte-identical to the publisher's copies, and no scanner reported a detection. With the network removed, the pipeline runs on them and makes no connection attempt.

The risk is not in these files. It is in the Python packages that load them and in a few of their default settings: findings 1 to 6.

## The three questions

| Question | Answer | Evidence |
|---|---|---|
| Do the models or the libraries communicate with the outside? | The files: no. The libraries: yes, in five identified ways, each with a switch. One scanner does too. | Network removed: pipeline passes with 0 connection attempts. Without the switches, LiteLLM tried to reach GitHub. Report 05. |
| Is there executable code inside the JSON or text files? | No | 13 text files parsed strictly: valid UTF-8 and JSON, 0 code-loading keys, 0 code, template, shell or URL patterns outside vocabulary entries. Reports 01 to 04 quote the small files in full. |
| Is there unknown binary content, or a known vulnerability? | No unknown content. No known vulnerability in the files or in the tested package versions. | Weight files: every byte accounted for, 0 executables or archives. One base64 table in a tokenizer, decoded and identified. Package audit in report 05. |

## What was checked

| Check | Tool | Result |
|---|---|---|
| Download of listed files only, from pinned commits | `tools/fetch.sh` (curl) | 15 files |
| Same bytes as the publisher's | Own script against the Hub API | 15 of 15 match size and git blob id. 3 of 3 published SHA-256 values match. |
| Hugging Face's own scanners | Hub API | 14 files safe, 1 with a pending result, 0 detections |
| Antivirus | ClamAV 1.5.5, 3,628,216 signatures | 0 detections in 15 files, size limit raised |
| Model-file scanner | ModelAudit 0.2.59 | 65 of 65 checks passed. 1 note on a dataset licence. |
| Structure of the 2 weight files | Own parser | 16 of 16 checks passed, 0 unexplained bytes |
| Content of the 2 weight files | Own byte search | 96,069,328 decimal numbers, all finite. 0 executables, archives or script keywords, also in the low bytes of the numbers. |
| Content of the 13 text files | Own parser | 0 code-loading keys, 0 suspicious patterns outside vocabulary entries |
| Behaviour when loaded | Container without network, `strace` | Pipeline passes. 0 network connection attempts. 1 helper program (`uname`). |
| Vulnerabilities in the packages | pip-audit 2.10.1, OSV database | 0 in the pipeline packages. 9 in `pip` and `setuptools`. |

## Files

| File | Bytes | What it is | Opened in the test | Note |
|---|---|---|---|---|
| **docling-layout-heron** (report 01) | | | | |
| `model.safetensors` | 171,658,996 | Weights: 42,890,021 numbers | Yes | |
| `config.json` | 3,268 | Model settings | Yes | |
| `preprocessor_config.json` | 444 | Image preparation settings | Yes | |
| **docling-models** (report 02) | | | | |
| `tableformer_accurate.safetensors` | 212,758,388 | Weights: 53,179,374 numbers | Yes | |
| `tm_config.json` | 7,060 | Settings and output vocabulary | Yes | |
| `config.json` | 41 | One label | **No** | Not needed |
| **multilingual-e5-large** (report 03) | | | | |
| `tokenizer.json` | 17,082,660 | Vocabulary and splitting rules | Yes | Holds one base64 lookup table, checked |
| `tokenizer_config.json` | 418 | Tokenizer settings | Yes | |
| `special_tokens_map.json` | 280 | Names of special tokens | Yes | |
| `config.json` | 690 | Model settings | Yes | |
| **all-MiniLM-L6-v2** (report 04) | | | | |
| `tokenizer.json` | 466,247 | Vocabulary and splitting rules | Yes | |
| `vocab.txt` | 231,508 | Same vocabulary, one entry per line | **No** | Not needed |
| `tokenizer_config.json` | 350 | Tokenizer settings | Yes | |
| `special_tokens_map.json` | 112 | Names of special tokens | Yes | |
| `config.json` | 612 | Model settings | Yes | One Hub scanner result was pending |

## Findings

Ordered by weight. None is a defect of the 15 files.
"Gateway" means any proxy or mirror that controls downloads from the Hub.

| # | Finding | Evidence | Action |
|---|---|---|---|
| 1 | docling-graph sends document text to an LLM endpoint. That is its purpose. | Source of docling-graph 1.10.0 | Point it at an internal endpoint. Approve this data flow separately from the files. |
| 2 | The LLM client LiteLLM had three malicious releases on PyPI in 2026: 1.82.7, 1.82.8, 1.107.0. | OSV record MAL-2026-2144 | Give Python packages the same control as models: internal mirror, exact versions with hashes. |
| 3 | LiteLLM contacts `raw.githubusercontent.com` at every import. | Observed in the defaults run | Set `LITELLM_LOCAL_MODEL_COST_MAP=True`. Block outbound traffic from the pipeline host. |
| 4 | Docling's OCR is on by default. The engine it would select here, RapidOCR, lists its models on `www.modelscope.cn`. | Docling defaults; model list of RapidOCR 3.10.0 (291 addresses, all on that host) | Keep `do_ocr=False` as tested, or approve OCR models explicitly and store them locally. |
| 5 | The tokenizer that docling-graph requests depends on the LLM provider. `watsonx` and `mistral` need tokenizers that are not in the catalogue. `openai` and the DocLang format fetch one from an Azure storage host. | Source of docling-graph 1.10.0 | Decide the provider first, then complete the catalogue. |
| 6 | A JSON file is not safe because of its extension. Before version 5.3.0, transformers downloaded and ran code from a repository named by one key in `config.json`. | CVE-2026-4372. The key is absent from all reviewed files. | Gateway: check the keys of JSON files, not only the extension. Require transformers 5.3.0 or later. |
| 7 | Docling asks the Hub for whole repositories, at `main` for the layout model and at a tag for TableFormer. | Source of Docling 2.156.0 | Store the reviewed files locally and pass `artifacts_path`, as tested. Otherwise the gateway must map these requests to the pinned commit and file list. |
| 8 | Loaders ask for files outside the catalogue: `sentencepiece.bpe.model`, `added_tokens.json`, `chat_template.jinja`. | Observed in the Hub run | Gateway answers "not found" for unlisted files. None is needed. |
| 9 | Hugging Face publishes a SHA-256 for only 3 of the 15 files. The other 12 have a git blob id (SHA-1). | Hub API | Verify the git blob id. Record your own SHA-256 at approval; reports 01 to 04 list them. |
| 10 | ClamAV with default settings does not scan the two weight files and still reports them as OK. | `evidence/clamav.log`, run 1: 26.99 MiB scanned of 383.58 MiB | Raise `--max-filesize` and `--max-scansize`, and set `--alert-exceeds-max=yes`. |
| 11 | The scanner ModelAudit sends usage analytics. | 30 events queued, blocked by the missing network | Run scanners in quarantine without network. Set `PROMPTFOO_DISABLE_TELEMETRY=1`. |
| 12 | Two catalogued files are never opened. | `strace` file log | Remove `docling-models/config.json` and `all-MiniLM-L6-v2/vocab.txt` from the catalogue, or keep them knowingly. |
| 13 | One Hub scanner result was pending at the time of the check. | Hub API: JFrog `queued` for `all-MiniLM-L6-v2/config.json` | Gateway: release a file only when no scanner result is pending. |

## What this review cannot show

- **A hidden payload that is encrypted or spread thinly across the weights.** It would look like ordinary numbers to every scanner. It would also be inert: no part of the loading path treats weights as instructions.
- **A model trained to give wrong answers on chosen inputs.** Scanning cannot find that. The effect is bounded: these models output boxes, labels and table cells, and take no actions.
- **A compromise of the publisher before the pinned commit.** The pin fixes the content from that commit onward. Trust in the publisher still rests on the publisher.
- **Other code paths.** One document and one configuration were run, with OCR off and without the LLM step.
- **Other versions.** The stack is the newest on PyPI on the test date.

## References

- Safetensors security audit by Trail of Bits, 2023: https://huggingface.co/blog/safetensors-security-audit
- CVE-2026-4372, transformers: https://osv.dev/GHSA-29pf-2h5f-8g72
- MAL-2026-2144, LiteLLM: https://osv.dev/vulnerability/MAL-2026-2144
- Hugging Face Hub, third-party scanners: https://huggingface.co/docs/hub/en/security-protectai and https://huggingface.co/docs/hub/en/security-jfrog
- How to reproduce every result: `README.md` in this folder's parent.
