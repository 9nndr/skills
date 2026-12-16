# Cheatsheet: one-page decisions

## When to use MinerU cloud (--cloud)?

| Signal | Use cloud? |
|---|---|
| Scanned / image-only PDF (local text chain empty) | yes, --ocr |
| Dense tables / formulas / multi-column better than Docling | yes, default --model vlm |
| DOCX/PPT/XLS needing richer structure | yes |
| CSV/TSV/XLSX/XLSM, values and rows are the priority | no, local `tabular.py` |
| Legacy binary `.xls` without `xlrd` | yes, or install `xlrd` |
| Plain prose PDF, has text layer | no; use local `--pdf-engine auto` (Inspector when installed) |
| PPTX, text/media need source-order Markdown | no; local `scripts/convert_with_media.py <deck.pptx> --with-media images,videos` |
| Complex PPTX or legacy binary PPT | yes; `--presentation-engine mineru` |
| User offline / no token / privacy constraint | no |
| Foreign-public-URL source (github/aws) | upload local file, don't pass URL |

Cloud needs MINERU_API_KEY env; never embed the token.

## Which extraction mode?

| Signal | Mode | Reuse |
|---|---|---|
| PDF, plain prose book | text | `pdftotext -layout` (fallback pypdf → pdfminer) |
| PDF, user says tables/code/formulas | technical | `docling` → Markdown; fall back to text if absent |
| EPUB | text | `ebooklib` (fallback zip spine) |
| DOCX | text | `python-docx` (fallback zip DOM, in-order) |
| HTML | text | BS4 (fallback stdlib HTMLParser) |
| RTF | text | `striprtf` (fallback regex) |
| .md/.rst/.adoc | text | preserve original headings as-is |
| MOBI/AZW/AZW3 | text | `ebook-convert` only; fail fast if Calibre absent |
| CSV/TSV | text | stdlib `csv`, delimiter auto-detected |
| XLSX/XLSM | text | `openpyxl`, then stdlib ZIP/XML fallback |
| XLS | text | optional `xlrd`; otherwise report clear limitation |

## When to split into chapters/?

- `chapters_detected >= 12` **and** total words > 30k → split per chapter, emit `index.md`.
- Else → single `.md`.
- When unsure, keep single-file; splitting is reversible, merging requires re-reading.

## When to use uncertain table marker?

- DOCX tab-joined rows → usually safe to reconstruct pipes (split on `\t`).
- PDF `pdftotext` multi-space alignment → **uncertain**, use `<!-- table fidelity uncertain -->` fenced block unless columns verified consistent.
- Docling (technical PDF) → keep Docling's Markdown table as-is.
- HTML `<table>` flattened → reconstruct by row alignment; okay to reconstruct, but verify row count matches.

## When raw passthrough (mode 2)?

- User says "just extract", "don't reorganize", "keep verbatim".
- Source is mostly data/logfile where any structural guess is risky.
- Step 3 yield uncertain and user prefers safe copy.

## Fidelity gates

| coverage | action |
|---|---|
| ≥ 0.95 | accept |
| 0.80–0.95 | accept + warn + list dropped spans |
| < 0.80 | reject, report, stop |

## Hard rules

- Local files only — no URLs/network.
- No summaries (route to `book-to-skill` skill instead).
- Always go through `scripts/convert_to_md.py` or `scripts/convert_with_media.py`; never call parsers or `pdftotext` directly.
- Images omitted unless the user asked for placeholders or `--with-media` includes images.
- Do not generate slides from Markdown; PPTX is an input format only.
- Never paraphrase; keep verbatim wording when in doubt.
