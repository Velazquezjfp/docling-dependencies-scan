# docling-project/docling-models

TableFormer (accurate): recognises rows, columns and cells of a table.

| | |
|---|---|
| Publisher | Docling project (IBM Research, LF AI & Data) |
| Licence | CDLA-Permissive-2.0 |
| Pinned commit | `fc0f2d45e2218ea24bce5045f58a389aed16dc23` |
| Source | https://huggingface.co/docling-project/docling-models/tree/fc0f2d45e2218ea24bce5045f58a389aed16dc23 |
| Files fetched | 3 of 8 in the repository |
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
| `model_artifacts/tableformer/accurate/tableformer_accurate.safetensors` | Model weights: arrays of numbers | 212,758,388 | Yes | `2a7d6c924b3cd12fb99a09280ca9c33a89c5d60b93253617d2e088c1a40374d9` |
| `model_artifacts/tableformer/accurate/tm_config.json` | TableFormer settings and output vocabulary | 7,060 | Yes | `984e122ceb8ccf84d84c9d2882f6f2302a44b4f1e577babd6289892c36f3cffd` |
| `config.json` | Model settings | 41 | No | `9c34024dc28ff47b75818f415e769809798c29bf9bde6f2ccc63a4acb62396d9` |

## Integrity

Compared with what Hugging Face publishes for the pinned commit.

| File | Stored as | Size | Git blob id (SHA-1) | Published SHA-256 |
|---|---|---|---|---|
| `tableformer_accurate.safetensors` | Large file (LFS) | Match | Match | Match |
| `tm_config.json` | Git | Match | Match | Not published |
| `config.json` | Git | Match | Match | Not published |

## Scanner results

| File | Hub: Protect AI | Hub: Antivirus | Hub: VirusTotal | Hub: JFrog | Local: ClamAV 1.5.5 | Local: ModelAudit |
|---|---|---|---|---|---|---|
| `tableformer_accurate.safetensors` | safe | safe | safe | safe | OK | No findings |
| `tm_config.json` | safe | safe | unscanned | unscanned | OK | Note on licence |
| `config.json` | safe | safe | unscanned | unscanned | OK | No findings |

- Hub columns are Hugging Face's own per-file results, read from its API. `unscanned` means that scanner does not handle the file type; `queued` means its result was pending.
- ClamAV ran with signature database 28202 and the size limit raised to 2000 MB, so the large files were really scanned.
- ModelAudit note on `tm_config.json`: Datasets with unspecified licenses detected (1 file). Verify data usage rights.

## tableformer_accurate.safetensors

Model weights. 354 named arrays holding 53,179,374 numbers. The file has three parts and nothing else.

![Byte layout](figures/docling-models-layout.svg)

### Structure checks: 8 of 8 passed

| Check | Result | Detail |
|---|---|---|
| Index length field is plausible | Pass | 40,784 bytes |
| Index is one UTF-8 JSON object | Pass | 1 trailing space(s) as padding |
| Index has no duplicate names | Pass | 0 duplicates |
| Free-text metadata holds only text | Pass | `{}` |
| Every array has a known numeric type | Pass | I64: 25, F32: 329 |
| Every array's byte length equals its shape times its type size | Pass | 354 of 354 arrays |
| Arrays are back to back: start at 0, no gaps, no overlaps | Pass | 354 arrays |
| Arrays end exactly at the end of the file | Pass | 0 unexplained bytes |

The index lists every array by name, type, shape and position. The full list is in `evidence/tensors-docling-project--docling-models.csv`.

### What the numbers are

![Numbers stored per component](figures/docling-models-components.svg)

| Kind of array | Arrays | Numbers | Smallest | Largest | Meaning |
|---|---|---|---|---|---|
| `weight` | 134 | 38,403,456 | -10.13 | 8.48 | Learned multipliers of a layer |
| `in_proj_weight` | 18 | 14,155,776 | -1.56 | 1.46 | Learned multipliers of an attention layer |
| `pe` | 1 | 524,288 | -1.00 | 1.00 | Position table: fixed sine and cosine values |
| `bias` | 108 | 53,461 | -8.19 | 2.82 | Learned offsets of a layer |
| `in_proj_bias` | 18 | 27,648 | -1.14 | 0.80 | Learned offsets of an attention layer |
| `running_mean` | 25 | 7,360 | -46.94 | 33.59 | Averages recorded during training (batch normalisation) |
| `running_var` | 25 | 7,360 | 0.49 | 9,383.32 | Variances recorded during training (batch normalisation) |
| `num_batches_tracked` | 25 | 25 | 1113206 | 2266470 | Training-step counters (whole numbers) |

