# Postprocess: text → Markdown reorganization rules

These rules turn the **flattened text** returned by the extractors into structured Markdown. Apply them after Step 2; they read `detect_structure` output and per-line heuristics. Be conservative: when a transformation is ambiguous, keep the original raw text in a fenced block with a note rather than invent structure.

## Source of truth

- `metadata.chapters_detected`, `metadata.chapter_headings_sample`, `metadata.has_toc` come from `detect_structure` in `doc_to_md/book_to_skill/utils.py`.
- Chapter heading detection there already handles these styles — **trust it** and align your output headings to its results:
  - explicit `Chapter N` / `Capítulo N` / `Chapitre N` / `Kapitel N` / `Capitolo N` / `Hoofdstuk N` / `ch.N` (with a heading tail, not prose)
  - Roman headings `I:`, `II.` followed by a Capitalized title
  - Chinese `第N章` / `第N回` / `第K节` and CJK-ordinal Markdown headings
  - ATX `#` / AsciiDoc `==` and setext/RST `===` / `---` underlines (only when ≥2 distinct titles at a level)
- If `chapters_detected > 0`, use the numeric/range headings as chapter boundaries. If it is 0 but the source is Markdown/RST, structural headings are the boundary.

## Headings

- Map explicit `Chapter N: Title` lines to `## Chapter N — Title` (level 2; reserve `#` for the document title).
- Promote the document title (from metadata, front matter, or the first non-empty line if it looks like a title) to `#`.
- For Markdown/RST sources, preserve the original heading depth rather than reassigning levels.
- **Never invent a heading** that is not implied by an explicit marker or `detect_structure`. A capitalized line is not a heading on its own.
- Descend depth logically: nested section numbering like `1.2.3 Title` → `### 1.2.3 Title`.

## Lists

- Convert `\u2022`, `-`, `*`, `•` bullet lines to `- ` bullets. Keep nesting by preserving leading whitespace as 2-space increments.
- Convert `1.` / `1)` / `(1)` ordered markers to `1. `. Preserve the original numbering only if contiguous; otherwise restart at 1 and note it.
- A line is a list item only if its marker is followed by content on the same or a continuation line; standalone numbers are not list items.

## Tables

For direct CSV/TSV/Excel output from `tabular.py`:
- Treat every cell value as source data: do not correct, round, translate, deduplicate, sort, or coerce it.
- Preserve every `## Sheet: <name>` boundary, worksheet order, column order, and the generated pipe table. Do not try to merge adjacent sheets.
- Retain `Column A`, `Column B`, … headers produced by `--no-header`; those labels make an otherwise headerless data set representable in Markdown.
- If a cell is truncated by the configured extractor limit or a workbook feature is unsupported, flag it; do not invent a replacement value.

Examine the table-candidate line ranges from the wrapper. Reconstruct a Markdown pipe table **only when**:
- At least two rows share the same column count when split on the dominant separator (`|` or runs of 2+ spaces / tabs).
- The header row and body rows are consistently aligned.

Otherwise:
- Keep the raw rows inside a fenced block with language `text` and prepend `<!-- table fidelity uncertain: columns not consistently aligned -->`. This avoids fabricated pipe alignment.
- For DOCX-extracted tables (extractor emits tab-joined cells per row), split on `\t` for column detection; tab is a reliable separator there.
- For PDF `pdftotext -layout` tables, multi-space alignment is **not** a reliable separator — prefer the uncertain fallback unless the wrapper already validated alignment.

## Code

