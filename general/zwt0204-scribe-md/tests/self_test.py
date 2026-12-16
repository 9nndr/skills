#!/usr/bin/env python3
"""Offline regression checks for the standalone scribe-md skill.

Runs without network access or third-party test frameworks.
"""
from __future__ import annotations

import hashlib
import io
import json
import sys
import tempfile
import types
import zipfile
from pathlib import Path
from types import SimpleNamespace

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from doc_to_md.apply_image_analysis import merge as merge_images
from doc_to_md.apply_video_analysis import merge as merge_videos
from doc_to_md.anydoc_backend import extract_document
from doc_to_md.chunk_markdown import build_rows
from doc_to_md.convert_to_md import process as convert_local
from doc_to_md.config import Settings, as_public_dict, load_settings
from doc_to_md.convert_with_media import MediaConvertError, _inject_mineru_image_markers, convert as convert_with_media
from doc_to_md.llm_client import analyze_image_tasks
from doc_to_md.mineru_tool import _parse_zip
from doc_to_md.pdf_inspector_backend import extract_pdf
from doc_to_md.pptx_to_md import metadata_for as pptx_metadata_for, parse_pptx, render_pptx


def _write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")


def _check_mineru_media(tmp_dir: Path) -> None:
    image_data = b"standalone-skill-test-image"
    digest = hashlib.sha256(image_data).hexdigest()[:16]
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w") as zip_file:
        zip_file.writestr(
            "result/full.md",
            "![Chart](images/a%20b.png \"title\")\n"
            "<img alt=\"Chart copy\" src=\"./images/a b.png\">\n",
        )
        zip_file.writestr("result/images/a b.png", image_data)
    markdown, _, media = _parse_zip(archive.getvalue(), tmp_dir / "media")
    local_link = "media/" + digest + ".png"
    assert len(media) == 1
    assert markdown.count(local_link) == 2
    assert "a%20b.png" not in markdown

    images = [{"name": digest + ".png", "analysis_id": "image-0001"}]
    ordered = _inject_mineru_image_markers(
        "![Architecture](" + local_link + ")\nFigure 1: test caption\n", images
    )
    assert ordered.index(local_link) < ordered.index("Figure 1") < ordered.index("image-analysis")


def _check_analysis_merges(tmp_dir: Path) -> None:
    image_marker = "<!-- doc-to-md:image-analysis id=image-0001 -->"
    image_md = tmp_dir / "images.md"
    image_md.write_text("![A](media/a.png)\n" + image_marker + "\n", encoding="utf-8")
    image_tasks = tmp_dir / "image_tasks.json"
    image_results = tmp_dir / "image_results.json"
    manifest = tmp_dir / "manifest.json"
    _write_json(image_tasks, {"images": [{"id": "image-0001", "marker": image_marker}]})
    _write_json(image_results, {"images": [{"id": "image-0001", "description": "Visible chart", "ocr_text": "Revenue 20%", "operation_summary": "Review growth", "confidence": 0.9}]})
    _write_json(manifest, {"attachments": [{"modality": "image", "asset_id": "image-0001", "source_uri": "media/a.png"}, {"modality": "video", "asset_id": "video-0001", "source_uri": "media/a.mp4"}]})
    image_result = merge_images(image_md, image_tasks, image_results, image_md, strict=True, manifest_path=manifest)
    assert image_result["applied"] == 1
    assert image_result["manifest_updated"] == 1
    assert image_marker not in image_md.read_text(encoding="utf-8")
    image_attachment = json.loads(manifest.read_text(encoding="utf-8"))["attachments"][0]
    assert image_attachment["ocr_text"] == "Revenue 20%"
    assert image_attachment["caption"] == "Visible chart"

    video_marker = "<!-- doc-to-md:video-analysis id=video-0001 -->"
    video_md = tmp_dir / "videos.md"
    video_md.write_text("[Video](media/a.mp4)\n" + video_marker + "\n", encoding="utf-8")
    video_tasks = tmp_dir / "video_tasks.json"
    video_results = tmp_dir / "video_results.json"
    _write_json(video_tasks, {"videos": [{"id": "video-0001", "marker": video_marker}]})
    _write_json(video_results, {"videos": [{"id": "video-0001", "summary": "Visible scene", "transcript": "Narrated steps", "confidence": 0.8}]})
    video_result = merge_videos(video_md, video_tasks, video_results, video_md, strict=True, manifest_path=manifest)
    assert video_result["applied"] == 1
    assert video_result["manifest_updated"] == 1
    assert video_marker not in video_md.read_text(encoding="utf-8")
    video_attachment = json.loads(manifest.read_text(encoding="utf-8"))["attachments"][1]
    assert video_attachment["transcript"] == "Narrated steps"
    final_rows = build_rows(
        image_md.read_text(encoding="utf-8"),
        image_md,
        attachments=json.loads(manifest.read_text(encoding="utf-8"))["attachments"],
    )
    assert final_rows[0]["source_modality"] == "text+image_ocr"
    assert final_rows[0]["attachments"][0]["ocr_text"] == "Revenue 20%"


