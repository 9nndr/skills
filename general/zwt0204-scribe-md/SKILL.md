---
name: scribe-md
description: "Converts a local document or folder into faithful Markdown (and optional JSONL chunks). Handles PDF, PPTX, EPUB, DOCX, HTML, RTF, Markdown/plain text, CSV/TSV/Excel, and (via Calibre) MOBI/AZW. Use when the user wants a transcription of a file, not a summary and not a slide deck."
license: MIT
compatibility: "Requires Python 3.10+. Optional: pdftotext, ffmpeg, Calibre, MINERU_API_KEY."
---

# Scribe MD

Self-contained skill. Copy this folder anywhere; run scripts from this folder. Do not assume the surrounding repo is on `PYTHONPATH`.

**Output is Markdown only.** PPTX/PPT are inputs. Do not generate slides.

## Layout

| Path | Role |
| --- | --- |
| `scripts/` | CLI the agent should call |
| `doc_to_md/` | Python package (parsers, converters, optional network clients) |
| `references/` | Extractor notes, postprocess rules, routing cheatsheet |
| `config.example.toml` | MinerU / LLM / upload settings |

## When to use which command

Default for a finished document (text + media):

```
python scripts/convert_with_media.py <file> --out <dir> --json
```

Text-only (no media directory):

```
python scripts/convert_to_md.py <file> [--mode technical|text] --json
```

Scanned / layout-heavy PDF, or legacy `.ppt`:

```
python scripts/convert_with_media.py <file.pdf> --out <dir> --layout-fidelity high --json
python scripts/convert_with_media.py <file.ppt> --out <dir> --presentation-engine mineru --json
```

Optional JSONL chunks:

```
python scripts/convert_with_media.py <file> --out <dir> --emit-chunks --json
python scripts/chunk_markdown.py <dir>/<stem>.md --manifest <dir>/manifest.json --out <dir>/<stem>.chunks.jsonl --json
```

Never reimplement parsing in the agent. Call a script and read `references/format_notes.md` if the JSON is surprising.

## Workflow

### 0. Scope

- Local files only. Refuse http(s) URLs as source documents.
- Confirm paths exist. One file or a folder (per-file conversion + `index.md` for batches).
- If the user says "just extract" / "keep as-is", skip Step 3 reorganization.

### 1. Backend

- Local by default (`scripts/convert_to_md.py` / `scripts/convert_with_media.py`).
- `--pdf-engine auto`: use pdf-inspector when installed for native-text PDFs; otherwise bundled parsers.
- `--local-engine auto`: use firecrawl-anydoc when installed for Office/OpenDocument/legacy binaries; otherwise bundled parsers.
- Cloud (MinerU) only when the user asks for high fidelity / OCR / scanned pages, or local extraction is empty. Needs `MINERU_API_KEY` (or `--mineru-api-key` / `--config`).

### 2. Extract

Run the matching script from this folder. Both JSON CLIs return `{"full_text", "metadata", "hints"}` (MinerU also has `content_items`).

`convert_with_media.py` writes:

- `<stem>.md`
- `manifest.json`
- `media/` when `--with-media` includes images/videos (default `images,videos`)
- `image_analysis_tasks.json` when `--image-analysis agent` (default)

`--upload-media` requires a configured upload URL (`DOC_TO_MD_UPLOAD_URL` or `--upload-url`). There is no built-in host.

### 3. Reorganize (host agent)

Follow `references/postprocess.md`. Restore headings, lists, tables, and code from the extracted text. When unsure, keep the raw span in a fenced block rather than inventing structure.

Bounded context helper:

```
python scripts/context.py --content-json <items.json> --index N --window 1
python scripts/context.py --text-json <full.json> --index N --window 2
```

### 4. Image / video analysis (optional)

Default `--image-analysis agent` does **not** call an API. For each task in `image_analysis_tasks.json` with `local_path`:

1. Inspect that exact local image.
2. Write `<out>/image_analysis_results.json` using the task ids unchanged.
3. Merge:

```
python scripts/apply_image_analysis.py <out>/<stem>.md <out>/image_analysis_tasks.json <out>/image_analysis_results.json --out <out>/<stem>.md --manifest <out>/manifest.json --json
```

`--image-analysis llm` calls a configured OpenAI-compatible vision API during conversion (`DOC_TO_MD_LLM_API_KEY`, `DOC_TO_MD_LLM_BASE_URL`, `DOC_TO_MD_LLM_MODEL`). `--image-analysis none` keeps image links only.

Local video frames: `--video-analysis agent` (default). Inspect frame paths in `video_analysis_tasks.json`, write `video_analysis_results.json`, merge with `scripts/apply_video_analysis.py`. Use `--video-analysis none` to skip.

### 5. Write and check

Write into the shared work dir (or `--out`). Do not overwrite without confirmation.

Fidelity: compare dropped words. Warn if coverage is 0.80–0.95; reject if below 0.80.

## Constraints

- Faithful transcription, never a summary.
- No network unless the user opts into MinerU, `--upload-media`, `--image-analysis llm`, or `--download-remote direct`.
- Secrets come from env, `scribe-md.toml` / `doc-to-md.toml`, or CLI flags — never embed tokens.
- Routing details: `references/cheatsheet.md`. Extractor traps: `references/format_notes.md`.

## Tests

```
python scripts/self_test.py
```