- All 53,179,349 decimal numbers are finite: 0 NaN or infinite values.
- 96.4% lie between -0.25 and +0.25, and 99.96% between -1 and +1. The bell shape around zero is typical of trained weights.

![Distribution of the stored numbers](figures/docling-models-distribution.svg)

### The first layer drawn as a picture

`_encoder._resnet.0.weight` holds 64 filters of 7x7x3 numbers. Each tile is one filter: its three input channels are drawn as red, green and blue, and mid-grey is zero.

![First-layer filters](figures/docling-models-filters.svg)

### Search for foreign content

| Searched | Bytes | Executables or archives confirmed | Script or network keywords | Readable text runs of 16+ characters |
|---|---|---|---|---|
| All bytes of the numeric data | 212,717,596 | 0 (of 1,494 coincidental matches checked) | 0 | 60 (longest 22 characters) |
| Low 3 bytes of every number | 159,538,197 | 0 (of 2,251 coincidental matches checked) | 0 | 17 (longest 18 characters) |
| Low 2 bytes of every number | 106,358,798 | 0 (of 1,607 coincidental matches checked) | 0 | 8 (longest 18 characters) |

- Signatures searched: Linux and Windows executables, ZIP, gzip, PDF, 7z, RAR, xz. A candidate counts as confirmed only if a valid file header follows it.
- Keywords searched: URLs, `import`, `eval(`, `exec(`, `subprocess`, `socket`, shell paths, Windows API names, pickle markers.
- The low-byte searches look for a payload hidden in the less significant bytes of each number.
- The readable runs are coincidences of the number encoding, with no words. Examples:

```
{?~m/> 7|?[I)><z|?B[#>
{?ji/>M7|?fE)>gz|?sW#>
@Go3q|uMLPOBT"'G)L
@+Od\NE];:WhE7i3&R
9CU?I=ey~6!=GEl[j7
R[@KlqEZqwsJ2ogE{
```

- Entropy per byte position of each number: 8.00, 8.00, 7.97, 2.86 bits. The low bytes are noise-like and the top byte (sign and magnitude) is concentrated, as expected for 32-bit floats.

### Limits

- A payload that is encrypted or spread thinly across the numbers looks like ordinary weights. No scanner can exclude it. It stays inert: the loader copies the numbers into memory and never interprets them as instructions.
- These checks say nothing about how well the model performs. That is tested functionally (report 05).

## tm_config.json

TableFormer settings and output vocabulary. 7,060 bytes.

| Check | Result |
|---|---|
| Plain UTF-8 text without NUL or control bytes | Yes |
| Strict JSON without duplicate keys | Yes |
| Keys that make a loader fetch or run code (`auto_map`, `chat_template`, `custom_pipelines`, `trust_remote_code`, `_attn_implementation_internal`) | None |
| Code, template, shell, URL, path or blob patterns outside vocabulary entries | None |
| Longest string | 32 characters |
| Strings with invisible characters | 4, all vocabulary entries (for example zero-width space) |

<details><summary>Full content of the file</summary>

