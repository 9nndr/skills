"""Render selected Figma nodes without building the target or fetching remote assets."""

import base64
import json
import math
import re
import struct
from collections import Counter, defaultdict
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

from f2ax.android import ANDROID as A
from f2ax.design import flatten, visible_children, walk
from f2ax.mapper import key_for, ranked

NS = A[1:-1]
ET.register_namespace("android", NS)
IMAGE_TYPES = {"VECTOR", "BOOLEAN_OPERATION", "STAR", "POLYGON", "LINE", "IMAGE"}
SAFE_VISUAL = {
    "background",
    "textSize",
    "textStyle",
    "textColor",
    "textAllCaps",
    "textAppearance",
    "fontFamily",
    "includeFontPadding",
    "gravity",
    "minWidth",
    "minHeight",
    "maxWidth",
    "maxHeight",
    "maxLines",
    "ellipsize",
    "lineSpacingExtra",
    "lineSpacingMultiplier",
    "letterSpacing",
    "scaleType",
    "src",
    "padding",
    "paddingTop",
    "paddingBottom",
    "paddingLeft",
    "paddingRight",
    "paddingStart",
    "paddingEnd",
    "drawableStart",
    "drawableEnd",
    "drawablePadding",
    "singleLine",
    "tint",
    "backgroundTint",
}
UNSAFE_TAGS = {
    "include",
    "ViewStub",
    "merge",
    "layout",
    "fragment",
    "view",
    "ScrollView",
    "WebView",
    "ListView",
    "Spinner",
    "RecyclerView",
    "Space",
    "View",
}
CONTAINER_NAMES = {"LinearLayout", "FrameLayout", "RelativeLayout", "ConstraintLayout"}
INVALID_CHAR = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]")
RESERVED = {
    "abstract",
    "assert",
    "boolean",
    "break",
    "byte",
    "case",
    "catch",
    "char",
    "class",
    "const",
    "continue",
    "default",
    "do",
    "double",
    "else",
    "enum",
    "extends",
    "final",
    "finally",
    "float",
    "for",
    "goto",
    "if",
    "implements",
    "import",
    "instanceof",
    "int",
    "interface",
    "long",
    "native",
    "new",
    "package",
    "private",
    "protected",
    "public",
    "return",
    "short",
    "static",
    "strictfp",
    "super",
    "switch",
    "synchronized",
    "this",
    "throw",
    "throws",
    "transient",
    "try",
    "void",
    "volatile",
    "while",
    "true",
    "false",
    "null",
}


def valid_name(value):
    return bool(re.fullmatch("[a-z][a-z0-9_]{0,79}", value)) and value not in RESERVED


def numeric(value):
    return type(value) in (int, float) and -10000000 <= value <= 10000000 and math.isfinite(value)


def number(value):
    return f"{value:.3f}".rstrip("0").rstrip(".") or "0"


def literal(value):
    if INVALID_CHAR.search(value):
        raise ValueError("Design contains invalid XML characters")
    value = (
        value.replace("\\", "\\\\")
        .replace("\r", "\\r")
        .replace("\n", "\\n")
        .replace("\t", "\\t")
        .replace('"', '\\"')
        .replace("'", "\\'")
    )
    if value.startswith(("@", "?")):
        value = "\\" + value
    # Android trims and collapses whitespace in resource literals unless quoted.
    if value != value.strip() or "  " in value:
        value = '"' + value + '"'
    return value


def color(paints):
    if not isinstance(paints, list):
        return None
    for paint in reversed(paints):
        if not isinstance(paint, dict) or paint.get("visible") is False or paint.get("type") != "SOLID":
            continue
        rgb = paint.get("color")
        if not isinstance(rgb, dict):
            continue
        channels = [rgb.get(c) for c in "rgb"]
        alpha = paint.get("opacity", rgb.get("a", 1))
        if all(numeric(k) and 0 <= k <= 1 for k in [alpha, *channels]):
            return "#" + "".join(
                f"{int(k * 255 + 0.5):02X}" for k in (channels if alpha == 1 else [alpha, *channels])
            )


