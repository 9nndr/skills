#!/usr/bin/env python3
"""tabular.py - convert CSV/TSV/Excel workbooks into Markdown pipe tables.

CSV/TSV use the csv module. XLSX/XLSM use openpyxl when available, then a
stdlib ZIP/XML fallback for XLSX. Old binary XLS needs the optional xlrd
package. Formula cells use their last calculated values when present.

Markdown shape:
  ## Sheet: <name>
  | col1 | col2 | ...
  |---|---|
  | ... |

Usage:
  python tabular.py data.csv --out out --json
  python tabular.py book.xlsx --out out --max-rows 200 --json
"""
from __future__ import annotations
import argparse, csv, io, json, os, re, sys, zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, List, Tuple

MD_MAXCELL = 200          # truncate a cell longer than this
DEFAULT_MAX_ROWS = 500
TSV_SNIFF_LIMIT = 4096

NS_MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"


def _cell_to_text(v: Any) -> str:
    if v is None: return ""
    s = str(v)
    if len(s) > MD_MAXCELL:
        s = s[:MD_MAXCELL] + "..."
    return s.replace("\n", " ").replace("\r", " ").replace("|", "\\|")


def _escape_header(s: str) -> str:
    return _cell_to_text(s) or " "


def render_table(rows: List[List[Any]], header: bool = True) -> str:
    if not rows: return ""
    ncol = max(len(r) for r in rows)
    if not ncol:
        return ""
    norm = [list(r) + [""] * (ncol - len(r)) for r in rows]
    lines = []
    head = ([_escape_header(c) for c in norm[0]] if header
            else ["Column " + _colnum_name(i) for i in range(ncol)])
    lines.append("| " + " | ".join(head) + " |")
    lines.append("|" + "|".join(["---"] * ncol) + "|")
    for r in (norm[1:] if header else norm):
        lines.append("| " + " | ".join(_cell_to_text(c) for c in r) + " |")
    return "\n".join(lines)


def _sniff_dialect(sample: str) -> str:
    try:
        d = csv.Sniffer().sniff(sample, delimiters=",;\t|")
        return d.delimiter
    except csv.Error:
        return ","


def load_csv(path: Path, delimiter: str = None, max_rows: int = DEFAULT_MAX_ROWS) -> List[List[str]]:
    raw = path.read_text(encoding="utf-8-sig", errors="replace")
    if delimiter is None:
        delimiter = _sniff_dialect(raw[:TSV_SNIFF_LIMIT])
        if delimiter not in (",", "\t", ";", "|"):
            delimiter = ","
    rows = []
    for i, row in enumerate(csv.reader(io.StringIO(raw), delimiter=delimiter)):
        if i >= max_rows: break
        rows.append([c for c in row])
    return rows


def _colnum_name(n: int) -> str:
    out = ""
    n += 1
    while n > 0:
        n, rem = divmod(n - 1, 26)
        out = chr(65 + rem) + out
    return out


def _load_xlsx_openpyxl(path: Path, max_rows: int) -> List[Tuple[str, List[List[Any]]]]:
    import openpyxl
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    out = []
    for ws in wb.worksheets:
        rows = []
        for r_i, row in enumerate(ws.iter_rows(values_only=True)):
            if r_i >= max_rows: break
            rows.append(list(row))
        out.append((ws.title or "Sheet", rows))
    return out


def _q(tag): return "{" + NS_MAIN + "}" + tag


def _shared_strings(zf):
    strings = []
    try:
        root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
    except KeyError:
        return strings
    for si in root.iter(_q("si")):
        # concatenation of all <t> inside the shared string item
        txt = "".join(t.text or "" for t in si.iter(_q("t")))
        strings.append(txt)
    return strings


def _sheet_names(zf):
    """Return ordered list of (sheet_name, target path into zip)."""
    wb = ET.fromstring(zf.read("xl/workbook.xml"))
    rels_root = None
    try:
        rels_root = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
    except KeyError:
        rels_root = None
    rels = {}
    if rels_root is not None:
        for rel in rels_root:
            rid = rel.attrib.get("Id")
            tgt = rel.attrib.get("Target", "")
            if tgt and not tgt.startswith("/"):
                tgt = "xl/" + tgt
            rels[rid] = tgt
    out = []
    sheets_el = wb.find(_q("sheets"))
    if sheets_el is None:
        return out
    for sh in sheets_el.iter(_q("sheet")):
        name = sh.attrib.get("name", "Sheet")
        rid = sh.attrib.get(
            "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
        )
        tgt = rels.get(rid)
        if tgt:
            out.append((name, tgt))
    return out


def _cell_value(node, shared):
    t = node.attrib.get("t", "n")
    v_node = node.find(_q("v"))
    if t == "s":
        idx = int((v_node.text or "0")) if v_node is not None else 0
        return shared[idx] if 0 <= idx < len(shared) else ""
    if t == "inlineStr":
        is_node = node.find(_q("is"))
        if is_node is not None:
            return "".join(tn.text or "" for tn in is_node.iter(_q("t")))
        return ""
    return v_node.text if v_node is not None else ""


