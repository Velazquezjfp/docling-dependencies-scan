# sentence-transformers/all-MiniLM-L6-v2

Tokenizer only: default tokenizer for chunking.

| | |
|---|---|
| Publisher | Sentence Transformers (UKP Lab TU Darmstadt, maintained by Hugging Face) |
| Licence | Apache-2.0 |
| Pinned commit | `1110a243fdf4706b3f48f1d95db1a4f5529b4d41` |
| Source | https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/tree/1110a243fdf4706b3f48f1d95db1a4f5529b4d41 |
| Files fetched | 5 of 30 in the repository |
| Checked | 2026-12-05 15:13 UTC |

## Result

| Question | Answer | Basis |
|---|---|---|
| Is there executable code in the files? | No | 5 text files parsed strictly: 0 code, template, shell or URL patterns outside vocabulary entries. |
| Can a file make the loader fetch or run code? | No | 0 code-loading keys in 4 JSON files. Classes named in them ship inside the installed packages. |
| Do the files contact the outside? | No | Data files cannot open connections, and they contain 0 URLs. Loading them without a network made 0 connection attempts (report 05). |
| Unknown or hidden binary content? | None | All files are UTF-8 text. |
| Same bytes as the publisher's? | Yes | 5 of 5 files match the size and git blob id of the pinned commit. Hugging Face publishes no SHA-256 for files this small. |
| Malware scanners | Clean | Hugging Face Hub: safe for 4 of 5 files (queued for the rest). ClamAV 1.5.5: 0 detections. ModelAudit: 0 failed checks. |

## Files

| File | What it is | Bytes | Opened in the offline test | SHA-256 |
|---|---|---|---|---|
| `tokenizer.json` | Tokenizer: vocabulary and splitting rules | 466,247 | Yes | `be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037` |
| `vocab.txt` | Vocabulary, one entry per line | 231,508 | No | `07eced375cec144d27c900241f3e339478dec958f92fddbc551f295c992038a3` |
| `tokenizer_config.json` | Tokenizer settings | 350 | Yes | `acb92769e8195aabd29b7b2137a9e6d6e25c476a4f15aa4355c233426c61576b` |
| `special_tokens_map.json` | Names of the special tokens | 112 | Yes | `303df45a03609e4ead04bc3dc1536d0ab19b5358db685b6f3da123d05ec200e3` |
| `config.json` | Model settings | 612 | Yes | `953f9c0d463486b10a6871cc2fd59f223b2c70184f49815e7efbcab5d8908b41` |

## Integrity

Compared with what Hugging Face publishes for the pinned commit.

| File | Stored as | Size | Git blob id (SHA-1) | Published SHA-256 |
|---|---|---|---|---|
| `tokenizer.json` | Git | Match | Match | Not published |
| `vocab.txt` | Git | Match | Match | Not published |
| `tokenizer_config.json` | Git | Match | Match | Not published |
| `special_tokens_map.json` | Git | Match | Match | Not published |
| `config.json` | Git | Match | Match | Not published |

## Scanner results

| File | Hub: Protect AI | Hub: Antivirus | Hub: VirusTotal | Hub: JFrog | Local: ClamAV 1.5.5 | Local: ModelAudit |
|---|---|---|---|---|---|---|
| `tokenizer.json` | safe | safe | unscanned | unscanned | OK | No findings |
| `vocab.txt` | unscanned | safe | unscanned | unscanned | OK | No findings |
| `tokenizer_config.json` | safe | safe | unscanned | unscanned | OK | No findings |
| `special_tokens_map.json` | safe | safe | unscanned | unscanned | OK | No findings |
| `config.json` | safe | safe | unscanned | queued | OK | No findings |

- Hub columns are Hugging Face's own per-file results, read from its API. `unscanned` means that scanner does not handle the file type; `queued` means its result was pending.
- ClamAV ran with signature database 28202 and the size limit raised to 2000 MB, so the large files were really scanned.

## tokenizer.json

Tokenizer: vocabulary and splitting rules. 466,247 bytes. A tokenizer file selects and configures building blocks that the library already contains; it cannot add new behaviour.

| Check | Result |
|---|---|
| Plain UTF-8 text without NUL or control bytes | Yes |
| Strict JSON without duplicate keys | Yes |
| Keys that make a loader fetch or run code (`auto_map`, `chat_template`, `custom_pipelines`, `trust_remote_code`, `_attn_implementation_internal`) | None |
| Code, template, shell, URL, path or blob patterns outside vocabulary entries | None |
| Longest string | 25 characters |
| Tokenizer model | `WordPiece` with 30,522 vocabulary entries |
| Building blocks selected | `BertNormalizer`, `BertPreTokenizer`, `TemplateProcessing`, `WordPiece`: all implemented inside the `tokenizers` library |
| Regular expressions in the rules | None |
| Longest vocabulary entry | 18 characters; entries over 40 characters: 0 |
| Special tokens | `[PAD]`, `[UNK]`, `[CLS]`, `[SEP]`, `[MASK]` |

Sample vocabulary entries: `ب`, `maria`, `wound`, `theatrical`, `divide`, `tolerance`, `##gins`, `chairperson`, `##logies`, `##his`, `merritt`, `##ifolia`

