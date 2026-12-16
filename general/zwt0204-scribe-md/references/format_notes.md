# Format notes: extractor output shape & known traps
- `detect_structure` output (chapters_detected, chapter_headings_sample, has_toc) is the primary signal for Step 3 headings and (for large books) chapter splitting.
## MinerU cloud (opt-in; network + token required)

Off by default. Enabled only with --cloud on the wrapper. Use this when:

- a PDF is scanned / image-only (the local pdf chain yields nothing without OCR), **or**
- heavy tables / formulas / multi-column layouts need higher fidelity than Docling, **or**
- DOCX/PPT/XLS need richer structure than the local DOCX extractor.

Flow (handled by `scripts/mineru_tool.py` or `--layout-fidelity high`):
1. POST /api/v4/file-urls/batch with iles:[{"name", "is_ocr", ...}] plus model/language/enable_formula/enable_table -> presigned PUT URL + atch_id.
2. PUT the raw file bytes to the presigned URL (no auth on the PUT itself).
3. Poll GET /api/v4/extract-results/batch/{batch_id} until state=done.
4. Download ull_zip_url, unzip, read ull.md.

Models: lm (recommended, default), pipeline, MinerU-HTML. Per-file options: is_ocr (off by default — turn on for scans), enable_table/enable_formula (on by default), language (default ch), page_ranges.

- **Key handling:** token is read ONLY from the MINERU_API_KEY environment variable. Never paste it into code, args, or docs. If missing, the wrapper raises a MinerUError telling the user where to create a token.
- **Limits (service-side):** file <= 200MB, <= 200 pages, batch <= 200 files. Foreign URLs (github/aws) time out, so always submit local files via the upload path.
- **extraction_method** is reported as mineru-cloud (with model in metadata). Output is already Markdown, so Step 3 should be light cleanup, not full reorganization.
- **Trap:** cloud results can include images as ![](...) links to CDN; treat them as external (may expire). Strip or freeze per user preference.
- **Trap:** this is the ONLY network path in the skill. If --cloud is omitted, zero network calls occur (mineru.is_available() is False without a token).

# Format notes: extractor output shape & known traps

Each format below lists the `extraction_method` labels the wrapper may report, what the output looks like, what structure is **preserved**, and what is **lost** that you (the agent) must reconstruct or safely flag. Use this to interpret Step 2 output and to choose reorganization strategy in Step 3.

## PDF — text mode

### Optional `pdf-inspector` route

- `--pdf-engine auto` (default) detects the PDF first. When the optional `pdf-inspector` package is installed and it reports `text_based` with confidence >= 0.80, the skill uses its local Markdown output (`extraction_method: pdf-inspector`). Metadata retains classification, pages needing OCR, table/column pages, and encoding warnings.
- Scanned, image-based, mixed, low-confidence, unavailable, or broken-encoding PDFs fall back to the legacy local chain. Use `--pdf-engine inspector` to require the package/result or `--pdf-engine legacy` to bypass it.
- It performs no OCR and does not emit image assets. Keep `pdf_media.py` for local image extraction and MinerU for OCR or page-level layout recovery.

- `pdftotext` (preferred): `pdftotext -layout` output. Preserves multi-column layout via spatial spacing for simple cases. **Lost:** heading hierarchy (only indentation/case hints), tables (multi-space alignment is unreliable), images, fonts, colors.

## Anydoc — optional local document engine

- `--local-engine auto` uses `firecrawl-anydoc` when installed for supported non-PDF Office, OpenDocument, RTF, EPUB, and legacy binary files. It reports `extraction_method: anydoc` and records the detected format in metadata.
- `--local-engine anydoc` requires the package; unavailable, malformed, or unsupported input fails clearly. `auto` records the fallback reason and continues with the bundled parser where available.
- The adapter uses Anydoc's Markdown output only. It does not currently materialize `document.assets`, so keep the skill's DOCX/PPTX media path when image/video bytes need upload or current-agent analysis.
- `pypdf` (fallback): `page.extract_text()` per page. Lower layout fidelity than pdftotext; reading order can be wrong in multi-column PDFs. Tables collapse to noisy text.
- `pdfminer` (fallback): `extract_text()`. Slightly better layout than pypdf but still no heading semantics.
- **Trap:** Multi-column pages may interleave columns left-to-right. If you see mid-sentence jumps across columns, consider per-column splitting — but if alignment is ambiguous, keep verbatim and flag.
- **Trap:** `pdftotext` may render form fields / footnotes inline with body text. Don't treat running footers as content; repeated identical short lines across pages are likely running heads — skip them.
- Page count comes from `count_pages` (pdfinfo → pypdf), reported as `pages`.

## PDF — technical mode