def _load_xlsx_stdlib(path, max_rows):
    out = []
    with zipfile.ZipFile(path) as zf:
        shared = _shared_strings(zf)
        for name, tgt in _sheet_names(zf):
            rows = []
            try:
                root = ET.fromstring(zf.read(tgt))
            except KeyError:
                continue
            for r_i, row_el in enumerate(root.iter(_q("row"))):
                if r_i >= max_rows: break
                cells = []
                last_idx = 0
                row_cells = list(row_el.iterfind(_q("c")))
                for c in row_cells:
                    ref = c.attrib.get("r", "")
                    col_idx = _col_index_from_ref(ref)
                    while len(cells) < col_idx:
                        cells.append("")
                    cells.append(_cell_value(c, shared))
                    last_idx = col_idx + 1
                rows.append(cells)
            out.append((name, rows))
    return out


def _col_index_from_ref(ref: str) -> int:
    m = re.match(r"([A-Z]+)\d+", ref)
    if not m: return 0
    letters = m.group(1)
    idx = 0
    for ch in letters:
        idx = idx * 26 + (ord(ch) - 64)
    return idx - 1


def render_sheets(sheets, header_row=True):
    parts = []
    for name, rows in sheets:
        parts.append("## Sheet: " + str(name))
        if not rows:
            parts.append("_(empty sheet)_\n")
            continue
        if header_row:
            body = render_table(rows, header=True)
        else:
            body = render_table(rows, header=False)
        parts.append(body)
        parts.append("")
    out = "\n".join(parts)
    return out


def _load_xls_xlrd(path: Path, max_rows: int) -> List[Tuple[str, List[List[Any]]]]:
    try:
        import xlrd
    except ImportError as exc:
        raise ValueError(
            "Binary .xls requires optional dependency xlrd (pip install xlrd), "
            "or use the MinerU cloud backend."
        ) from exc
    workbook = xlrd.open_workbook(path)
    sheets = []
    for sheet in workbook.sheets():
        row_count = min(sheet.nrows, max_rows)
        rows = [sheet.row_values(index) for index in range(row_count)]
        sheets.append((sheet.name or "Sheet", rows))
    return sheets


def extract_tabular(
    path: Path,
    delimiter: str | None = None,
    max_rows: int = DEFAULT_MAX_ROWS,
    header_row: bool = True,
) -> tuple[str, dict]:
    """Return Markdown plus extraction metadata without creating output files."""
    src = Path(path)
    ext = src.suffix.lower()
    if ext in (".csv", ".tsv", ".txt"):
        delim = delimiter if delimiter else ("\t" if ext == ".tsv" else None)
        sheets = [(src.stem, load_csv(src, delimiter=delim, max_rows=max_rows))]
        method = "stdlib-csv"
    elif ext in (".xlsx", ".xlsm"):
        try:
            sheets = _load_xlsx_openpyxl(src, max_rows)
            method = "openpyxl-xlsx"
        except Exception as openpyxl_error:
            try:
                sheets = _load_xlsx_stdlib(src, max_rows)
                method = "stdlib-xlsx"
            except Exception as stdlib_error:
                raise ValueError(f"Could not read {ext} workbook: {openpyxl_error}") from stdlib_error
    elif ext == ".xls":
        sheets = _load_xls_xlrd(src, max_rows)
        method = "xlrd-xls"
    else:
        raise ValueError("unsupported tabular type: " + ext)

    markdown = render_sheets(sheets, header_row=header_row)
    return markdown, {
        "format": ext.lstrip("."),
        "extraction_method": method,
        "pages_label": "sheets",
        "pages": len(sheets),
        "sheets": len(sheets),
        "rows": sum(len(rows) for _, rows in sheets),
        "max_rows": max_rows,
        "header_row": header_row,
    }


def main():
    ap = argparse.ArgumentParser(description="Convert CSV/TSV/XLSX to Markdown")
    ap.add_argument("path")
    ap.add_argument("--out", "-o", default=".", help="output directory")
    ap.add_argument("--delimiter", default=None, help="for CSV; auto-detected when omitted")
    ap.add_argument("--max-rows", type=int, default=DEFAULT_MAX_ROWS)
    ap.add_argument("--no-header", action="store_true", help="treat first row as data, not header")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    src = Path(args.path)
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    ext = src.suffix.lower()
    try:
        md, metadata = extract_tabular(
            src,
            delimiter=args.delimiter,
            max_rows=args.max_rows,
            header_row=not args.no_header,
        )
    except Exception as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False)); return 2
    md_path = out / (src.stem + ".md")
    md_path.write_text(md, encoding="utf-8")
    info = {"md": str(md_path), **metadata}
    if args.json:
        print(json.dumps(info, ensure_ascii=False))
    else:
        print("sheets=" + str(info["sheets"]) + " rows=" + str(info["rows"]) + " -> " + str(md_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
