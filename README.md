# RAGUnderPressure Task 03 - passage cleaning

Cleans the baseline passages of the NCERT Biology PDFs and fixes three problems:

1. Footer `Reprint 2026-27` at the end of every page.
2. Running header at the top of a page (page number plus title such as `4 / BIOLOGY`).
3. Lines cut at the PDF line width, including words split with a hyphen.

`passage_id` and `source_page_ids` are copied unchanged.

## Reproduce

Run inside the RAGUnderPressure project folder (the one containing `scripts/`)
with Python 3.12.10 and `NCERT_RAG_DATA/` next to `scripts/`.

```sh
python -m pip install -r starter/requirements.txt
python scripts/extract_pages.py --output generated/task03-baseline.jsonl
python scripts/validate_retrieval.py --passages generated/task03-baseline.jsonl
python <path-to-this-repo>/clean_passages.py generated/task03-baseline.jsonl generated/task03-improved.jsonl
python scripts/validate_retrieval.py --passages generated/task03-improved.jsonl
```

Expected: 480 baseline passages and 480 valid improved passages.

## Known limits

- A real hyphenated word split at a line end (for example `well-` / `known`) is joined as `wellknown`.
- Some pages have text repeated by the PDF text layer (for example `Five Kingdom Classification.` several times, or `11 11 11`). This is not fixed.
