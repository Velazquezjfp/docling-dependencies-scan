# docling-project/docling-layout-heron

Layout detection: finds text, table, picture, formula and heading regions on a page.

| | |
|---|---|
| Publisher | Docling project (IBM Research, LF AI & Data) |
| Licence | Apache-2.0 |
| Pinned commit | `8f39ad3c0b4c58e9c2d2c84a38465abf757272d8` |
| Source | https://huggingface.co/docling-project/docling-layout-heron/tree/8f39ad3c0b4c58e9c2d2c84a38465abf757272d8 |
| Files fetched | 3 of 6 in the repository |
| Checked | 2026-12-05 15:13 UTC |

## Result

| Question | Answer | Basis |
|---|---|---|
| Is there executable code in the files? | No | 2 text files parsed strictly: 0 code, template, shell or URL patterns outside vocabulary entries. 1 weight file: numbers only, 0 failed structure checks. |
| Can a file make the loader fetch or run code? | No | 0 code-loading keys in 2 JSON files. Classes named in them ship inside the installed packages. |
| Do the files contact the outside? | No | Data files cannot open connections, and they contain 0 URLs. Loading them without a network made 0 connection attempts (report 05). |
| Unknown or hidden binary content? | None found | Every byte of the weight file is accounted for. 0 executables, archives or script keywords in the numbers or their low bytes. |
| Same bytes as the publisher's? | Yes | 3 of 3 files match the size and git blob id of the pinned commit. SHA-256 matches for the 1 large file. |
| Malware scanners | Clean | Hugging Face Hub: safe for 3 of 3 files. ClamAV 1.5.5: 0 detections. ModelAudit: 0 failed checks. |

## Files

| File | What it is | Bytes | Opened in the offline test | SHA-256 |
|---|---|---|---|---|
| `model.safetensors` | Model weights: arrays of numbers | 171,658,996 | Yes | `00333a43451945aaf89db8ca9c0a17e75d1537c17db60fdb91aa95f4c7929e0c` |
| `config.json` | Model settings | 3,268 | Yes | `fdea30805ce2f5666b147fca941dcdd27ad468e27d6ed21902207d3da056a97d` |
| `preprocessor_config.json` | Image preparation settings | 444 | Yes | `cd38cd59999e7a95d68e487fbe5132df3d4e5c32a0836add57e6126ba0c4eaf1` |

## Integrity

Compared with what Hugging Face publishes for the pinned commit.

| File | Stored as | Size | Git blob id (SHA-1) | Published SHA-256 |
|---|---|---|---|---|
| `model.safetensors` | Large file (LFS) | Match | Match | Match |
| `config.json` | Git | Match | Match | Not published |
| `preprocessor_config.json` | Git | Match | Match | Not published |

## Scanner results

| File | Hub: Protect AI | Hub: Antivirus | Hub: VirusTotal | Hub: JFrog | Local: ClamAV 1.5.5 | Local: ModelAudit |
|---|---|---|---|---|---|---|
| `model.safetensors` | safe | safe | safe | safe | OK | No findings |
| `config.json` | safe | safe | unscanned | unscanned | OK | No findings |
| `preprocessor_config.json` | safe | safe | unscanned | unscanned | OK | No findings |

- Hub columns are Hugging Face's own per-file results, read from its API. `unscanned` means that scanner does not handle the file type; `queued` means its result was pending.
- ClamAV ran with signature database 28202 and the size limit raised to 2000 MB, so the large files were really scanned.

## model.safetensors

Model weights. 770 named arrays holding 42,890,021 numbers. The file has three parts and nothing else.

![Byte layout](figures/docling-layout-heron-layout.svg)

### Structure checks: 8 of 8 passed

| Check | Result | Detail |
|---|---|---|
| Index length field is plausible | Pass | 98,736 bytes |
| Index is one UTF-8 JSON object | Pass | 1 trailing space(s) as padding |
| Index has no duplicate names | Pass | 0 duplicates |
| Free-text metadata holds only text | Pass | `{"format": "pt"}` |
| Every array has a known numeric type | Pass | I64: 42, F32: 728 |
| Every array's byte length equals its shape times its type size | Pass | 770 of 770 arrays |
| Arrays are back to back: start at 0, no gaps, no overlaps | Pass | 770 arrays |
| Arrays end exactly at the end of the file | Pass | 0 unexplained bytes |

The index lists every array by name, type, shape and position. The full list is in `evidence/tensors-docling-project--docling-layout-heron.csv`.

### What the numbers are

![Numbers stored per component](figures/docling-layout-heron-components.svg)