def xml_bytes(root):
    # One attribute per line for direct use in the Android editor.
    lines = ['<?xml version="1.0" encoding="utf-8"?>']

    def emit(node, level):
        indent = "    " * level
        opening = indent + "<" + node.tag
        if not level:
            opening += ' xmlns:android="' + NS + '"'
        for name, value in node.attrib.items():
            name = name.replace(A, "android:")
            encoded = escape(value, {'"': "&quot;", "\n": "&#10;", "\t": "&#9;", "\r": "&#13;"})
            opening += "\n" + indent + "    " + name + '="' + encoded + '"'
        if len(node):
            lines.append(opening + ">")
            for child in node:
                emit(child, level + 1)
            lines.append(indent + "</" + node.tag + ">")
        else:
            lines.append(opening + " />")

    emit(root, 0)
    data = ("\n".join(lines) + "\n").encode()
    ET.fromstring(data)
    return data


def bounds(node):
    box = node.get("absoluteBoundingBox")
    return box if isinstance(box, dict) else node


def has_image(node):
    return (
        node.get("type") in IMAGE_TYPES
        or "pngBase64" in node
        or any(
            isinstance(p, dict) and p.get("type") == "IMAGE" and p.get("visible") is not False
            for p in node.get("fills", [])
        )
    )


def origin(node, parent):
    child_box, parent_box = bounds(node), bounds(parent)
    if "absoluteBoundingBox" in node:
        pairs = [(child_box.get(k), parent_box.get(k)) for k in ("x", "y")]
        if all(numeric(n) and numeric(p) for n, p in pairs):
            return [n - p for n, p in pairs]
    if numeric(node.get("x")) and numeric(node.get("y")):
        return [node["x"], node["y"]]


def shape_file(fill, stroke, weight, radius, oval):
    shape = ET.Element("shape", {A + "shape": "oval" if oval else "rectangle"})
    ET.SubElement(shape, "solid", {A + "color": fill or "#00000000"})
    if stroke:
        ET.SubElement(shape, "stroke", {A + "width": weight, A + "color": stroke})
    if radius and not oval:
        ET.SubElement(shape, "corners", {A + "radius": radius})
    return xml_bytes(shape)


def raw_bindings(index, result, root):
    """Preserve resource tokens. Extend a page match only with unique same-module controls."""
    layouts = {path: (module, xml) for path, module, xml in index.layouts}
    modules = {module for module, _ in layouts.values()}
    selected = result["layout"]
    scope = layouts[selected][0] if selected else next(iter(modules)) if len(modules) == 1 else None
    raw = {}

    def add(key, path, row):
        source = layouts[path][1]
        for i in row["xml_path"].split("/")[1:]:
            source = source[int(i)]
        raw[str(key)] = (source, dict(row, layout=path))

    for row in result["mapping"]:
        add(row.get("figma_id", row.get("text_index")), row.get("layout", selected), row)

    if scope is not None and result["decision"] != "ai":
        missing = [d for d in flatten(root) if str(d["id"]) not in raw]
        counts = Counter(key_for(d) for d in missing)
        by_key = defaultdict(list)
        if missing:
            for _, path, hits in ranked(index, missing):
                if layouts[path][0] == scope:
                    for key, widgets in hits.items():
                        by_key[key].extend((path, widget) for widget in widgets)
        for d in missing:
            key = key_for(d)
            if counts[key] == 1 and len(by_key[key]) == 1:
                path, widget = by_key[key][0]
                add(d["id"], path, widget)

    # Two cues can designate the same source widget, e.g. an instance and its text.
    # Only collapse them if they describe a single, unambiguous leaf.
    fused = {}
    use = defaultdict(set)
    for id_, (src, _) in raw.items():
        use[src].add(id_)
    for parent in walk([root]):
        kids = visible_children(parent)
        if parent.get("type") not in ("COMPONENT", "INSTANCE") or len(kids) != 1:
            continue
        child = kids[0]
        pid, cid = parent.get("id"), child.get("id")
        if pid in raw and cid in raw and child.get("type") == "TEXT":
            src, row = raw[pid]
            if (
                src is raw[cid][0]
                and use[src] == {pid, cid}
                and not len(src)
                and row["class"].endswith(("Button", "TextView"))
                and row["props"].get("text") == child.get("characters")
            ):
                fused[pid] = child
                use[src].remove(cid)
                del raw[cid]
    for keys in use.values():
        if len(keys) > 1:
            for key in keys:
                raw.pop(key, None)
    # A runtime-only R.string binding proves the text resource, not a widget class.
    known = defaultdict(set)
    for hit in result["resource_evidence"]:
        if (hit["module"] == scope or (not modules and hit["module"] == ".")) and re.fullmatch(
            r"@string/[A-Za-z0-9_.]+", hit["key"]
        ):
            known[hit["text"]].add(hit["key"])
    return raw, fused, {value: next(iter(keys)) for value, keys in known.items() if len(keys) == 1}