```json
{
  "dataset": {
    "type": "PTN_prepared",
    "name": "PubTabNet_300_100_512",
    "raw_data_dir": "./tests/test_data/ccs_api/model/",
    "load_cells": true,
    "bbox_format": "5plet",
    "resized_image": 448,
    "keep_AR": false,
    "up_scaling_enabled": true,
    "down_scaling_enabled": true,
    "padding_mode": "null",
    "padding_color": [
      0,
      0,
      0
    ],
    "image_normalization": {
      "state": true,
      "mean": [
        0.94247851,
        0.94254675,
        0.94292611
      ],
      "std": [
        0.17910956,
        0.17940403,
        0.17931663
      ]
    },
    "color_jitter": true,
    "rand_crop": true,
    "rand_pad": true,
    "image_grayscale": false
  },
  "model": {
    "type": "TableModel04_rs",
    "name": "14_128_256_4_true",
    "backbone": "resnet18",
    "enc_image_size": 28,
    "tag_embed_dim": 16,
    "hidden_dim": 512,
    "tag_decoder_dim": 512,
    "bbox_embed_dim": 256,
    "tag_attention_dim": 256,
    "bbox_attention_dim": 512,
    "enc_layers": 6,
    "dec_layers": 6,
    "nheads": 8,
    "dropout": 0.1,
    "bbox_classes": 2
  },
  "train": {
    "bbox": true
  },
  "predict": {
    "max_steps": 1024,
    "beam_size": 5,
    "bbox": true,
    "pdf_cell_iou_thres": 0.05,
    "padding": false,
    "padding_size": 50,
    "disable_post_process": false,
    "profiling": false
  },
  "debug": {
    "save_debug_images": false
  },
  "dataset_wordmap": {
    "word_map_tag": {
      "<pad>": 0,
      "<unk>": 1,
      "<start>": 2,
      "<end>": 3,
      "ecel": 4,
      "fcel": 5,
      "lcel": 6,
      "ucel": 7,
      "xcel": 8,
      "nl": 9,
      "ched": 10,
      "rhed": 11,
      "srow": 12
    },
    "word_map_cell": {
      " ": 13,
      "!": 179,
      "\"": 126,
      "#": 101,
      "$": 119,
      "%": 18,
      "&": 114,
      "'": 108,
      "(": 29,
      ")": 32,
      "*": 26,
      "+": 97,
      ",": 71,
      "-": 63,
      ".": 34,
      "/": 66,
      "0": 33,
      "1": 36,
      "2": 43,
      "3": 41,
      "4": 45,
      "5": 17,
      "6": 37,
      "7": 35,
      "8": 40,
      "9": 16,
      ":": 88,
      ";": 92,
      "<": 73,
      "</b>": 9,
      "</i>": 23,
      "</overline>": 219,
      "</strike>": 233,
      "</sub>": 94,
      "</sup>": 77,
      "</underline>": 151,
      "<b>": 1,
      "<end>": 280,
      "<i>": 21,
      "<overline>": 218,
      "<pad>": 0,
      "<start>": 279,
      "<strike>": 232,
      "<sub>": 93,
      "<sup>": 75,
      "<underline>": 150,
      "<unk>": 278,
      "=": 99,
      ">": 39,
      "?": 96,
      "@": 125,
      "A": 27,
      "B": 86,
      "C": 19,
      "D": 57,
      "E": 64,
      "F": 47,
      "G": 44,
      "H": 10,
      "I": 20,
      "J": 80,
      "K": 81,
      "L": 52,
      "M": 46,
      "N": 69,
      "O": 65,
      "P": 62,
      "Q": 59,
      "R": 60,
      "S": 58,
      "T": 48,
      "U": 55,
      "V": 2,
      "W": 83,
      "X": 104,
      "Y": 89,
      "Z": 113,
      "[": 70,
      "\\": 165,
      "]": 72,
      "^": 132,
      "_": 84,
      "`": 196,
      "a": 3,
      "b": 6,
      "c": 54,
      "d": 12,
      "e": 8,
      "f": 50,
      "g": 28,
      "h": 56,
      "i": 5,
      "j": 82,
      "k": 95,
      "l": 7,
      "m": 30,
      "n": 31,
      "o": 15,
      "p": 22,
      "q": 67,
      "r": 4,
      "s": 51,
      "t": 14,
      "u": 25,
      "v": 24,
      "w": 53,
      "x": 61,
      "y": 49,
      "z": 11,
      "{": 158,
      "|": 139,
      "}": 159,
      "~": 147,
      "\u00a2": 203,
      "\u00a3": 162,
      "\u00a4": 220,
      "\u00a5": 176,
      "\u00a7": 142,
      "\u00a9": 268,
      "\u00ab": 239,
      "\u00ad": 275,
      "\u00ae": 130,
      "\u00b0": 100,
      "\u00b1": 79,
      "\u00b6": 171,
      "\u00b7": 137,
      "\u00bb": 240,
      "\u00d7": 118,
      "\u00d8": 192,
      "\u00df": 197,
      "\u00e6": 261,
      "\u00f7": 225,
      "\u00f8": 163,
      "\u0131": 242,
      "\u0142": 267,
      "\u01c2": 211,
      "\u025b": 223,
      "\u02b9": 248,
      "\u02c2": 195,
      "\u02c3": 208,
      "\u02c6": 253,
      "\u0300": 209,
      "\u0301": 131,
      "\u0302": 138,
      "\u0303": 156,
      "\u0304": 152,
      "\u0306": 222,
      "\u0307": 247,
      "\u0308": 103,
      "\u030a": 102,
      "\u030c": 254,
      "\u0327": 155,
      "\u0328": 269,
      "\u0338": 170,
      "\u0391": 173,
      "\u0392": 169,
      "\u0393": 180,
      "\u0394": 85,
      "\u0398": 243,
      "\u0399": 271,
      "\u039b": 272,
      "\u03a0": 213,
      "\u03a3": 185,
      "\u03a6": 148,
      "\u03a7": 212,
      "\u03a8": 141,
      "\u03a9": 161,
      "\u03b1": 90,
      "\u03b2": 107,
      "\u03b3": 110,
      "\u03b4": 153,
      "\u03b5": 166,
      "\u03b6": 178,
      "\u03b7": 146,
      "\u03b8": 186,
      "\u03b9": 229,
      "\u03ba": 164,
      "\u03bb": 91,
      "\u03bc": 78,
      "\u03bd": 230,
      "\u03be": 244,
      "\u03c0": 127,
      "\u03c1": 149,
      "\u03c3": 116,
      "\u03c4": 198,
      "\u03c5": 189,
      "\u03c6": 140,
      "\u03c7": 124,
      "\u03c8": 216,
      "\u03c9": 167,
      "\u0410": 273,
      "\u0421": 194,
      "\u115f": 217,
      "\u200b": 265,
      "\u2010": 117,
      "\u2012": 135,
      "\u2013": 42,
      "\u2014": 106,
      "\u2015": 228,
      "\u2016": 259,
      "\u2018": 123,
      "\u2019": 121,
      "\u201c": 87,
      "\u201d": 115,
      "\u201e": 245,
      "\u2020": 109,
      "\u2021": 129,
      "\u2022": 128,
      "\u2028": 190,
      "\u2030": 154,
      "\u2032": 68,
      "\u203b": 224,
      "\u2044": 188,
      "\u204e": 199,
      "\u2061": 200,
      "\u20ac": 184,
      "\u2190": 202,
      "\u2191": 112,
      "\u2192": 120,
      "\u2193": 111,
      "\u2194": 183,
      "\u21d1": 266,
      "\u21d2": 264,
      "\u21d3": 255,
      "\u2205": 215,
      "\u2206": 175,
      "\u2208": 262,
      "\u2211": 160,
      "\u2212": 76,
      "\u2216": 206,
      "\u2217": 105,
      "\u2218": 246,
      "\u2219": 236,
      "\u221a": 187,
      "\u221e": 207,
      "\u2223": 260,
      "\u2225": 193,
      "\u2227": 182,
      "\u2229": 256,
      "\u222b": 258,
      "\u223c": 98,
      "\u2248": 210,
      "\u2264": 38,
      "\u2265": 74,
      "\u2266": 214,
      "\u2267": 181,
      "\u2295": 263,
      "\u22c5": 174,
      "\u22c6": 191,
      "\u22ee": 277,
      "\u22ef": 270,
      "\u2500": 205,
      "\u2551": 231,
      "\u25a0": 250,
      "\u25a1": 177,
      "\u25aa": 145,
      "\u25b2": 136,
      "\u25b3": 143,
      "\u25bc": 251,
      "\u25c6": 226,
      "\u25ca": 235,
      "\u25cb": 227,
      "\u25cf": 172,
      "\u25e6": 274,
      "\u2605": 204,
      "\u2606": 144,
      "\u2640": 133,
      "\u2642": 134,
      "\u2663": 252,
      "\u2666": 157,
      "\u266f": 221,
      "\u2713": 122,
      "\u2714": 249,
      "\u2717": 201,
      "\u2794": 168,
      "\u27a2": 276,
      "\u2a7d": 234,
      "\u2a7e": 241,
      "\u3008": 237,
      "\u3009": 238,
      "\ufeff": 257
    }
  }
}
```

</details>

## config.json

Model settings. 41 bytes.

| Check | Result |
|---|---|
| Plain UTF-8 text without NUL or control bytes | Yes |
| Strict JSON without duplicate keys | Yes |
| Keys that make a loader fetch or run code (`auto_map`, `chat_template`, `custom_pipelines`, `trust_remote_code`, `_attn_implementation_internal`) | None |
| Code, template, shell, URL, path or blob patterns outside vocabulary entries | None |
| Longest string | 14 characters |
| Name labels (`_name_or_path`) | `docling-models`: a label left by the publisher; the loader overwrites it and does not fetch it |

<details><summary>Full content of the file</summary>

```json
{
    "_name_or_path": "docling-models"
}
```

</details>

## Files in the repository that were not fetched

5 of 8 files stay on the Hub.

| What | Files | Bytes | Examples |
|---|---|---|---|
| Safetensors weights that are not needed | 1 | 145,453,276 | `model_artifacts/tableformer/fast/tableformer_fast.safetensors` |
| Documentation, settings and metadata | 4 | 17,558 | `.gitattributes`, `.gitignore`, `README.md` ... |