| Kind of array | Arrays | Numbers | Smallest | Largest | Meaning |
|---|---|---|---|---|---|
| `weight` | 313 | 42,746,720 | -4.76 | 6.92 | Learned multipliers of a layer |
| `bias` | 215 | 68,435 | -8.71 | 6.21 | Learned offsets of a layer |
| `running_mean` | 97 | 37,376 | -56.24 | 51.49 | Averages recorded during training (batch normalisation) |
| `running_var` | 97 | 37,376 | 0.00 | 6,162.54 | Variances recorded during training (batch normalisation) |
| `n_points_scale` | 6 | 72 | 0.25 | 0.25 | Constants used by the attention layers |
| `num_batches_tracked` | 42 | 42 | 0 | 0 | Training-step counters (whole numbers) |

- All 42,889,979 decimal numbers are finite: 0 NaN or infinite values.
- 99.5% lie between -0.25 and +0.25, and 99.95% between -1 and +1. The bell shape around zero is typical of trained weights.

![Distribution of the stored numbers](figures/docling-layout-heron-distribution.svg)

### The first layer drawn as a picture

`model.backbone.model.embedder.embedder.0.convolution.weight` holds 32 filters of 3x3x3 numbers. Each tile is one filter: its three input channels are drawn as red, green and blue, and mid-grey is zero.

![First-layer filters](figures/docling-layout-heron-filters.svg)

### Search for foreign content

| Searched | Bytes | Executables or archives confirmed | Script or network keywords | Readable text runs of 16+ characters |
|---|---|---|---|---|
| All bytes of the numeric data | 171,560,252 | 0 (of 1,132 coincidental matches checked) | 0 | 40 (longest 20 characters) |
| Low 3 bytes of every number | 128,670,189 | 0 (of 1,667 coincidental matches checked) | 0 | 7 (longest 17 characters) |
| Low 2 bytes of every number | 85,780,126 | 0 (of 1,307 coincidental matches checked) | 0 | 3 (longest 17 characters) |

- Signatures searched: Linux and Windows executables, ZIP, gzip, PDF, 7z, RAR, xz. A candidate counts as confirmed only if a valid file header follows it.
- Keywords searched: URLs, `import`, `eval(`, `exec(`, `subprocess`, `socket`, shell paths, Windows API names, pickle markers.
- The low-byte searches look for a payload hidden in the less significant bytes of each number.
- The readable runs are coincidences of the number encoding, with no words. Examples:

