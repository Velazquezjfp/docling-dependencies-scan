# Runtime behaviour and network access

Do the files, or the libraries that load them, communicate with the outside?

| | |
|---|---|
| Date | 2026-12-05 |
| Stack tested | Docling 2.156.0, docling-core 2.109.0, docling-ibm-models 4.0.5, docling-graph 1.10.0, transformers 5.26.0, tokenizers 0.23.3, safetensors 0.8.0, torch 2.15.0 (CPU), huggingface_hub 2.6.0, LiteLLM 1.112.2 |
| Environment | Container from `python:3.12-slim`, 181 packages in a virtual environment (`evidence/runtime/freeze.txt`) |
| Test document | A six-page PDF (text, 6 tables, 1 figure), not included in the repository |
| Raw evidence | `evidence/runtime/`, summarised in `evidence/runtime.json` |

## Result

| Question | Answer | Evidence |
|---|---|---|
| Do the 15 files contact anything? | No | They are data. With them loaded and the network removed, the process made 0 network connection attempts. |
| Does the pipeline need the network once the files are local? | No | Conversion, table recognition and chunking all passed in a container without a network interface. |
| Do the libraries contact the outside on their own? | Yes: five ways in the pipeline's libraries, one in a scanner | Table "Outbound connections" below. Three were observed, three were read in the installed source. |
| Are the 15 files enough? | Yes, for the tested path | 13 of the 15 were opened. `docling-models/config.json` and `all-MiniLM-L6-v2/vocab.txt` were never opened. |
| Does loading start other programs? | Only `uname -p` | Python's own query for the processor type. Nothing else was executed. |

## How it was tested

`strace` recorded every `connect`, `execve` and `openat` system call of the Python process, its threads and its children. It sees native code too, which Python-level logging does not.

| Run | Network | Settings | Purpose |
|---|---|---|---|
| Isolated | No network interface (`--network none`) | Offline switches set | Proves the files and the pipeline need no network |
| Defaults | No network interface | No switches | Shows what the libraries try on their own |
| Hub | Network on | Empty cache, tokenizers requested by name | Shows what a gateway would be asked for |

