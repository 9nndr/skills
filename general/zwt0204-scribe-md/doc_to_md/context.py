#!/usr/bin/env python3
"""context.py — on-demand context extractor (page/chunk level), single-file.

Adapted from RAG-Anything's modalprocessors.ContextExtractor, stripped of
lightrag/multimodal dependencies for the self-contained doc-to-md skill.

Purpose: when the host agent reorganizes extracted text into Markdown
(SKILL.md Step 3) and is unsure about a heading level / table boundary,
it can ask for a bounded window of SURROUNDING content items instead of
re-reading the whole document. This implements that windowing:

  - page mode:   items whose `page_idx` falls within [cur-window, cur+window+1)
  - chunk mode:  items by list index within [cur-window, cur+window+1)
  - token mode:  a truncated tail/head of plain text (fallback)

Inputs are the `content_items` returned by mineru_tool.py (each item has
type/page_idx/text_level/text/captions) or the `full_text` from a local run.

CLI:
  python scripts/context.py --content-json <items.json> --index 3 --window 1 [--mode chunk]
  python scripts/context.py --text-json <full.json> --index 12 --window 2
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class ContextConfig:
    context_window: int = 1
    context_mode: str = "page"          # "page" | "chunk" | "token"
    max_context_tokens: int = 2000
    include_headers: bool = True
    include_captions: bool = True
    filter_content_types: List[str] = field(default_factory=lambda: ["text"])


class ContextExtractor:
    """Universal context extractor over MinerU-style content items or plain text."""

    def __init__(self, config: Optional[ContextConfig] = None) -> None:
        self.config = config or ContextConfig()
        self.tokenizer = None  # tiktoken optional; TODO set externally if desired

    def extract_context(
        self,
        content_source: Any,
        current_item_info: Dict[str, Any],
        content_format: str = "auto",
    ) -> str:
        if not content_source and not self.config.context_window:
            return ""
        try:
            if content_format == "minerU" and isinstance(content_source, list):
                return self._extract_from_content_list(content_source, current_item_info)
            if content_format == "text_chunks" and isinstance(content_source, list):
                return self._extract_from_text_chunks(content_source, current_item_info)
            if content_format == "text" and isinstance(content_source, str):
                return self._truncate(self.config, content_source)
            if isinstance(content_source, list):
                return self._extract_from_content_list(content_source, current_item_info)
            if isinstance(content_source, dict):
                return self._truncate(self.config, self._dict_to_text(content_source))
            if isinstance(content_source, str):
                return self._truncate(self.config, content_source)
            return ""
        except Exception as e:
            print(f"[warn] context extraction failed: {e}", file=sys.stderr)
            return ""

    @staticmethod
    def _dict_to_text(d: Dict[str, Any]) -> str:
        for k in ("content", "text"):
            if k in d:
                return str(d[k])
        return "\n".join(str(v) for v in d.values() if isinstance(v, str))

    def _extract_from_content_list(self, items: List[Dict], info: Dict) -> str:
        if self.config.context_mode == "chunk":
            return self._extract_chunk(items, info)
        return self._extract_page(items, info)

    def _extract_page(self, items: List[Dict], info: Dict) -> str:
        cur = info.get("page_idx", 0); w = self.config.context_window
        start, end = max(0, cur - w), cur + w + 1
        out = []
        for it in items:
            pg = it.get("page_idx", 0); tp = it.get("type", "")
            if start <= pg < end and tp in self.config.filter_content_types:
                t = self._text_from_item(it)
                if t and t.strip():
                    out.append(t if pg == cur else f"[Page {pg}] {t}")
        return self._truncate(self.config, "\n".join(out))

    def _extract_chunk(self, items: List[Dict], info: Dict) -> str:
        cur = info.get("index", 0); w = self.config.context_window
        start, end = max(0, cur - w), min(len(items), cur + w + 1)
        out = []
        for i in range(start, end):
            if i == cur:
                continue
            it = items[i]; tp = it.get("type", "")
            if tp in self.config.filter_content_types:
                t = self._text_from_item(it)
                if t and t.strip():
                    out.append(t)
        return self._truncate(self.config, "\n".join(out))

    def _text_from_item(self, item: Dict) -> str:
        tp = item.get("type", "")
        if tp == "text":
            txt = item.get("text", "")
            lvl = item.get("text_level", 0)
            if self.config.include_headers and lvl > 0:
                return f"{'#' * lvl} {txt}"
            return txt
        if tp == "image" and self.config.include_captions:
            caps = item.get("image_caption", [])
            if caps:
                return f"[Image: {', '.join(caps)}]"
        if tp == "table" and self.config.include_captions:
            caps = item.get("table_caption", [])
            if caps:
                return f"[Table: {', '.join(caps)}]"
        return ""

    def _extract_from_text_chunks(self, chunks: List[str], info: Dict) -> str:
        cur = info.get("index", 0); w = self.config.context_window
        start, end = max(0, cur - w), min(len(chunks), cur + w + 1)
        out = []
        for i in range(start, end):
            if i == cur:
                continue
            t = str(chunks[i]).strip()
            if t:
                out.append(t)
        return self._truncate(self.config, "\n".join(out))

    @staticmethod
    def _truncate(cfg: ContextConfig, text: str) -> str:
        if not text:
            return ""
        if len(text) <= cfg.max_context_tokens:   # text chars ~= rough token proxy
            return text
        cut = text[: cfg.max_context_tokens]
        # Prefer sentence / newline boundary in the last 20% to avoid mid-sentence cut
        lp = cut.rfind("."); ln = cut.rfind("\n")
        if lp > len(cut) * 0.8:
            return cut[: lp + 1]
        if ln > len(cut) * 0.8:
            return cut[:ln]
        return cut + "..."


def main() -> int:
    ap = argparse.ArgumentParser(description="on-demand context extractor")
    ap.add_argument("--content-json", help="path to content_items JSON (mineru_tool output)")
    ap.add_argument("--text-json", help="path to full_text JSON (convert_to_md output)")
    ap.add_argument("--index", type=int, default=0)
    ap.add_argument("--page-idx", type=int, default=0)
    ap.add_argument("--window", type=int, default=1)
    ap.add_argument("--mode", choices=["page", "chunk", "token"], default="page")
    ap.add_argument("--types", default="text", help="comma-separated content types to include")
    a = ap.parse_args()

    cfg = ContextConfig(context_window=a.window, context_mode=a.mode,
                        filter_content_types=[t.strip() for t in a.types.split(",")])
    ce = ContextExtractor(cfg)
    info = {"index": a.index, "page_idx": a.page_idx}

    if a.content_json:
        items = json.loads(open(a.content_json, encoding="utf-8").read())
        print(ce.extract_context(items, info, "minerU"))
    elif a.text_json:
        data = json.loads(open(a.text_json, encoding="utf-8").read())
        # convert_to_md returns {"full_text":..., "hints":...}; split into chunks by blank lines
        if isinstance(data, dict) and "full_text" in data:
            chunks = [c for c in data["full_text"].split("\n\n") if c.strip()]
            print(ce.extract_context(chunks, info, "text_chunks"))
        else:
            print(ce.extract_context(data, info, "text"))
    else:
        print("either --content-json or --text-json is required", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