```
H>$Ci>T=}>naH>|1@>O6
:<aW5<VQj<S1:<F)*<F
$OmMQN'~J65o{(3/9
~zk07DI5*VAF7BA*8
AQ].O=;%5K;*nW8pY
]<"))*( e?2`+;${
```

- Entropy per byte position of each number: 8.00, 8.00, 7.97, 3.03 bits. The low bytes are noise-like and the top byte (sign and magnitude) is concentrated, as expected for 32-bit floats.

### Limits

- A payload that is encrypted or spread thinly across the numbers looks like ordinary weights. No scanner can exclude it. It stays inert: the loader copies the numbers into memory and never interprets them as instructions.
- These checks say nothing about how well the model performs. That is tested functionally (report 05).

## config.json

Model settings. 3,268 bytes.

| Check | Result |
|---|---|
| Plain UTF-8 text without NUL or control bytes | Yes |
| Strict JSON without duplicate keys | Yes |
| Keys that make a loader fetch or run code (`auto_map`, `chat_template`, `custom_pipelines`, `trust_remote_code`, `_attn_implementation_internal`) | None |
| Code, template, shell, URL, path or blob patterns outside vocabulary entries | None |
| Longest string | 31 characters |
| Classes named | `RTDetrV2ForObjectDetection`, `rt_detr_resnet`, `rt_detr_v2`: all shipped inside the installed Python packages |

<details><summary>Full content of the file</summary>

```json
{
  "activation_dropout": 0.0,
  "activation_function": "silu",
  "anchor_image_size": null,
  "architectures": [
    "RTDetrV2ForObjectDetection"
  ],
  "attention_dropout": 0.0,
  "auxiliary_loss": true,
  "backbone": null,
  "backbone_config": {
    "depths": [
      3,
      4,
      6,
      3
    ],
    "downsample_in_bottleneck": false,
    "downsample_in_first_stage": false,
    "embedding_size": 64,
    "hidden_act": "relu",
    "hidden_sizes": [
      256,
      512,
      1024,
      2048
    ],
    "layer_type": "bottleneck",
    "model_type": "rt_detr_resnet",
    "num_channels": 3,
    "out_features": [
      "stage2",
      "stage3",
      "stage4"
    ],
    "out_indices": [
      2,
      3,
      4
    ],
    "stage_names": [
      "stem",
      "stage1",
      "stage2",
      "stage3",
      "stage4"
    ]
  },
  "backbone_kwargs": null,
  "batch_norm_eps": 1e-05,
  "box_noise_scale": 1.0,
  "d_model": 256,
  "decoder_activation_function": "relu",
  "decoder_attention_heads": 8,
  "decoder_ffn_dim": 1024,
  "decoder_in_channels": [
    256,
    256,
    256
  ],
  "decoder_layers": 6,
  "decoder_method": "default",
  "decoder_n_levels": 3,
  "decoder_n_points": 4,
  "decoder_offset_scale": 0.5,
  "dropout": 0.0,
  "encode_proj_layers": [
    2
  ],
  "encoder_activation_function": "gelu",
  "encoder_attention_heads": 8,
  "encoder_ffn_dim": 1024,
  "encoder_hidden_dim": 256,
  "encoder_in_channels": [
    512,
    1024,
    2048
  ],
  "encoder_layers": 1,
  "eos_coefficient": 0.0001,
  "eval_size": null,
  "feat_strides": [
    8,
    16,
    32
  ],
  "focal_loss_alpha": 0.75,
  "focal_loss_gamma": 2.0,
  "freeze_backbone_batch_norms": true,
  "hidden_expansion": 1.0,
  "id2label": {
    "0": "caption",
    "1": "footnote",
    "2": "formula",
    "3": "list_item",
    "4": "page_footer",
    "5": "page_header",
    "6": "picture",
    "7": "section_header",
    "8": "table",
    "9": "text",
    "10": "title",
    "11": "document_index",
    "12": "code",
    "13": "checkbox_selected",
    "14": "checkbox_unselected",
    "15": "form",
    "16": "key_value_region"
  },
  "initializer_bias_prior_prob": null,
  "initializer_range": 0.01,
  "is_encoder_decoder": true,
  "label2id": {
    "caption": 0,
    "checkbox_selected": 13,
    "checkbox_unselected": 14,
    "code": 12,
    "document_index": 11,
    "footnote": 1,
    "form": 15,
    "formula": 2,
    "key_value_region": 16,
    "list_item": 3,
    "page_footer": 4,
    "page_header": 5,
    "picture": 6,
    "section_header": 7,
    "table": 8,
    "text": 9,
    "title": 10
  },
  "label_noise_ratio": 0.5,
  "layer_norm_eps": 1e-05,
  "learn_initial_query": false,
  "matcher_alpha": 0.25,
  "matcher_bbox_cost": 5.0,
  "matcher_class_cost": 2.0,
  "matcher_gamma": 2.0,
  "matcher_giou_cost": 2.0,
  "model_type": "rt_detr_v2",
  "normalize_before": false,
  "num_denoising": 100,
  "num_feature_levels": 3,
  "num_queries": 300,
  "positional_encoding_temperature": 10000,
  "torch_dtype": "float32",
  "transformers_version": "4.53.0.dev0",
  "use_focal_loss": true,
  "use_pretrained_backbone": false,
  "use_timm_backbone": false,
  "weight_loss_bbox": 5.0,
  "weight_loss_giou": 2.0,
  "weight_loss_vfl": 1.0,
  "with_box_refine": true
}
```

</details>

## preprocessor_config.json

Image preparation settings. 444 bytes.

| Check | Result |
|---|---|
| Plain UTF-8 text without NUL or control bytes | Yes |
| Strict JSON without duplicate keys | Yes |
| Keys that make a loader fetch or run code (`auto_map`, `chat_template`, `custom_pipelines`, `trust_remote_code`, `_attn_implementation_internal`) | None |
| Code, template, shell, URL, path or blob patterns outside vocabulary entries | None |
| Longest string | 22 characters |
| Classes named | `RTDetrImageProcessor`: all shipped inside the installed Python packages |

<details><summary>Full content of the file</summary>

```json
{
  "do_convert_annotations": true,
  "do_normalize": false,
  "do_pad": false,
  "do_rescale": true,
  "do_resize": true,
  "format": "coco_detection",
  "image_mean": [
    0.485,
    0.456,
    0.406
  ],
  "image_processor_type": "RTDetrImageProcessor",
  "image_std": [
    0.229,
    0.224,
    0.225
  ],
  "pad_size": null,
  "resample": 2,
  "rescale_factor": 0.00392156862745098,
  "size": {
    "height": 640,
    "width": 640
  }
}
```

</details>

## Files in the repository that were not fetched

3 of 6 files stay on the Hub.

| What | Files | Bytes | Examples |
|---|---|---|---|
| Documentation, settings and metadata | 3 | 101,663 | `.gitattributes`, `README.md`, `docling_heron_400.png` |