- `docling` (preferred for `--mode technical`): already returns **Markdown**. Preserves headings, lists, and tables (TableFormer). Ministerial: keep the Docling Markdown largely as-is; only normalize obvious artifacts.
- **Trap:** `do_ocr=False` means scanned / image-only PDFs yield nothing. If `pdf=True` and output is empty after a technical attempt, it's likely a scan — re-run in text mode and, if still empty, tell the user OCR is required (out of scope here).
- **Trap:** Docling is heavyweight (model weights, slow). For a folder of many light PDFs, default to text mode unless the user flags tables/code.

## CSV / TSV / Excel

- `stdlib-csv`: CSV/TSV parsing with delimiter detection for comma, semicolon, tab, and pipe separators. The first record becomes the table header unless `--no-header` is set.
- `openpyxl-xlsx`: preferred XLSX/XLSM reader. Emits each worksheet in workbook order and uses formula cached values (`data_only=True`), not formula expressions.
- `stdlib-xlsx`: ZIP/XML fallback for XLSX when `openpyxl` is unavailable or rejects a lightweight workbook. It resolves shared strings and cell positions, but does not calculate formulas, render charts, or recover embedded media.
- `xlrd-xls`: optional reader for legacy binary `.xls`. If unavailable, report the dependency instead of treating the file as XLSX.
- **Output:** every sheet starts with `## Sheet: <name>` and a Markdown pipe table. `metadata.pages_label` is `sheets`; `--max-rows` limits each sheet independently.
- **Trap:** Markdown tables cannot faithfully encode formatting, hidden rows/columns, filters, charts, pivot tables, comments, validations, or embedded images. Keep cell values and order unchanged; use MinerU only when visual layout or embedded assets matter.

## PowerPoint (PPTX / PPT)

- `pptx-ooxml` (local default): walks `ppt/presentation.xml` slide order and each slide's shape tree. It preserves text, list indentation, simple tables, speaker notes, embedded images, and detectable embedded/direct videos in `## Slide N` sections.
- Local mode supports `.pptx` only. Legacy binary `.ppt` requires `scripts/convert_with_media.py --presentation-engine mineru` (or external conversion to `.pptx`).
- **Trap:** animations, slide transitions, SmartArt, chart editability, comments, and exact object coordinates have no faithful Markdown representation. Use MinerU for complex visual layout; retain extracted media plus current-agent descriptions when the visual meaning matters.

## Final JSONL chunks (optional)

- `scripts/convert_with_media.py --emit-chunks` writes `<stem>.chunks.jsonl` using heading-aware, paragraph-aware chunks. Each JSONL row stores the chunk Markdown in `answer_text` with stable IDs and source metadata.
- Chunks are created from the Markdown present at conversion time. If current-agent image/video markers are later merged, rerun `chunk_markdown.py` against the merged Markdown and `manifest.json` to produce final ingestion chunks.

## EPUB

- `ebooklib` (preferred): iterates `ITEM_DOCUMENT` items, BS4 `get_text(separator="\n")` joins them with double newlines. Preserves **reading order** (spine) and separates items. **Lost:** heading tags collapse to text; `<a>` hrefs become plain text.
- `zipfile` (fallback): parses OPF manifest + spine, respects reading order, appends spine-less content docs as a safety net, uses stdlib `_HTMLTextExtractor`. Same output shape as ebooklib.
- **Trap:** Without the spine, manifest order ≠ reading order. The fallback already fixes this; if you somehow see raw manifest order, trust `metadata.chapters_detected` (spine item count) for true boundaries.
- **Trap:** Sidebar/nav/linear=no items may appear out of natural flow; the safety-net append can flip them to the end. Flag if a chapter order looks wrong.
- Chapter count approximated by `count_epub_chapters` = number of `<itemref>`. Use these as chapter split candidates.

## DOCX

- `python-docx` (preferred): paragraphs joined by `\n`; **each table appended after all paragraphs** — table position in the flow is NOT preserved. Cells in a row joined by `\t`.
- `zipfile-docx` (fallback): custom DOM walk, `emit_block` outputs paragraphs and tables **in document order** (better flow fidelity than python-docx), same tab-joined row format.
- **Security:** DOCX runs `validate_docx_xml_safety` (DTD/entity scan → blocks XXE/Billion Laughs). Never disable.
- **Trap:** heading style info is discarded — you must infer heading level from numbering/case or from `detect_structure`. A line that was `Heading 1` becomes plain text.
- **Trap:** Tables emit `\t`-joined rows, ideal for Markdown pipe reconstruction (split on `\t`). Nested tables fold into the parent cell and also emit standalone — dedupe if you see the same rows twice.
- **Trap:** Content controls (`<w:sdt>`) are recursed into so their content survives; treat as normal paragraphs.

## HTML

