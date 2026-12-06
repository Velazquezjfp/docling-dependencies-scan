# Review of the Hugging Face files for the Docling pipeline

Start with `reports/00-summary.md`.

| Folder | Content |
|---|---|
| `reports/` | Summary (00), one report per repository (01 to 04), runtime and network (05), figures |
| `evidence/` | Machine-readable results and raw scanner and trace output behind every number in the reports |
| `artifacts/` | The 15 downloaded files, one folder per repository. Untrusted input: read, never executed. Not in the repository: `tools/fetch.sh` recreates it. |
| `tools/` | The scripts that produced the evidence and the reports |

## Reproduce

Needs `bash`, `curl`, `jq`, Python 3.12 or later (standard library only) and Docker.
Nothing is installed on the host. Scanners and the pipeline run in containers.

```bash
tools/fetch.sh                              # download the files listed in tools/catalog.json
python3 -I tools/check_integrity.py         # compare with the Hub, read the Hub's scan results
python3 -I tools/check_text.py              # inspect JSON and text files
python3 -I tools/check_safetensors.py       # inspect the weight files (about 5 minutes)
tools/scan_clamav.sh                        # ClamAV in a container
tools/runtime/run.sh <test document.pdf>    # isolation tests, ModelAudit, pip-audit
python3 -I tools/check_runtime.py           # summarise the container runs
python3 -I tools/make_report.py             # write reports 01 to 04 and the figures
```

Reports 00 and 05 are written by hand from `evidence/`.

The test document is not included. Any PDF works; page, table and chunk counts in report 05 then differ.

To review another model, add it to `tools/catalog.json` and run the same steps.

## Container images

The scripts build `hf-review-runtime` (2.3 GB) and pull `clamav/clamav:stable`. Remove them with `docker rmi` when no longer needed.

## Licence

Scripts and reports: Apache-2.0, see `LICENSE`. The reviewed model files keep their own licences, listed in `tools/catalog.json`.