def _check_pdf_inspector_routing(tmp_dir: Path) -> None:
    source = tmp_dir / "native.pdf"
    source.write_bytes(b"not a real PDF; the module is mocked")

    class Result:
        pdf_type = "text_based"
        confidence = 0.95
        pages_needing_ocr = []
        page_count = 2
        markdown = "# Native PDF\n\nStructured content\n"
        has_encoding_issues = False
        is_complex_layout = True
        pages_with_tables = [1]
        pages_with_columns = [2]

    fake_module = types.SimpleNamespace(detect_pdf=lambda _: Result(), process_pdf=lambda _: Result())
    previous = sys.modules.get("pdf_inspector")
    sys.modules["pdf_inspector"] = fake_module
    try:
        output, route = extract_pdf(source, "auto")
        assert output is not None
        assert output["metadata"]["extraction_method"] == "pdf-inspector"
        assert route["effective"] == "inspector"

        Result.pdf_type = "scanned"
        output, route = extract_pdf(source, "auto")
        assert output is None
        assert route["effective"] == "legacy"
        assert route["reason"] == "requires OCR"
    finally:
        if previous is None:
            del sys.modules["pdf_inspector"]
        else:
            sys.modules["pdf_inspector"] = previous


def _check_anydoc_routing(tmp_dir: Path) -> None:
    source = tmp_dir / "legacy.doc"
    source.write_bytes(b"not a real OLE document; the module is mocked")
    fake_module = types.SimpleNamespace(
        to_markdown=lambda _: "# Legacy document\n\nConverted locally.\n",
        format_from_path=lambda _: "doc",
    )
    previous = sys.modules.get("anydoc")
    sys.modules["anydoc"] = fake_module
    try:
        output, route = extract_document(source, "auto")
        assert output is not None and output["metadata"]["extraction_method"] == "anydoc"
        assert route["effective"] == "anydoc"
        result = convert_local(source, "text", "no", local_engine="auto")
        assert result["metadata"]["local_engine"] == "anydoc"

        fake_module.to_markdown = lambda _: (_ for _ in ()).throw(RuntimeError("fixture failure"))
        output, route = extract_document(source, "auto")
        assert output is None and route["effective"] == "legacy"
    finally:
        if previous is None:
            del sys.modules["anydoc"]
        else:
            sys.modules["anydoc"] = previous


def _check_final_chunks(tmp_dir: Path) -> None:
    markdown = "# Manual\n\nOverview\n\n![Setup](https://example.test/setup.png)\n\n## Setup\n\n" + ("Step details.\n\n" * 50) + "## Troubleshooting\n\nResolution steps.\n"
    rows = build_rows(
        markdown,
        tmp_dir / "manual.md",
        {"format": "docx", "filename": "manual.docx", "media": {"images": 1}},
        max_chars=400,
        account_id="1001",
        shop_id="2001",
        doc_tags="faq, onboarding",
        entity_hints="projects",
        concept_hints="setup",
        attachments=[
            {
                "modality": "image",
                "asset_id": "setup-shot",
                "source_uri": "https://example.test/setup.png",
                "ocr_text": "Save changes",
            },
        ],
    )
    assert len(rows) >= 2
    assert all(
        row["schema"] == "doc-to-md.chunks.v1"
        and row["answer_text"]
        and row["splitter_strategy"] == "markdown"
        for row in rows
    )
    assert rows[0]["base_id"] == "manual" and rows[0]["source_type"] == "docx"
    assert rows[0]["account_id"] == 1001 and rows[0]["shop_id"] == 2001
    assert rows[0]["source_modality"] == "text+image_ocr"
    assert rows[0]["doc_tags"] == ["faq", "onboarding"]
    assert rows[0]["attachments"][0]["asset_id"] == "setup-shot"
    assert rows[0]["attachments"][0]["ocr_text"] == "Save changes"
    assert rows[0]["media_text_already_appended"] is True
    assert any("## Setup" in row["answer_text"] for row in rows)


