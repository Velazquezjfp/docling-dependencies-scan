# intfloat/multilingual-e5-large

Tokenizer only: counts tokens so chunks fit the embedding model's limit.

| | |
|---|---|
| Publisher | Microsoft researchers (personal account intfloat) |
| Licence | MIT |
| Pinned commit | `3d7cfbdacd47fdda877c5cd8a79fbcc4f2a574f3` |
| Source | https://huggingface.co/intfloat/multilingual-e5-large/tree/3d7cfbdacd47fdda877c5cd8a79fbcc4f2a574f3 |
| Files fetched | 4 of 44 in the repository |
| Checked | 2026-12-05 15:13 UTC |

## Result

| Question | Answer | Basis |
|---|---|---|
| Is there executable code in the files? | No | 4 text files parsed strictly: 0 code, template, shell or URL patterns outside vocabulary entries. |
| Can a file make the loader fetch or run code? | No | 0 code-loading keys in 4 JSON files. Classes named in them ship inside the installed packages. |
| Do the files contact the outside? | No | Data files cannot open connections, and they contain 0 URLs. Loading them without a network made 0 connection attempts (report 05). |
| Unknown or hidden binary content? | None | One base64 table inside `tokenizer.json` (237,539 bytes): the normalizer's lookup table, decoded and checked. Everything else is UTF-8 text. |
| Same bytes as the publisher's? | Yes | 4 of 4 files match the size and git blob id of the pinned commit. SHA-256 matches for the 1 large file. |
| Malware scanners | Clean | Hugging Face Hub: safe for 4 of 4 files. ClamAV 1.5.5: 0 detections. ModelAudit: 0 failed checks. |

## Files

| File | What it is | Bytes | Opened in the offline test | SHA-256 |
|---|---|---|---|---|
| `tokenizer.json` | Tokenizer: vocabulary and splitting rules | 17,082,660 | Yes | `62c24cdc13d4c9952d63718d6c9fa4c287974249e16b7ade6d5a85e7bbb75626` |
| `tokenizer_config.json` | Tokenizer settings | 418 | Yes | `efb5c0d09722e5fe59a462cd2a9976ee216d55b037597d997cd3fe833216da15` |
| `special_tokens_map.json` | Names of the special tokens | 280 | Yes | `06e405a36dfe4b9604f484f6a1e619af1a7f7d09e34a8555eb0b77b66318067f` |
| `config.json` | Model settings | 690 | Yes | `e42d98d0c211928d788467aa951000391017f647c76ca8ce2ef6dd8d0c9ce5ca` |

## Integrity

Compared with what Hugging Face publishes for the pinned commit.

| File | Stored as | Size | Git blob id (SHA-1) | Published SHA-256 |
|---|---|---|---|---|
| `tokenizer.json` | Large file (LFS) | Match | Match | Match |
| `tokenizer_config.json` | Git | Match | Match | Not published |
| `special_tokens_map.json` | Git | Match | Match | Not published |
| `config.json` | Git | Match | Match | Not published |

## Scanner results

| File | Hub: Protect AI | Hub: Antivirus | Hub: VirusTotal | Hub: JFrog | Local: ClamAV 1.5.5 | Local: ModelAudit |
|---|---|---|---|---|---|---|
| `tokenizer.json` | safe | safe | safe | unscanned | OK | No findings |
| `tokenizer_config.json` | safe | safe | unscanned | unscanned | OK | No findings |
| `special_tokens_map.json` | safe | safe | unscanned | unscanned | OK | No findings |
| `config.json` | safe | safe | unscanned | unscanned | OK | No findings |

- Hub columns are Hugging Face's own per-file results, read from its API. `unscanned` means that scanner does not handle the file type; `queued` means its result was pending.
- ClamAV ran with signature database 28202 and the size limit raised to 2000 MB, so the large files were really scanned.

## tokenizer.json

Tokenizer: vocabulary and splitting rules. 17,082,660 bytes. A tokenizer file selects and configures building blocks that the library already contains; it cannot add new behaviour.

| Check | Result |
|---|---|
| Plain UTF-8 text without NUL or control bytes | Yes |
| Strict JSON without duplicate keys | Yes |
| Keys that make a loader fetch or run code (`auto_map`, `chat_template`, `custom_pipelines`, `trust_remote_code`, `_attn_implementation_internal`) | None |
| Code, template, shell, URL, path or blob patterns outside vocabulary entries | None |
| Longest string | 316,720 characters (`normalizer.precompiled_charsmap`) |
| Tokenizer model | `Unigram` with 250,002 vocabulary entries |
| Building blocks selected | `Precompiled`, `Sequence`, `WhitespaceSplit`, `Metaspace`, `TemplateProcessing`: all implemented inside the `tokenizers` library |
| Regular expressions in the rules | None |
| Longest vocabulary entry | 16 characters; entries over 40 characters: 0 |
| Special tokens | `<s>`, `<pad>`, `</s>`, `<unk>`, `<mask>` |
| Strings with invisible characters | 61, all vocabulary entries |