Offline switches: `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `HF_HUB_DISABLE_TELEMETRY=1`, `DO_NOT_TRACK=1`, `LITELLM_LOCAL_MODEL_COST_MAP=True`.

All model and tokenizer files were passed as local folders (`artifacts_path` for Docling, a folder path for each tokenizer). OCR was off.

## Isolated and defaults runs

| Step | Isolated | Defaults |
|---|---|---|
| Docling: convert the PDF with the layout model and TableFormer (accurate) | Pass: 6 pages, 6 tables, 98 text items, 1 picture | Pass, same output |
| docling-graph: chunk with the all-MiniLM-L6-v2 tokenizer | Pass: 35 chunks | Pass: 35 chunks |
| Docling chunker with the multilingual-e5-large tokenizer | Pass: 21 chunks, largest 508 tokens | Pass, same output |
| Import LiteLLM, the LLM client of docling-graph | Pass | Pass, after 3 failed attempts to fetch a price list |

| Observation | Isolated | Defaults |
|---|---|---|
| Network connection attempts | 0 | 8, all name lookups to the container's resolver (`10.255.255.254:53`), all failed |
| What the lookups were for | - | `raw.githubusercontent.com`, requested by LiteLLM (named in its log) |
| Local socket attempts | 2 | 4 |
| Programs started | `python`, `uname` | `python`, `uname` |
| Catalogued files opened | 13 of 15 | 13 of 15 |
| System calls recorded | 15,433 | 15,448 |

The local socket attempts go to `/var/run/nscd/socket`, the name-service cache on the same machine. The socket does not exist in the container.

## Outbound connections the libraries make by default

| Who | Contacts | When | What leaves | How to stop or control it | Basis |
|---|---|---|---|---|---|
| docling-graph, through LiteLLM | The configured LLM endpoint | During entity extraction | **Document text**, chunk by chunk | Set `base_url` to an internal endpoint. This is the product's purpose, so it needs its own data-flow approval. | Read in source |
| huggingface_hub (used by Docling and transformers) | `huggingface.co` | When a model or tokenizer is requested by name instead of a local folder | Repository and file names | Pass local folders and set `HF_HUB_OFFLINE=1`, or route through the gateway | Observed (Hub run) |
| LiteLLM | `raw.githubusercontent.com` | At every import | A request for a price list | `LITELLM_LOCAL_MODEL_COST_MAP=True` | Observed (defaults run) |
| tiktoken | `openaipublic.blob.core.windows.net` | When docling-graph uses provider `openai` or the DocLang input format | A request for an encoding file | Avoid those two settings, or pre-fill `TIKTOKEN_CACHE_DIR` | Read in source, not executed |
| Docling OCR | `www.modelscope.cn` | First conversion with OCR on and no local OCR models. OCR is on by default; the engine chosen here would be RapidOCR, whose model list holds 291 addresses, all on that host. | Requests for OCR model files | `do_ocr=False` (as tested), or approve the OCR models and place them under `artifacts_path` | Read in source, not executed |
| ModelAudit (the scanner, not the pipeline) | PostHog analytics | During a scan | 30 usage events were queued | Run scanners without network; `PROMPTFOO_DISABLE_TELEMETRY=1` | Observed (blocked) |

Docling ships with `enable_remote_services=False` and `allow_external_plugins=False`. Both were left at their defaults.

## What the Hub is asked for when a tokenizer is loaded by name

| Repository | Downloaded | Asked for, not in the repository |
|---|---|---|
| `sentence-transformers/all-MiniLM-L6-v2` | `config.json`, `special_tokens_map.json`, `tokenizer.json`, `tokenizer_config.json`, `vocab.txt` | `added_tokens.json`, `chat_template.jinja` |
| `intfloat/multilingual-e5-large` | `config.json`, `special_tokens_map.json`, `tokenizer.json`, `tokenizer_config.json`, **`sentencepiece.bpe.model`** | `added_tokens.json`, `chat_template.jinja` |

- For MiniLM the downloads equal the five catalogued files.
- For e5 the loader also fetches `sentencepiece.bpe.model` (5,069,051 bytes, binary), which is not in the catalogue. The isolated run shows it is not needed: the tokenizer loaded from the four catalogued files.
- A gateway will receive these requests. A "not found" answer is one the loader already handles, as the two absent files show. How it reacts to a refusal of `sentencepiece.bpe.model` was not tested.

## How Docling asks for its models

Read in the installed source of Docling 2.156.0. This applies when no `artifacts_path` is given.

| Model | What Docling requests | Gateway rule it meets |
|---|---|---|
| Layout | The whole repository `docling-project/docling-layout-heron` at revision `main` | "Pinned commits only" and "listed files only" |
| TableFormer | The whole repository `docling-project/docling-models` at tag `v2.3.0` | "Listed files only": the snapshot includes the unused fast variant (145 MB) |
| OCR | RapidOCR models, on by default | Not in the catalogue, and not on Hugging Face |

- On 2026-12-05 `main` of the layout repository was the pinned commit `8f39ad3c`, and tag `v2.3.0` was the pinned commit `fc0f2d45`.
- With `artifacts_path` pointing at the reviewed files, Docling did not contact the Hub (isolated and defaults runs).

## Tokenizer that docling-graph requests, by LLM provider

Read in `docling_graph/llm_clients/config.py`, version 1.10.0.

| Provider | Tokenizer requested | In the catalogue |
|---|---|---|
| Default, `gemini`, `bedrock`, `vllm`, `ollama`, `lmstudio` | `sentence-transformers/all-MiniLM-L6-v2` | Yes |
| `watsonx` | `ibm-granite/granite-embedding-278m-multilingual` | No |
| `mistral` | `mistralai/Mistral-7B-Instruct-v0.2` | No |
| `openai`, or DocLang input format | tiktoken `cl100k_base`, fetched from an Azure storage host | No, and not on Hugging Face |

## Known vulnerabilities in the tested packages

| Check | Result |
|---|---|
| pip-audit 2.10.1 over the installed packages | 0 advisories for Docling, docling-graph, transformers, tokenizers, safetensors, huggingface_hub and LiteLLM. 9 advisories for the installer tools `pip` 25.0.1 and `setuptools` 78.1.0. |
| torch 2.15.0 and torchvision 0.29.2 (CPU builds, which pip-audit cannot look up) | 0 advisories in the OSV database |

Advisory records ever published in the OSV database, per package. One vulnerability can appear under more than one record.

| Package | Records ever | Affecting the tested version |
|---|---|---|
| safetensors, tokenizers, huggingface_hub, docling-ibm-models, tiktoken | 0 each | 0 |
| docling-graph | 2 | 0 |
| docling-core | 6 | 0 |
| docling | 35 | 0 |
| torch | 44 | 0 |
| transformers | 56 | 0 |
| litellm | 85 | 0 |

Past advisories that set version floors for this pipeline:

| Advisory | What | Floor |
|---|---|---|
| CVE-2026-4372 (GHSA-29pf-2h5f-8g72) | transformers before 5.3.0: a `config.json` with the key `_attn_implementation_internal` makes the loader download and run code, bypassing `trust_remote_code`. The key is absent from all reviewed files. | transformers 5.3.0 or later |
| MAL-2026-2144 | LiteLLM 1.82.7, 1.82.8 and 1.107.0 were malicious uploads to PyPI (credential stealer) | Never install these; pin versions with hashes |
| CVE-2026-24009, CVE-2026-44023, CVE-2026-44019 | docling-core: unsafe YAML loading, unsafe remote file names, unchecked image references | docling-core 2.74.1 or later |

## Limits

- One document and one code path were tested: PDF conversion with OCR off, table recognition, chunking. Other options load other code and may need other files.
- The LLM extraction step of docling-graph was not run. It needs an LLM endpoint, and its data flow is a separate decision.
- The versions are the newest on PyPI on the test date. A different set of versions needs a new run.