## vocab.txt

Vocabulary, one entry per line. 231,508 bytes.

| Check | Result |
|---|---|
| Plain UTF-8 text without NUL or control bytes | Yes |
| Code, template, shell, URL, path or blob patterns outside vocabulary entries | None |
| Longest string | 18 characters |
| Lines | 30,522, all different |
| Same entries, same order as the vocabulary in `tokenizer.json` | Yes |

Sample lines: `ب`, `maria`, `wound`, `theatrical`, `divide`, `tolerance`, `##gins`, `chairperson`, `##logies`, `##his`, `merritt`, `##ifolia`

## tokenizer_config.json

Tokenizer settings. 350 bytes.

| Check | Result |
|---|---|
| Plain UTF-8 text without NUL or control bytes | Yes |
| Strict JSON without duplicate keys | Yes |
| Keys that make a loader fetch or run code (`auto_map`, `chat_template`, `custom_pipelines`, `trust_remote_code`, `_attn_implementation_internal`) | None |
| Code, template, shell, URL, path or blob patterns outside vocabulary entries | None |
| Longest string | 31 characters |
| Classes named | `BertTokenizer`: all shipped inside the installed Python packages |
| Name labels (`_name_or_path`) | `nreimers/MiniLM-L6-H384-uncased`: a label left by the publisher; the loader overwrites it and does not fetch it |

<details><summary>Full content of the file</summary>

```json
{"do_lower_case": true, "unk_token": "[UNK]", "sep_token": "[SEP]", "pad_token": "[PAD]", "cls_token": "[CLS]", "mask_token": "[MASK]", "tokenize_chinese_chars": true, "strip_accents": null, "name_or_path": "nreimers/MiniLM-L6-H384-uncased", "do_basic_tokenize": true, "never_split": null, "tokenizer_class": "BertTokenizer", "model_max_length": 512}
```

</details>

## special_tokens_map.json

Names of the special tokens. 112 bytes.

| Check | Result |
|---|---|
| Plain UTF-8 text without NUL or control bytes | Yes |
| Strict JSON without duplicate keys | Yes |
| Keys that make a loader fetch or run code (`auto_map`, `chat_template`, `custom_pipelines`, `trust_remote_code`, `_attn_implementation_internal`) | None |
| Code, template, shell, URL, path or blob patterns outside vocabulary entries | None |
| Longest string | 10 characters |

<details><summary>Full content of the file</summary>

```json
{"unk_token": "[UNK]", "sep_token": "[SEP]", "pad_token": "[PAD]", "cls_token": "[CLS]", "mask_token": "[MASK]"}
```

</details>

## config.json

Model settings. 612 bytes.

| Check | Result |
|---|---|
| Plain UTF-8 text without NUL or control bytes | Yes |
| Strict JSON without duplicate keys | Yes |
| Keys that make a loader fetch or run code (`auto_map`, `chat_template`, `custom_pipelines`, `trust_remote_code`, `_attn_implementation_internal`) | None |
| Code, template, shell, URL, path or blob patterns outside vocabulary entries | None |
| Longest string | 31 characters |
| Classes named | `BertModel`, `bert`: all shipped inside the installed Python packages |
| Name labels (`_name_or_path`) | `nreimers/MiniLM-L6-H384-uncased`: a label left by the publisher; the loader overwrites it and does not fetch it |

<details><summary>Full content of the file</summary>

```json
{
  "_name_or_path": "nreimers/MiniLM-L6-H384-uncased",
  "architectures": [
    "BertModel"
  ],
  "attention_probs_dropout_prob": 0.1,
  "gradient_checkpointing": false,
  "hidden_act": "gelu",
  "hidden_dropout_prob": 0.1,
  "hidden_size": 384,
  "initializer_range": 0.02,
  "intermediate_size": 1536,
  "layer_norm_eps": 1e-12,
  "max_position_embeddings": 512,
  "model_type": "bert",
  "num_attention_heads": 12,
  "num_hidden_layers": 6,
  "pad_token_id": 0,
  "position_embedding_type": "absolute",
  "transformers_version": "4.8.2",
  "type_vocab_size": 2,
  "use_cache": true,
  "vocab_size": 30522
}
```

</details>

## Files in the repository that were not fetched

25 of 30 files stay on the Hub.

| What | Files | Bytes | Examples |
|---|---|---|---|
| Pickle weights: can run code when loaded | 1 | 90,888,945 | `pytorch_model.bin` |
| Python script | 1 | 13,156 | `train_script.py` |
| ONNX weights (other runtime) | 9 | 498,755,902 | `onnx/model.onnx`, `onnx/model_O1.onnx`, `onnx/model_O2.onnx` ... |
| OpenVINO weights (other runtime) | 4 | 113,778,729 | `openvino/openvino_model.bin`, `openvino/openvino_model.xml`, `openvino/openvino_model_qint8_quantized.bin` ... |
| TensorFlow or Rust weights (other runtime) | 2 | 181,893,075 | `rust_model.ot`, `tf_model.h5` |
| Safetensors weights that are not needed | 1 | 90,868,376 | `model.safetensors` |
| Documentation, settings and metadata | 7 | 51,704 | `.gitattributes`, `1_Pooling/config.json`, `README.md` ... |
