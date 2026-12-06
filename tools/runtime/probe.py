"""Runs inside the test container. Loads the downloaded files with the real libraries
and records every name lookup, connection and child process that Python sees.
System-call tracing (strace) runs around this script and is the ground truth.

  probe.py local <artifacts dir> <pdf> <result.json>   load from local files only
  probe.py hub <empty cache dir> <result.json>         ask the Hub by repository name
"""
import json
import sys
import time
from importlib.metadata import version
from pathlib import Path

EVENTS = []


def audit(event, args):
    if event == "socket.getaddrinfo":
        EVENTS.append({"event": "resolve", "target": f"{args[0]}:{args[1]}"})
    elif event == "socket.connect":
        EVENTS.append({"event": "connect", "target": str(args[1])})
    elif event in ("subprocess.Popen", "os.system", "os.posix_spawn"):
        EVENTS.append({"event": "process", "target": str(args[0])})


def run(name, function, results, extra=None):
    before, started = len(EVENTS), time.monotonic()
    try:
        detail, ok = function(), True
    except Exception as error:  # the report shows the failure instead of hiding it
        detail, ok = f"{type(error).__name__}: {error}"[:600], False
    results.append({"step": name, "ok": ok, "detail": detail,
                    "seconds": round(time.monotonic() - started, 1),
                    "events": EVENTS[before:], **(extra() if extra else {})})


def local(artifacts, pdf):
    results, state = [], {}

    def convert():
        from docling.datamodel.base_models import InputFormat
        from docling.datamodel.pipeline_options import (PdfPipelineOptions, TableFormerMode,
                                                        TableStructureOptions)
        from docling.document_converter import DocumentConverter, PdfFormatOption

        options = PdfPipelineOptions(artifacts_path=artifacts, do_ocr=False, do_table_structure=True)
        options.table_structure_options = TableStructureOptions(mode=TableFormerMode.ACCURATE)
        converter = DocumentConverter(
            format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=options)})
        document = state["document"] = converter.convert(pdf).document
        return {"pages": len(document.pages), "tables": len(document.tables),
                "text_items": len(document.texts), "pictures": len(document.pictures)}

    def chunk_minilm():
        from docling_graph.core.extractors.document_chunker import DocumentChunker

        chunker = DocumentChunker(
            tokenizer_name=f"{artifacts}/sentence-transformers--all-MiniLM-L6-v2", chunk_max_tokens=256)
        return {"chunks": len(chunker.chunk_document(state["document"])),
                "tokenizer": type(chunker.tokenizer).__name__}

    def chunk_e5():
        from docling_core.transforms.chunker.hybrid_chunker import HybridChunker
        from docling_core.transforms.chunker.tokenizer.huggingface import HuggingFaceTokenizer
        from transformers import AutoTokenizer

        tokenizer = AutoTokenizer.from_pretrained(f"{artifacts}/intfloat--multilingual-e5-large")
        chunker = HybridChunker(tokenizer=HuggingFaceTokenizer(tokenizer=tokenizer, max_tokens=512))
        chunks = list(chunker.chunk(dl_doc=state["document"]))
        return {"chunks": len(chunks), "tokenizer": type(tokenizer).__name__,
                "largest_chunk_tokens": max(len(tokenizer.tokenize(c.text)) for c in chunks)}

    def import_llm_client():
        import litellm  # noqa: F401  docling-graph calls the LLM through this library

        return {"litellm": version("litellm")}

    run("Docling: convert PDF with layout model and TableFormer", convert, results)
    run("docling-graph: chunk with the all-MiniLM-L6-v2 tokenizer", chunk_minilm, results)
    run("Docling chunker with the multilingual-e5-large tokenizer", chunk_e5, results)
    run("Import the LLM client library used by docling-graph (litellm)", import_llm_client, results)
    return results


def hub(cache):
    """Load each tokenizer by repository name from an empty cache. The Hub client then
    records what it fetched (snapshots/) and what it asked for in vain (.no_exist/)."""
    from transformers import AutoTokenizer

    results = []
    for repo in ("sentence-transformers/all-MiniLM-L6-v2", "intfloat/multilingual-e5-large"):
        folder = Path(cache) / "hub" / ("models--" + repo.replace("/", "--"))

        def listed(kind):
            return sorted(str(p.relative_to(c)) for c in (folder / kind).glob("*")
                          for p in c.rglob("*") if not p.is_dir())

        run(f"AutoTokenizer.from_pretrained('{repo}')",
            lambda: {"tokenizer": type(AutoTokenizer.from_pretrained(repo)).__name__},
            results,
            extra=lambda: {"downloaded": listed("snapshots"), "asked_but_absent": listed(".no_exist")})
    return results


def main():
    sys.addaudithook(audit)
    mode, *arguments, target = sys.argv[1:]
    results = local(*arguments) if mode == "local" else hub(*arguments)
    with open(target, "w", encoding="utf-8") as handle:
        json.dump(results, handle, indent=2)


if __name__ == "__main__":
    main()