def _check_pptx_extraction(tmp_dir: Path) -> None:
    source = tmp_dir / "deck.pptx"
    with zipfile.ZipFile(source, "w") as archive:
        archive.writestr(
            "ppt/presentation.xml",
            '<p:presentation xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            '<p:sldIdLst><p:sldId id="256" r:id="rId1"/></p:sldIdLst></p:presentation>',
        )
        archive.writestr(
            "ppt/_rels/presentation.xml.rels",
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Target="slides/slide1.xml" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide"/>'
            '</Relationships>',
        )
        archive.writestr(
            "ppt/slides/slide1.xml",
            '<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
            'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            '<p:cSld><p:spTree>'
            '<p:sp><p:nvSpPr><p:nvPr><p:ph type="title"/></p:nvPr></p:nvSpPr><p:txBody><a:p><a:r><a:t>Quarterly Review</a:t></a:r></a:p></p:txBody></p:sp>'
            '<p:sp><p:txBody><a:p><a:pPr><a:buChar char="•"/></a:pPr><a:r><a:t>Revenue grew</a:t></a:r></a:p></p:txBody></p:sp>'
            '<p:pic><p:blipFill><a:blip r:embed="rIdImage"/></p:blipFill></p:pic>'
            '<p:graphicFrame><a:graphic><a:graphicData><a:tbl><a:tr><a:tc><a:txBody><a:p><a:r><a:t>Metric</a:t></a:r></a:p></a:txBody></a:tc><a:tc><a:txBody><a:p><a:r><a:t>Value</a:t></a:r></a:p></a:txBody></a:tc></a:tr><a:tr><a:tc><a:txBody><a:p><a:r><a:t>Users</a:t></a:r></a:p></a:txBody></a:tc><a:tc><a:txBody><a:p><a:r><a:t>10</a:t></a:r></a:p></a:txBody></a:tc></a:tr></a:tbl></a:graphicData></a:graphic></p:graphicFrame>'
            '<p:sp><p:videoFile r:link="rIdVideo"/></p:sp>'
            '</p:spTree></p:cSld></p:sld>',
        )
        archive.writestr(
            "ppt/slides/_rels/slide1.xml.rels",
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rIdImage" Target="../media/image1.png" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image"/>'
            '<Relationship Id="rIdVideo" Target="../media/video1.mp4" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/video"/>'
            '<Relationship Id="rIdNotes" Target="../notesSlides/notesSlide1.xml" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesSlide"/>'
            '</Relationships>',
        )
        archive.writestr("ppt/media/image1.png", b"fixture-image")
        archive.writestr("ppt/media/video1.mp4", b"fixture-video")
        archive.writestr(
            "ppt/notesSlides/notesSlide1.xml",
            '<p:notes xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
            'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
            '<p:cSld><p:spTree><p:sp><p:txBody><a:p><a:r><a:t>Discuss retention.</a:t></a:r></a:p></p:txBody></p:sp></p:spTree></p:cSld></p:notes>',
        )
    presentation = parse_pptx(source, tmp_dir / "media", include_images=True, include_videos=True)
    text = render_pptx(presentation)
    assert "## Slide 1" in text and "### Quarterly Review" in text
    assert "- Revenue grew" in text and "| Metric | Value |" in text
    assert "Speaker notes" in text and "Discuss retention." in text
    assert len(presentation.images) == 1 and len(presentation.videos) == 1
    assert pptx_metadata_for(presentation, text)["slides"] == 1

    output = tmp_dir / "pptx-unified"
    result = convert_with_media(source, SimpleNamespace(
        out=str(output), with_media="images,videos", mode="text", install_missing="no", max_rows=500,
        no_header=False, delimiter=None, pdf_engine="auto", local_engine="auto", upload_media=False, upload_url="", upload_auth="",
        upload_scene="", upload_field="upload", upload_retries=0, image_analysis="agent", video_analysis="none", video_frames=1,
        transcribe=False, whisper_model="base", download_remote="none", max_download_mb=1, pdf_page_images="none", pdf_max_pages=1, pdf_render_dpi=72,
        layout_fidelity="local", layout_fallback="local", mineru_model="vlm", mineru_language="ch",
        mineru_ocr=False, presentation_engine="local", presentation_fallback="local", emit_chunks=True,
        chunk_max_chars=2000, chunk_base_id="", chunk_doc_id="", chunk_session_id="",
        chunk_source_title="", chunk_source_uri="", chunk_merchant_id="doc_merchant", chunk_brand_id="doc_brand",
        chunk_account_id="", chunk_shop_id="", chunk_source_modality="", chunk_doc_tags="",
        chunk_entity_hints="", chunk_concept_hints="",
    ))
    assert result["metadata"]["presentation_engine"]["effective"] == "local"
    assert result["metadata"]["media"]["images"] == 1
    assert "doc-to-md:image-analysis" in Path(result["markdown"]).read_text(encoding="utf-8")
    assert result["chunks"] and Path(result["chunks"]).is_file()
    manifest = json.loads(Path(result["manifest"]).read_text(encoding="utf-8"))
    assert manifest["attachments"][0]["modality"] == "image"
    [chunk] = [json.loads(line) for line in Path(result["chunks"]).read_text(encoding="utf-8").splitlines()]
    assert chunk["merchant_id"] == "doc_merchant" and chunk["brand_id"] == "doc_brand"
    assert chunk["attachments"][0]["modality"] == "image"