| Pattern | Hits | Examples | Assessment |
|---|---|---|---|
| Template syntax ({{ or {%) | 2 | `▁{{`, `{{` | Vocabulary entries (word pieces), not instructions |
| Base64-like blob (120+ chars) | 1 | `ALQCAACEAAAAAACAAQAAgMz8` | The normalizer's lookup table, decoded and checked below |

Sample vocabulary entries: `▁прави`, `של`, `▁specifik`, `するのは`, `▁कहना`, `▁zati`, `得多`, `▁Brü`, `▁tawaran`, `▁predmetov`, `▁Tillsammans`, `▁specyficzn`

### Embedded table: `normalizer.precompiled_charsmap`

The only non-text content in the file: 316,720 base64 characters, which decode to 237,539 bytes. It is SentencePiece's character-normalisation table (it maps, for example, full-width letters to plain ones). The library reads it as a lookup table.

| Part of the decoded table | Size | Check |
|---|---|---|
| Length field | 4 bytes | States the trie size: 177,152 bytes |
| Lookup trie | 177,152 bytes | 44,288 32-bit integers, no remainder: pass |
| Replacement text | 60,383 bytes | Valid UTF-8, 14,790 strings: pass |

Byte search of the decoded table: 0 executables or archives, 0 script or network keywords, 0 readable text runs of 16+ characters.

## tokenizer_config.json

Tokenizer settings. 418 bytes.

| Check | Result |
|---|---|
| Plain UTF-8 text without NUL or control bytes | Yes |
| Strict JSON without duplicate keys | Yes |
| Keys that make a loader fetch or run code (`auto_map`, `chat_template`, `custom_pipelines`, `trust_remote_code`, `_attn_implementation_internal`) | None |
| Code, template, shell, URL, path or blob patterns outside vocabulary entries | None |
| Longest string | 28 characters |
| Classes named | `XLMRobertaTokenizer`: all shipped inside the installed Python packages |
| `__type` marker | Value `AddedToken`: the only value the loader accepts; it builds a token entry, not an arbitrary class |

<details><summary>Full content of the file</summary>

```json
{
  "bos_token": "<s>",
  "clean_up_tokenization_spaces": true,
  "cls_token": "<s>",
  "eos_token": "</s>",
  "mask_token": {
    "__type": "AddedToken",
    "content": "<mask>",
    "lstrip": true,
    "normalized": true,
    "rstrip": false,
    "single_word": false
  },
  "model_max_length": 512,
  "pad_token": "<pad>",
  "sep_token": "</s>",
  "tokenizer_class": "XLMRobertaTokenizer",
  "unk_token": "<unk>"
}
```

</details>

## special_tokens_map.json

Names of the special tokens. 280 bytes.

| Check | Result |
|---|---|
| Plain UTF-8 text without NUL or control bytes | Yes |
| Strict JSON without duplicate keys | Yes |
| Keys that make a loader fetch or run code (`auto_map`, `chat_template`, `custom_pipelines`, `trust_remote_code`, `_attn_implementation_internal`) | None |
| Code, template, shell, URL, path or blob patterns outside vocabulary entries | None |
| Longest string | 11 characters |

<details><summary>Full content of the file</summary>

```json
{
  "bos_token": "<s>",
  "cls_token": "<s>",
  "eos_token": "</s>",
  "mask_token": {
    "content": "<mask>",
    "lstrip": true,
    "normalized": false,
    "rstrip": false,
    "single_word": false
  },
  "pad_token": "<pad>",
  "sep_token": "</s>",
  "unk_token": "<unk>"
}
```

</details>

## config.json

Model settings. 690 bytes.

| Check | Result |
|---|---|
| Plain UTF-8 text without NUL or control bytes | Yes |
| Strict JSON without duplicate keys | Yes |
| Keys that make a loader fetch or run code (`auto_map`, `chat_template`, `custom_pipelines`, `trust_remote_code`, `_attn_implementation_internal`) | None |
| Code, template, shell, URL, path or blob patterns outside vocabulary entries | None |
| Longest string | 28 characters |
| Classes named | `XLMRobertaModel`, `xlm-roberta`: all shipped inside the installed Python packages |
| Name labels (`_name_or_path`) | `tmp/`: a label left by the publisher; the loader overwrites it and does not fetch it |

<details><summary>Full content of the file</summary>

```json
{
  "_name_or_path": "tmp/",
  "architectures": [
    "XLMRobertaModel"
  ],
  "attention_probs_dropout_prob": 0.1,
  "bos_token_id": 0,
  "classifier_dropout": null,
  "eos_token_id": 2,
  "hidden_act": "gelu",
  "hidden_dropout_prob": 0.1,
  "hidden_size": 1024,
  "initializer_range": 0.02,
  "intermediate_size": 4096,
  "layer_norm_eps": 1e-05,
  "max_position_embeddings": 514,
  "model_type": "xlm-roberta",
  "num_attention_heads": 16,
  "num_hidden_layers": 24,
  "output_past": true,
  "pad_token_id": 1,
  "position_embedding_type": "absolute",
  "torch_dtype": "float32",
  "transformers_version": "4.29.0",
  "type_vocab_size": 1,
  "use_cache": true,
  "vocab_size": 250002
}
```

</details>

## Files in the repository that were not fetched

40 of 44 files stay on the Hub.

| What | Files | Bytes | Examples |
|---|---|---|---|
| Pickle weights: can run code when loaded | 1 | 2,239,689,649 | `pytorch_model.bin` |
| ONNX weights (other runtime) | 4 | 2,797,835,521 | `onnx/model.onnx`, `onnx/model.onnx_data`, `onnx/model_O4.onnx` ... |
| OpenVINO weights (other runtime) | 2 | 2,236,080,540 | `openvino/openvino_model.bin`, `openvino/openvino_model.xml` |
| Safetensors weights that are not needed | 1 | 2,239,611,368 | `model.safetensors` |
| SentencePiece vocabulary (binary) | 2 | 10,138,102 | `onnx/sentencepiece.bpe.model`, `sentencepiece.bpe.model` |
| Documentation, settings and metadata | 30 | 17,260,039 | `.eval_results/ArguAna.yaml`, `.eval_results/BrightAopsRetrieval.yaml`, `.eval_results/BrightBiologyLongRetrieval.yaml` ... |
