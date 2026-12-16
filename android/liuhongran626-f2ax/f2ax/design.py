"""Read a Figma node, a file response or a nodes response, entirely offline."""

import json
import math
import re


def read_root(path, node_id=None):
    if path.is_dir():
        region = sorted(path.glob("regions/*/standard-input.json"))
        if len(region) != 1:
            raise ValueError("Choose one regions/<id>/standard-input.json file")
        path = region[0]
        if any(p.is_symlink() for p in (path, path.parent, path.parent.parent)):
            raise ValueError("Refusing an indirect design input")
    if path.stat().st_size > 64 * 1024 * 1024:
        raise ValueError("Design exceeds 64 MiB, export a smaller node")
    doc = json.loads(path.read_text(encoding="utf-8-sig"))
    return selected_root(doc, node_id)


def visible_children(node):
    children = node.get("children", [])
    if not isinstance(children, list):
        raise TypeError("Expected a node children array")
    return [
        c
        for c in children
        if isinstance(c, dict) and c.get("visible") is not False and c.get("opacity") != 0
    ]


def walk(nodes):
    for node in nodes:
        if isinstance(node, dict) and node.get("visible") is not False and node.get("opacity") != 0:
            yield node
            yield from walk(visible_children(node))


def selected_root(doc, node_id=None):
    if not isinstance(doc, dict):
        raise TypeError("Expected a Figma object")
    entry = doc.get("nodes", doc.get("document", doc))
    if not isinstance(entry, dict):
        raise TypeError("Expected a design node")
    if "type" in entry or "id" in entry:
        roots = [entry]
    else:
        roots = [v.get("document", v) for v in entry.values() if isinstance(v, dict)]

    if node_id:
        roots = [n for n in walk(roots) if n.get("id") == node_id]
    if len(roots) != 1:
        raise ValueError("Choose a unique visible node with --node-id")
    if (
        not isinstance(roots[0], dict)
        or roots[0].get("visible") is False
        or roots[0].get("opacity") == 0
    ):
        raise ValueError("Choose a visible design node")
    return roots[0]


def elements(path, node_id=None):
    return flatten(read_root(path, node_id))


def from_object(doc, node_id=None):
    return flatten(selected_root(doc, node_id))


def flatten(root):
    result = []
    seen = set()
    for n in walk([root]):
        label = n.get("characters") or ""
        name = n.get("name") or ""
        if not isinstance(label, str) or not isinstance(name, str):
            raise TypeError("Expected a text label or a component name")
        if not label.strip() and not (n.get("type") in {"INSTANCE", "COMPONENT"} and name.strip()):
            continue
        key = n.get("id")
        if not isinstance(key, str) or not key or key in seen:
            raise ValueError("Every visible design element must have a distinct node ID")
        seen.add(key)
        bounds = n.get("absoluteBoundingBox") or {}
        item = {"id": key, "text": label.strip(), "name": name.strip()}
        for styles in (n.get("style"), n.get("styles")):
            if not isinstance(styles, dict):
                continue
            size = styles.get("fontSize")
            if isinstance(size, str) and re.fullmatch(r"\d+(?:\.\d+)?px", size):
                size = float(size[:-2])
            if type(size) in (int, float) and 0 < size <= 10000 and math.isfinite(size):
                item["font_px"] = size
                break
        for field in ("width", "height"):
            if isinstance(bounds, dict) and isinstance(bounds.get(field), (int, float)):
                item[field] = bounds[field]
        result.append(item)
    return result