class Layout:
    def __init__(self, index, report, root, name, dp, sp, single):
        self.name, self.dp, self.sp, self.single = name, dp, sp, single
        self.bindings, self.fused, self.known = raw_bindings(index, report, root)
        self.files, self.strings, self.ids = {}, {}, set()
        self.warnings, self.applied = [], []
        scopes = {mod for path, mod, _ in index.layouts if not report.get("layout") or path == report["layout"]}
        self.font_module = index.root / next(iter(scopes)) if len(scopes) == 1 else index.root if not scopes else None
        self.font_cache = {}
        self.count = 0
        self.manual = report["input_source"] == "manual_text"
        if self.manual:
            self.warnings.append("仅有文案。按输入顺序生成垂直布局，缺少真实几何和设计样式。")
        if report["status"] == "ambiguous":
            self.warnings.append("匹配存在歧义，未确定的控件使用原生 View。可用 --layout 指定候选。")

    def warn(self, node, message):
        self.warnings.append(f"{node.get('id', '?')} · {message}")

    def unit(self, n, font=False):
        value = n / (self.sp if font else self.dp)
        if abs(value) > 8000000:
            raise ValueError("Dimension exceeds Android resource range")
        return number(value) + ("sp" if font else "dp")

    def make_id(self, node, source):
        old = source.get(A + "id", "") if source is not None else ""
        base = re.sub("[^a-z0-9]+", "_", (node.get("name") or node.get("type") or "view").lower())
        base = base.strip("_")[:35] or "view"
        candidate = old.split("/")[-1] if re.fullmatch(r"@\+?id/[a-z][a-z0-9_]*", old) else ""
        if not candidate or candidate in self.ids:
            candidate = self.name if base == self.name else f"{self.name}_{base}"
            if candidate in self.ids:
                candidate += "_" + str(self.count)
            while candidate in self.ids:
                candidate += "_x"
        self.ids.add(candidate)
        return "@+id/" + candidate

    def string(self, value):
        if value in self.known:
            return self.known[value]
        encoded = literal(value)
        if self.single:
            return encoded
        if value not in self.strings:
            self.strings[value] = f"{self.name}_text_{len(self.strings) + 1}"
        return "@string/" + self.strings[value]

    def background(self, node, out, text):
        fill = None if text else color(node.get("fills"))
        stroke = color(node.get("strokes"))
        radius = node.get("cornerRadius", 0)
        radius = self.unit(radius) if numeric(radius) and radius > 0 else None
        weight = node.get("strokeWeight", 1)
        weight = self.unit(weight if numeric(weight) and weight > 0 else 1)
        oval = node.get("type") == "ELLIPSE"
        if (radius or oval or stroke) and (fill or stroke):
            if not self.single:
                key = f"{self.name}_bg_{self.count}"
                self.files["res/drawable/" + key + ".xml"] = shape_file(
                    fill, stroke, weight, radius, oval
                )
                out.set(A + "background", "@drawable/" + key)
                return
            self.warn(node, "单文件模式省略圆角或描边，可用 --generate 生成 drawable。")
        if fill:
            out.set(A + "background", fill)

    def asset(self, node, out, is_container):
        data = node.get("pngBase64")
        key = A + ("background" if is_container else "src")
        if data is not None and not self.single:
            if not isinstance(data, str) or len(data) > 12 * 1024 * 1024:
                raise ValueError("Embedded PNG exceeds limit or is invalid")
            png = base64.b64decode(data, validate=True)
            if (
                not png.startswith(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR")
                or not png.endswith(b"\x00\x00\x00\x00IEND\xaeB\x60\x82")
                or len(png) < 45
            ):
                raise ValueError("Invalid embedded PNG")
            w, h = struct.unpack(">II", png[16:24])
            if min(w, h) < 1 or w * h > 32000000:
                raise ValueError("Invalid embedded PNG dimensions")
            name = f"{self.name}_image_{self.count}"
            self.files["res/drawable-nodpi/" + name + ".png"] = png
            out.set(key, "@drawable/" + name)
        elif data is not None or key not in out.attrib:
            self.warn(node, "缺少图片资源，保留位置。可用插件附带图片后运行 --generate。")
        if not is_container:
            out.attrib.setdefault(A + "scaleType", "fitCenter")

    def source(self, node, children, text, image):
        pair = self.bindings.get(str(node.get("id")))
        if not pair:
            return None
        src, row = pair
        cls = row["class"]
        simple = cls.rsplit(".", 1)[-1]
        if (
            not re.fullmatch(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*", cls)
            or simple in UNSAFE_TAGS
            or simple in CONTAINER_NAMES
            or len(src)
            or children
            or (
                text
                and row.get("evidence") != "ai"
                and (not row["props"].get("text") or row["props"]["text"] != node["characters"].strip())
            )
            or (image and simple in {"Button", "TextView", "EditText"})
        ):
            self.warn(node, "候选的结构或文本属性不兼容，保留原生结构。")
            return None
        self.applied.append(
            {"node": node["id"], "class": cls, "layout": row["layout"], "xml_path": row["xml_path"]}
        )
        if row.get("evidence") == "ai":
            self.applied[-1]["properties"] = row["properties"]
        return src

    def mapped_properties(self, node, out, source):
        """A model chooses sources only. Values come from parsed project or design data."""
        _, row = self.bindings[str(node["id"])]
        for key, origin in row.get("properties", {}).items():
            attr = A + key
            if origin == "component":
                raw = source.get(attr)
                if raw:
                    out.set(attr, raw)
                else:
                    # Inherited from an existing style, e.g. textSize.
                    out.attrib.pop(attr, None)
                if (
                    key in ("layout_width", "layout_height")
                    and out.get(attr) != "0dp"
                    and "0dp" not in (out.get(A + "layout_width"), out.get(A + "layout_height"))
                ):
                    out.attrib.pop(A + "layout_weight", None)
            elif key in ("layout_width", "layout_height"):
                if out.get(attr) != "0dp" and not node.get(
                    "layoutSizing" + ("Horizontal" if key == "layout_width" else "Vertical")
                ):
                    out.set(attr, self.unit(bounds(node)[key[7:]]))
            elif key == "textStyle":
                weight = node.get("style", {}).get("fontWeight", 400)
                out.set(attr, "bold" if weight >= 600 else "normal")

    def dimensions(self, node, out, source, parent_mode, is_root, kind, text):
        box = bounds(node)
        for axis, size in (("HORIZONTAL", "width"), ("VERTICAL", "height")):
            key = A + "layout_" + size
            sizing = node.get("layoutSizing" + axis.title())
            if not sizing and (
                (axis == parent_mode and node.get("layoutGrow") == 1)
                or (axis != parent_mode and node.get("layoutAlign") == "STRETCH")
            ):
                sizing = "FILL"
            if not sizing and kind in ("HORIZONTAL", "VERTICAL"):
                mode = node.get("primaryAxisSizingMode" if axis == kind else "counterAxisSizingMode")
                sizing = {"AUTO": "HUG", "FIXED": "FIXED"}.get(mode)
            n = box.get(size)
            previous = source.get(key, "") if source is not None else ""
            if sizing == "FILL" and axis == parent_mode:
                value = "0dp"
                out.set(A + "layout_weight", "1")
            elif sizing == "FILL" or (is_root and size == "width" and kind and sizing != "HUG"):
                value = "match_parent"
            elif sizing == "HUG":
                value = "wrap_content"
            elif numeric(n) and n > 0 and (not text or sizing == "FIXED" or parent_mode == "FREE"):
                value = self.unit(n)
            elif (
                re.fullmatch(
                    r"match_parent|wrap_content|@dimen/[a-zA-Z0-9_]+|[0-9.]+(?:dp|dip|px|sp)", previous
                )
                and previous != "0dp"
            ):
                value = previous
            else:
                value = "wrap_content"
            out.set(key, value)

    def project_font(self, family):
        # Restrict lookup to the selected Android module's unqualified main resources.
        if family in self.font_cache:
            return self.font_cache[family]
        stem = re.sub(r"[^a-z0-9]+", "_", family.lower()).strip("_")
        result = None
        if self.font_module and valid_name(stem):
            for folder in ("src/main/res/font", "res/font"):
                for ext in ("xml", "ttf", "otf", "ttc"):
                    file = self.font_module / folder / (stem + "." + ext)
                    if file.is_file() and file.resolve() == file:
                        result = "@font/" + stem
        self.font_cache[family] = result
        return result

    def typography(self, node, out, source):
        value = node["characters"]
        styles = node.get("style") or node.get("styles") or {}
        if not isinstance(styles, dict):
            styles = {}
        existing = source.get(A + "text", "") if source is not None else ""
        if source is not None and self.bindings[str(node["id"])][1]["props"].get("text") != value:
            existing = ""
        if re.fullmatch(r"@(?:android:)?string/[\w.]+", existing) and value == value.strip():
            out.set(A + "text", existing)
        else:
            out.set(A + "text", self.string(value))
        size = styles.get("fontSize", node.get("fontSize"))
        if isinstance(size, str) and re.fullmatch(r"\d{1,5}(?:\.\d+)?px", size):
            size = float(size[:-2])
        if numeric(size) and size > 0:
            # Keep the project's resource/style when it already expresses this size.
            row = self.bindings.get(str(node.get("id")))
            expected = self.unit(size, True)
            if source is None or row[1]["props"].get("textSize") != expected:
                out.set(A + "textSize", expected)
        family = styles.get("fontFamily")
        if isinstance(family, str) and family.strip():
            ref = self.project_font(family)
            if ref:
                out.set(A + "fontFamily", ref)
            elif family in {"sans-serif", "serif", "monospace", "sans-serif-condensed"}:
                out.set(A + "fontFamily", family)
            else:
                self.warn(node, f"目标模块未找到字体 {family[:80]} 的同名 res/font 资源，保留工程字体。")
        line = None
        if styles.get("lineHeightUnit") == "FONT_SIZE_%" and numeric(size) and numeric(styles.get("lineHeightPercentFontSize")):
            line = size * styles["lineHeightPercentFontSize"] / 100
        elif styles.get("lineHeightUnit") == "PIXELS":
            line = styles.get("lineHeightPx")
        if numeric(line) and line > 0:
            out.set(A + "lineHeight", self.unit(line, True))
        if styles.get("textAlignVertical") in {"TOP", "CENTER", "BOTTOM"}:
            out.set(A + "includeFontPadding", "false")
        weight = styles.get("fontWeight")
        if numeric(weight) and weight >= 600:
            out.set(A + "textStyle", "bold")
        fill = color(node.get("fills"))
        if fill:
            out.set(A + "textColor", fill)
        align = {"CENTER": "center_horizontal", "RIGHT": "end", "LEFT": "start"}.get(
            styles.get("textAlignHorizontal")
        )
        vertical = {"TOP": "top", "CENTER": "center_vertical", "BOTTOM": "bottom"}.get(styles.get("textAlignVertical"))
        if (align or vertical) and out.get(A + "gravity") != "center":
            out.set(A + "gravity", (align or "start") + "|" + (vertical or "center_vertical"))
        if out.tag.endswith("Button") and A + "textAllCaps" not in out.attrib:
            out.set(A + "textAllCaps", "false")

    def emit(self, node, parent_mode=None, root=False):
        self.count += 1
        original = node
        inner = self.fused.get(node.get("id"))
        if inner is not None:
            node = dict(
                node,
                children=[],
                characters=inner["characters"],
                style=inner.get("style", {}),
                fills=inner.get("fills", []),
            )
        kids = visible_children(node)
        text = isinstance(node.get("characters"), str) and bool(node["characters"])
        image = has_image(node)
        if node.get("type") in IMAGE_TYPES:
            kids = []  # A vector's path children belong to that asset.
        flow = node.get("layoutMode")
        kind = None
        if kids or (node.get("type") in ("FRAME", "GROUP", "SECTION") and not image):
            automatic = flow in ("HORIZONTAL", "VERTICAL")
            absolute = any(c.get("layoutPositioning") == "ABSOLUTE" for c in kids)
            if automatic and not absolute and node.get("layoutWrap") != "WRAP":
                kind = flow
            elif kids and all(origin(child, node) is not None for child in kids):
                kind = "FREE"
                self.warn(node, "自由定位采用相对父节点的静态偏移，需验证不同屏宽。")
            else:
                kind = flow if automatic else "VERTICAL"
                if kids and not self.manual:
                    self.warn(node, "缺少完整坐标，按可见图层顺序排布。")
        src = self.source(node, kids, text, image)
        if src is not None:
            tag = src.get("class", src.tag)
        elif kind:
            tag = "FrameLayout" if kind == "FREE" else "LinearLayout"
        else:
            tag = "TextView" if text else "ImageView" if image else "View"
        out = ET.Element(tag)
        out.set(A + "id", self.make_id(node, src))
        if src is not None:
            style = src.get("style", "")
            if re.fullmatch(r"@(?:android:)?style/[\w.]+", style):
                out.set("style", style)
            for k, v in src.attrib.items():
                if k.startswith(A) and k[len(A) :] in SAFE_VISUAL and "@{" not in v and "@={" not in v:
                    out.set(k, v)
        self.dimensions(node, out, src, parent_mode, root, kind, text)
        if kind in ("HORIZONTAL", "VERTICAL"):
            out.set(A + "orientation", kind.lower())
            for prop, attr in (
                ("Left", "Start"),
                ("Right", "End"),
                ("Top", "Top"),
                ("Bottom", "Bottom"),
            ):
                value = node.get("padding" + prop)
                if numeric(value) and value > 0:
                    out.set(A + "padding" + attr, self.unit(value))
            horizontal = {"MIN": "start", "CENTER": "center_horizontal", "MAX": "end"}
            vertical = {"MIN": "top", "CENTER": "center_vertical", "MAX": "bottom"}
            primary, counter = node.get("primaryAxisAlignItems"), node.get("counterAxisAlignItems")
            h, v = (primary, counter) if kind == "HORIZONTAL" else (counter, primary)
            gravity = "|".join(g for g in (horizontal.get(h), vertical.get(v)) if g)
            if gravity:
                out.set(A + "gravity", gravity)
        alpha = node.get("opacity")
        if numeric(alpha) and 0 < alpha < 1:
            out.set(A + "alpha", number(alpha))
        if (
            node.get("effects")
            or node.get("rotation")
            or any(
                isinstance(p, dict) and p.get("type") not in ("SOLID", "IMAGE")
                for p in node.get("fills", [])
            )
        ):
            self.warn(node, "存在旋转、效果或非纯色填充，需要检查视觉还原。")
        if inner is not None:
            self.background(original, out, False)
            out.set(A + "gravity", "center")
        elif image and not kind and node.get("pngBase64") is not None and not self.single:
            # Embedded export already includes all vector fills and strokes, including their alpha.
            out.attrib.pop(A + "background", None)
        else:
            self.background(node, out, text)
        if text:
            self.typography(node, out, src)
        if image:
            self.asset(node, out, bool(kind))
        if src is not None:
            self.mapped_properties(node, out, src)
        if tag == "View" and A + "background" not in out.attrib:
            self.warn(node, "无法识别该图层的外观，保留 View 和尺寸。")
        spaced = node.get("primaryAxisAlignItems") == "SPACE_BETWEEN" and not any(
            c.get("layoutGrow") == 1 or (kind and c.get("layoutSizing" + kind.title()) == "FILL")
            for c in kids
        )
        gap = node.get("itemSpacing", 0)
        for i, child in enumerate(kids):
            view = self.emit(child, kind)
            if kind == "FREE":
                x, y = origin(child, node)
                if x:
                    view.set(A + "layout_marginStart", self.unit(x))
                if y:
                    view.set(A + "layout_marginTop", self.unit(y))
            elif i and spaced:
                ET.SubElement(
                    out,
                    "Space",
                    {A + "layout_width": "0dp", A + "layout_height": "0dp", A + "layout_weight": "1"},
                )
            elif i and numeric(gap) and gap:
                side = "Top" if kind == "VERTICAL" else "Start"
                view.set(A + "layout_margin" + side, self.unit(gap))
            out.append(view)
        return out


def render(index, root, report, name, dp, sp, single=False):
    if not valid_name(name):
        raise ValueError("Invalid Android resource name")
    seen = set()
    for i, node in enumerate(walk([root]), 1):
        if i > 6000:
            raise ValueError("Choose a frame with at most 6000 visible nodes")
        for field in (
            "id",
            "name",
            "type",
            "layoutMode",
            "layoutSizingHorizontal",
            "layoutSizingVertical",
            "primaryAxisAlignItems",
            "counterAxisAlignItems",
            "primaryAxisSizingMode",
            "counterAxisSizingMode",
        ):
            if field in node and not isinstance(node[field], str):
                raise ValueError("Expected string for " + field)
        if node.get("id"):
            if node["id"] in seen:
                raise ValueError("Duplicate visible node ID")
            seen.add(node["id"])
        if not isinstance(node.get("fills", []), list):
            raise TypeError("Invalid fills")
        styles = node.get("style") or node.get("styles")
        if isinstance(styles, dict) and not isinstance(styles.get("textAlignHorizontal", ""), str):
            raise TypeError("Invalid horizontal text alignment")
    renderer = Layout(index, report, root, name, dp, sp, single)
    layout = renderer.emit(root, root=True)
    files = renderer.files
    filename = f"res/layout/{name}.xml"
    files[filename] = xml_bytes(layout)
    if renderer.strings:
        strings = ET.Element("resources")
        for value, key in renderer.strings.items():
            ET.SubElement(strings, "string", {"name": key, "formatted": "false"}).text = literal(value)
        ET.indent(strings, space="    ")
        files[f"res/values/{name}_strings.xml"] = (
            ET.tostring(strings, encoding="utf-8", xml_declaration=True) + b"\n"
        )
    report["generation"] = {
        "layout": filename if not single else name + ".xml",
        "mode": "text_outline" if renderer.manual else "design_tree",
        "px_per_dp": dp,
        "px_per_sp": sp,
        "reused": len(renderer.applied),
        "bindings": renderer.applied,
        "view_count": len(list(layout.iter())),
        "files": sorted(files) if not single else [name + ".xml"],
        "warnings": renderer.warnings,
    }
    if not single:
        files["report.json"] = (
            json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        ).encode()
    return files
