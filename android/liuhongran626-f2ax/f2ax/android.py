"""Static Android XML resources and source references. Never executes a build."""
from collections import defaultdict
from functools import lru_cache
import os
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from zipfile import ZipFile

IGNORE = {"build", "out", "target", "node_modules", "generated", "dist", "__pycache__"}
RESOURCE = re.compile(r"^(?:(.*?)/)?(?:src/main/)?res/([^/]+)/([^/]+)\.xml$")
ANDROID = "{http://schemas.android.com/apk/res/android}"
TOOLS = "{http://schemas.android.com/tools}"
LIMIT = 8 * 1024 * 1024


def project_files(root):
    for parent, dirs, files in os.walk(root, followlinks=False):
        base = Path(parent)
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in IGNORE
                         and not (base / d).is_symlink())
        for name in sorted(files):
            if not name.endswith((".java", ".kt", ".xml")):
                continue
            path = base / name
            if not path.is_symlink() and path.is_file():
                yield path, path.relative_to(root).as_posix()


class Index:
    def __init__(self, root, locale="", archives=()):
        self.values = defaultdict(lambda: defaultdict(dict))
        self.root = root.resolve()
        self.layouts = []
        self.sources = []
        self.invalid = 0
        self.skipped = 0
        self.locale = locale
        for path, name in project_files(root):
            if path.stat().st_size > LIMIT:
                self.skipped += 1
                continue
            if name.endswith((".java", ".kt")):
                self.sources.append((path, name))
                continue
            match = RESOURCE.fullmatch(name.removeprefix("src/main/"))
            if not match:
                continue
            module, kind, _ = match.groups()
            if module and re.search(r"(?:^|/)src/[^/]+$", module):
                continue
            if kind in {"layout", "values", "values-" + locale}:
                self._read(path.read_bytes(), name, module or ".", kind)
        for index, archive in enumerate(archives):
            # Read value XML only, in memory. Never extract or load compiled classes.
            total = 0
            with ZipFile(archive) as z:
                for entry in z.infolist():
                    parts = entry.filename.split("/")
                    if len(parts) != 3 or parts[0] != "res" or not parts[2].endswith(".xml"):
                        continue
                    if parts[1] not in ("values", "values-" + locale):
                        continue
                    total += entry.file_size
                    if entry.file_size > LIMIT or total > LIMIT * 4:
                        raise ValueError("AAR resource size exceeds limit")
                    self._read(z.read(entry), entry.filename, f"@aar:{index}", parts[1])
        self.find = lru_cache(maxsize=8192)(self._find)

    def _read(self, body, name, module, kind):
        try:
            if b"<!DOCTYPE" in body.upper():
                raise ValueError("DTD not supported")
            root = ET.fromstring(body)
        except (ET.ParseError, ValueError, LookupError):
            self.invalid += 1
            return
        if kind == "layout":
            self.layouts.append((name, module, root))
            return
        for elem in root:
            tag = elem.get("type", elem.tag)
            key = elem.get("name")
            if not key or tag not in {"string", "style", "color", "dimen", "integer", "bool"}:
                continue
            if tag == "style":
                parent = elem.get("parent", key.rpartition(".")[0])
                values = {item.get("name").split(":")[-1]: (item.text or "").strip()
                          for item in elem if item.tag == "item" and item.get("name")}
                value = (parent, values)
            else:
                value = "".join(elem.itertext()).strip()
            slot = self.values[f"@{tag}/{key}"][module]
            if kind in slot and slot[kind] != value:
                value = None
            slot[kind] = value

    def _find(self, module, key):
        by_module = self.values.get(key, {})
        # An ambiguous global definition is never resolved by filesystem order.
        selected = [by_module[module]] if module in by_module else list(by_module.values())
        values = [x.get("values-" + self.locale, x.get("values")) for x in selected]
        if values and all(x == values[0] for x in values):
            return values[0]
        return None

    def resolve(self, module, value):
        visited = set()
        while value.startswith("@") and value not in visited and len(visited) < 24:
            visited.add(value)
            resolved = self.find(module, value)
            if not isinstance(resolved, str):
                break
            value = resolved
        return value

    def props(self, module, elem):
        attrs = {k.rsplit("}", 1)[-1]: v for k, v in elem.attrib.items()
                 if not k.startswith(TOOLS) and k != "class"}
        style, seen = attrs.get("style", ""), set()
        while style and style not in seen and len(seen) < 20:
            seen.add(style)
            resource = self.find(module, style)
            if not isinstance(resource, tuple):
                break
            parent, inherited = resource
            for k, v in inherited.items():
                attrs.setdefault(k, v)
            style = parent if not parent or parent.startswith("@") else "@style/" + parent
        return {k: self.resolve(module, v) for k, v in attrs.items()}

    def widgets(self, layout):
        _, module, root = layout
        def descend(elem, path):
            if elem.tag in {"data", "variable", "import", "requestFocus", "tag"}:
                return
            attrs = self.props(module, elem)
            if attrs.get("visibility") in ("invisible", "gone"):
                return
            if elem.tag not in {"layout", "merge"}:
                yield {"class": elem.get("class", elem.tag), "xml_path": path, "props": attrs}
            for i, child in enumerate(elem):
                yield from descend(child, f"{path}/{i}")
        return list(descend(root, "0"))

    def references(self, name):
        stem = Path(name).stem
        owners = {module for layout, module, _ in self.layouts if Path(layout).stem == stem}
        module = next(module for layout, module, _ in self.layouts if layout == name)
        binding = "".join(w[:1].upper() + w[1:] for w in stem.split("_")) + "Binding"
        rx = re.compile(r"(?:R\.layout\." + re.escape(stem) + r"\b|\b" +
                        re.escape(binding) + r"\b)")
        refs = []
        for file, rel in self.sources:
            if len(owners) > 1 and rel.split("/src/", 1)[0] != module:
                continue
            body = file.read_text(encoding="utf-8", errors="replace")
            if stem not in body and binding not in body:
                continue
            for n, line in enumerate(body.splitlines(), 1):
                if not line.strip().startswith(("//", "*", "/*")) and rx.search(line):
                    refs.append({"file": rel, "line": n})
                    if len(refs) == 16:
                        return refs
        return refs

    def summary(self):
        return {"layouts": len(self.layouts), "source_files": len(self.sources),
                "resource_keys": len(self.values), "invalid_xml": self.invalid,
                "skipped_large_files": self.skipped}