def _check_settings(tmp_dir: Path) -> None:
    config_path = tmp_dir / "doc-to-md.toml"
    config_path.write_text(
        "[mineru]\napi_key = \"file-key\"\nbase_url = \"https://mineru.example\"\n"
        "[llm]\napi_key = \"file-llm\"\nbase_url = \"https://llm.example/v1\"\nmodel = \"vision-1\"\n"
        "[upload]\nurl = \"https://upload.example/file\"\nauth = \"Bearer file\"\nfield = \"file\"\n",
        encoding="utf-8",
    )
    from_file = load_settings(config_path, environ={})
    assert from_file.mineru_api_key == "file-key"
    assert from_file.mineru_base_url == "https://mineru.example"
    assert from_file.llm_model == "vision-1"
    assert from_file.upload_field == "file"
    env = {
        "MINERU_API_KEY": "env-key",
        "DOC_TO_MD_UPLOAD_URL": "https://upload.env/file",
        "OPENAI_API_KEY": "env-llm",
    }
    from_env = load_settings(config_path, environ=env)
    assert from_env.mineru_api_key == "env-key"
    assert from_env.upload_url == "https://upload.env/file"
    assert from_env.llm_api_key == "env-llm"
    public = as_public_dict(from_env)
    assert public["mineru_api_key"] == "***"
    assert public["llm_api_key"] == "***"
    empty = load_settings(environ={})
    assert empty.upload_url == ""
    assert not empty.mineru_configured()
    source = tmp_dir / "needs-upload.docx"
    source.write_bytes(b"placeholder")
    try:
        convert_with_media(source, SimpleNamespace(
            out=str(tmp_dir / "upload-out"), with_media="none", mode="text", install_missing="no",
            max_rows=500, no_header=False, delimiter=None, pdf_engine="auto", local_engine="legacy",
            upload_media=True, upload_url="", upload_auth="", upload_scene="", upload_field="upload",
            upload_retries=0, image_analysis="none", video_analysis="none", video_frames=1,
            transcribe=False, whisper_model="base", download_remote="none", max_download_mb=1,
            pdf_page_images="none", pdf_max_pages=1, pdf_render_dpi=72, layout_fidelity="local",
            layout_fallback="local", mineru_model="vlm", mineru_language="ch", mineru_ocr=False,
            presentation_engine="local", presentation_fallback="local", emit_chunks=False,
        ))
        raise AssertionError("expected upload configuration error")
    except MediaConvertError as exc:
        assert "DOC_TO_MD_UPLOAD_URL" in str(exc)


def _check_llm_image_analysis(tmp_dir: Path) -> None:
    image_path = tmp_dir / "chart.png"
    image_path.write_bytes(b"fixture-image")
    tasks = {"images": [{"id": "image-0001", "local_path": str(image_path)}]}
    payload = {
        "choices": [{
            "message": {
                "content": json.dumps({
                    "description": "A bar chart",
                    "ocr_text": "Q1 10",
                    "operation_summary": "Quarterly bars",
                    "key_elements": ["bars"],
                    "warnings": [],
                    "confidence": 0.8,
                })
            }
        }]
    }

    class FakeResponse:
        def read(self):
            return json.dumps(payload).encode("utf-8")

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    from doc_to_md import llm_client
    previous = llm_client.urllib.request.urlopen
    llm_client.urllib.request.urlopen = lambda request, timeout=0: FakeResponse()
    try:
        results = analyze_image_tasks(tasks, Settings(
            llm_api_key="test-key",
            llm_base_url="https://llm.example/v1",
            llm_model="vision-1",
        ))
    finally:
        llm_client.urllib.request.urlopen = previous
    assert results["images"][0]["id"] == "image-0001"
    assert results["images"][0]["ocr_text"] == "Q1 10"
    assert results["images"][0]["description"] == "A bar chart"


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="doc-to-md-self-test-") as temporary:
        tmp_dir = Path(temporary)
        _check_mineru_media(tmp_dir)
        _check_analysis_merges(tmp_dir)
        _check_pdf_inspector_routing(tmp_dir)
        _check_anydoc_routing(tmp_dir)
        _check_final_chunks(tmp_dir)
        _check_pptx_extraction(tmp_dir)
        _check_settings(tmp_dir)
        _check_llm_image_analysis(tmp_dir)
    print(json.dumps({"ok": True, "checks": 9}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