- `BeautifulSoup` (preferred): strips `<script>`/`<style>`/`<head>`, `get_text(separator="\n")`. Preserves document order.
- `_HTMLTextExtractor` (stdlib fallback): skips same tags, inserts `\n` for block-level tags (`p`,`br`,`h1-6`,`li`,`div`). Entities auto-decoded (do not double-unescape).
- **Trap:** All heading/table semantics are flattened to text. You must reconstruct `<table>` → pipes from alignment (HTML row-aware alignment is usually reliable) and `<h*>` → heading levels from nesting depth — but depth info is lost, so revert to `detect_structure` heuristics.
- **Trap:** Relative links lose their anchor; render link text as plain words. Do not invent hrefs.

## RTF

- `striprtf` (preferred): straightforward text extraction.
- `rtf-regex` (fallback): decodes `\uN` Unicode escapes, strips `\'XX`, converts `\par[d]`→newline, `\tab`→tab, removes other control words, drops braces, html.unescapes. Best-effort.
- **Trap:** Both leave no heading metadata. RTF headings are paragraph-style-driven; infer from numbering/case via `detect_structure`.
- **Trap:** Unicode fallback drops NUL and lone surrogates, and assumes `\uc1`. Unusual RTF may produce stray control chars — clean in Step 3.

## Plain text / Markdown / RST / AsciiDoc

- `plain-text` (from `read_text_file`): BOM sniff (UTF-8-sig → UTF-32 → UTF-16, longest BOM first), else utf-8 → cp1252 → latin-1 fallback.
- **Trap:** `.md`/`.rst`/`.adoc` may already have real structure — preserve original heading depth rather than reassigning. `detect_structure` groups ATX/setext/RST/AsciiDoc headings at the shallowest level with ≥2 distinct titles.
- **Trap:** For AsciiDoc `==`/RST underlines, block-level rendering cues are present in source; map them through, don't flatten.

## MOBI / AZW / AZW3

- `ebook-convert` (only path): requires Calibre on PATH; `utils.py` fails fast if absent (no stdlib fallback).
- Output quality depends on Calibre; treat like plain text with uncertain structure. Flag running headers.



## Images (image_ocr.py) ? DOCX / HTML / EPUB

- **Media upload:** add `--upload-media` only after configuring `DOC_TO_MD_UPLOAD_URL` or `--upload-url`. The client sends `multipart/form-data` with field `upload` (or `--upload-field`) and the file MIME type. `DOC_TO_MD_UPLOAD_AUTH` and `DOC_TO_MD_UPLOAD_SCENE` are optional headers. On success the returned media URL is written into the Markdown image link and manifest. Upload failure keeps the local link and records an error; it never drops the image.

The local text path (all formats) drops embedded images. `image_ocr.py` handles DOCX / HTML / EPUB separately:

- It walks `word/document.xml` for `<w:drawing>`/`<a:blip>` in document order and resolves rIds via `word/_rels/document.xml.rels` to `word/media/*`.
- **HTML / EPUB**: `image_ocr.py --html`/`--epub` scans `<img src>`, resolves relative refs to the file (HTML) or the zipped spine (EPUB), and saves local image bytes. Remote `http(s)` images are kept as anchors only (bytes not downloaded) and are skipped for OCR.
- Local image and embedded-video upload is supported through the optional `--upload-media` path; remote HTTP media is not downloaded.
- Image OCR and visual descriptions are completed by the current agent from `image_analysis_tasks.json`; the extractor itself only emits local image assets, anchors, and a manifest.
- **Trap:** the text path and image path index independently. `inline_index` is image order, not paragraph index; reconcile by linear position, and flag if unsure.
- **Trap:** a `<a:blip>` may reference a `r:link` (external) rather than `r:embed` (inline); both are tried, but external-link images yield no `word/media` bytes and are skipped.

## PDF images — optional local extraction

With `PyMuPDF` installed, `scripts/convert_with_media.py` extracts embedded raster images into `media/`. If a PDF has no embedded raster images (for example a scanned or vector-chart PDF), `--pdf-page-images when-no-images` renders up to 20 pages at 144 DPI and creates current-agent image-analysis tasks for them. This is a visual fallback: rendered pages are appended to Markdown rather than inserted at precise figure positions. Use MinerU when layout-level figure placement, OCR, or captions must be recovered with high fidelity.

For that high-fidelity path, use `scripts/convert_with_media.py <file.pdf> --layout-fidelity high`. MinerU's `full.md` remains the source-order Markdown; image assets from its result ZIP are copied to `media/` and their Markdown links are rewritten locally. The manifest includes normalized `content_items` with page indices, headings, table and image captions. If `metadata.layout_fidelity.effective` is `local`, do not claim page-level layout restoration.

## Universal post-step

- All extractor output passes `sanitize_extracted_text` (removes invisible Unicode code points; reports a count when triggered). Don't re-strip; respect the report.
- Empty output after sanitization raises `ExtractionError` — re-run won't help; tell the user the file yielded no text.
- `detect_structure` output (chapters_detected, chapter_headings_sample, has_toc) is the primary signal for Step 3 headings and (for large books) chapter splitting.