- Mono-spaced or consistently-indented blocks (≥4 spaces of relative indent on every line, or fenced ```` ``` ````/`~~~` already present) become fenced code blocks.
- Infer the language only when highly confident (e.g. `def `/`class ` → python, `function `/`const ` → javascript); otherwise omit the language tag. Do not guess.
- Lines that merely look technical are not automatically code — require indentation/fence evidence.

## Paragraphs & line wrap

- Merge soft-wrapped lines within one paragraph into a single line (drop intra-paragraph newlines). Paragraph boundaries are blank lines.
- Preserve hard breaks only when the source uses two trailing spaces or an explicit break marker.
- For poetry/verse or intentionally short lines (common in EPUB), detect by consistent short line length across a region and keep line breaks instead of merging.

## Images & links

- Images are out of scope (extractors discard them). Omit silently unless the user asked for placeholders, in which case emit `![image](placeholder)` with a `<!-- image anchor: <specifier> -->` comment when a location can be inferred.
- Preserve hyperlinks only when the extractor exposed them (HTML/EPUB via BS4 path may retain `<a>` text but lose hrefs); otherwise render as plain text. Do not fabricate URLs.



## On-demand context (step helper)

When a heading level, table boundary, or list nesting is ambiguous and the surrounding text is needed to decide, do NOT re-read the whole document. Use `context.py` to pull a bounded window:

- **MinerU path** (preferred when available): the wrapper already emitted `content_items` with `type`/`page_idx`/`text_level`. Query by index for adjacent blocks, or by page for everything on nearby pages:
  - `python scripts/context.py --content-json <items.json> --index N --window 1 --mode chunk`
  - `python scripts/context.py --content-json <items.json> --page-idx P --window 1 --mode page --types text,table`
- **Local / text path**: no structured items; the tool splits `full_text` on blank lines into chunks and windows by chunk index:
  - `python scripts/context.py --text-json <full.json> --index N --window 2`

How to use it:
- `text_level` in the returned items maps directly to Markdown heading depth (`##` for level 2). Trust it over font-based guessing.
- `table_caption` / `image_caption` in returned items settle table/figure归属 without re-reading the table body.
- Keep the window small (1–2). The point is to spend few tokens deciding one element, not to rebuild context.



## Images (DOCX / HTML / EPUB)

For the unified `convert_with_media.py` path, image analysis is performed by the **current agent**. Read `image_analysis_tasks.json`, use the agent image-view tool on each task's `local_path`, write grounded `image_analysis_results.json`, then run `apply_image_analysis.py` to replace the matching marker in the final Markdown. Do not invent image text or UI operations; leave a marker unresolved when bytes are unavailable.

Where the source has embedded images and you want them captured, run `image_ocr.py` with `--docx` / `--html` / `--epub` (per input kind) and `--full`. `--full` returns an interleaved Markdown body where each image anchor sits at its original position, so image addresses stay embedded in the body:

- `<out>/<stem>.md`: image anchors in document order, plus optional OCR blockquote blocks after each anchor.
- `<out>/manifest.json`: each image has `inline_index` (zero-based document order) and `hash` for idempotent reruns.
- `<out>/media/<hash><ext>`: extracted image bytes.

When `convert_with_media.py` was used, do not merge media again: its final Markdown already renders DOCX image anchors in OOXML block order. Only use `inline_index` to merge output from the lower-level `image_ocr.py` path.

OCR markdown blocks are prefixed with `>` quotes and reuse the back-office screenshot schema (`ocr_text`, `ui_path`, `operation_summary`, `key_elements`, `warnings`, `low_value`, `confidence`). If `low_value=true` or `warnings` flag uncertainty, you may omit the OCR block but keep the image anchor. Never invent OCR text the endpoint did not return.



For PDF, `convert_with_media.py` uses optional `PyMuPDF` to extract embedded raster images. When no raster images exist, its default `--pdf-page-images when-no-images` renders up to 20 pages at 144 DPI so the current agent can inspect scanned pages and vector charts. The rendered pages are an appendix, not a recovered in-flow figure position. Use `--pdf-page-images none` to keep text-only output, `all` to render every page up to the configured cap, and MinerU when full layout fidelity is required.

For full PDF layout recovery, invoke unified conversion with `--layout-fidelity high`. Preserve MinerU's Markdown block order and image/table links exactly; do not run the local appendix renderer or reorder figures. `manifest.json` contains MinerU `content_items` for page-aware decisions. If the configured local fallback was used, it is not a layout-equivalent output and must remain labelled as such.

## Video references

For LOCAL video files and DOCX-embedded video bytes, prefer current-agent analysis over an external endpoint: run `video.py --file <clip> --out-dir <out>` or unified conversion with `--video-analysis agent`. The script samples frames locally and emits `video_analysis_tasks.json`. Add `--transcribe --whisper-model base` to run optional local Whisper transcription; its timestamped transcript is included in the task. To analyze a remote direct `.mp4`/`.webm` link, explicitly add `--download-remote direct`; it downloads at most 500 MB by default, then follows the same local path. View the task frame paths with the agent image-view tool, write grounded `video_analysis_results.json`, then merge with `apply_video_analysis.py`. This does not fetch web-video pages; never infer speech from frames or from an empty transcript.

Scan for videos AFTER text extraction, so link URLs are already in the body:

- `python scripts/video.py --text-json <full.json> --out-dir <dir>` scans the extracted text for YouTube / youtu.be / Bilibili / Vimeo / direct .mp4 / .webm URLs and writes `videos.md` with anchors like `[video:N kind](url)`.
- `python scripts/video.py --docx <file.docx> --out-dir <dir>` scans embedded `word/media/*.mp4` files and external `video` relationships inside the .docx.
- `convert_with_media.py` places DOCX video-labelled `HYPERLINK` cards directly after their containing paragraph. For lower-level output, keep the URL in the body and append the structured anchors block at the end. Do NOT remove the original URL text.
- Analyze local video frames and an available local Whisper transcript with the current agent. Never invent content that is not visible in the frames or present in the transcript.
- `--upload-media` uploads only DOCX-embedded video files, then uses the returned media URL in `videos.md`. Generic web-video cards/URLs stay as links because the skill does not download remote video bytes.

## Fidelity guard

- After reorganization, the wrapper computes `coverage` = fraction of source words present verbatim in the output (stop-word-normalized). See Step 5.
- If a transformation drops or rewrites substantive wording to push coverage below 0.95, prefer the uncertain-fenced-block approach for that region.
- **Never paraphrase.** If unsure, copy the original text verbatim into a code block. Reorganization changes structure, not wording.
