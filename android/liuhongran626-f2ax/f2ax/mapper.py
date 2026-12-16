"""Rank layouts by visible text and component IDs. Never assume a missing binding."""
from collections import Counter, defaultdict
import re
import unicodedata

LABELS = ("text", "hint", "contentDescription")


def normalize(value):
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def identity(name):
    return "".join(c for c in normalize(name) if c.isalnum())


def key_for(node):
    if node["text"]:
        return "text", normalize(node["text"])
    return "id", identity(node["name"])


def resource_evidence(index, design):
    """Surface runtime string references separately from proven layout bindings."""
    labels = {normalize(d["text"]) for d in design if d["text"]}
    hits = defaultdict(list)
    if not labels:
        return []
    for key, modules in index.values.items():
        if not key.startswith("@string/"):
            continue
        for module in modules:
            text = index.resolve(module, key)
            if normalize(text) in labels:
                hits[key.split("/", 1)[1]].append(
                    {"key": key, "text": text, "module": module, "references": []})
    if not hits:
        return []
    pattern = re.compile(r"R\.string\.(\w+)")
    for path, rel in index.sources:
        body = path.read_text(encoding="utf-8", errors="replace")
        if "R.string." not in body:
            continue
        for n, line in enumerate(body.splitlines(), 1):
            if line.lstrip().startswith(("//", "/*", "*")):
                continue
            for item in set(pattern.findall(line)):
                for hit in hits.get(item, []):
                    if len(index.values[hit["key"]]) > 1 and not rel.startswith(hit["module"] + "/"):
                        continue
                    if len(hit["references"]) < 12:
                        hit["references"].append({"file": rel, "line": n})
    return [hit for name in sorted(hits) for hit in hits[name]]


def summarize_candidate(candidate):
    score, path, hits = candidate
    controls = []
    seen = set()
    for key in sorted(hits):
        for widget in hits[key]:
            if widget["xml_path"] in seen:
                continue
            seen.add(widget["xml_path"])
            props = widget["props"]
            controls.append({"class": widget["class"], "xml_path": widget["xml_path"],
                             **{k: props[k] for k in ("id", "textSize", *LABELS) if k in props}})
    return {"layout": path, "hits": score, "controls": controls[:16],
            "more_controls": max(0, len(controls)-16)}


def ranked(index, design):
    desired = Counter(key_for(x) for x in design)
    candidates = []
    if not desired:
        return []
    for layout in index.layouts:
        hits = defaultdict(list)
        for widget in index.widgets(layout):
            props = widget["props"]
            keys = {("text", normalize(props[k])) for k in LABELS if props.get(k)
                    and not props[k].startswith(("@", "?"))}
            if props.get("id"):
                keys.add(("id", identity(props["id"].split("/")[-1])))
            for key in keys & desired.keys():
                if key[1]:
                    hits[key].append(widget)
        if hits:
            score = sum(min(desired[k], len(v)) for k, v in hits.items())
            candidates.append((score, layout[0], hits))
    return sorted(candidates, key=lambda c: (-c[0], c[1]))


def typography(design, mapping, scale):
    """Compare declared sizes only, without guessing the device font scale."""
    sizes = {d["id"]: d["font_px"] for d in design if "font_px" in d}
    checks = []
    for widget in mapping:
        key = widget["figma_id"]
        if key not in sizes:
            continue
        value = widget["props"].get("textSize")
        row = {"figma_id": key, "property": "textSize", "design_px": sizes[key],
               "android": value, "status": "unverified"}
        size = re.fullmatch(r"(\d{1,6}(?:\.\d+)?)(sp|px)", value or "")
        if size and (size[2] == "px" or scale is not None):
            pixels = float(size[1]) * (1 if size[2] == "px" else scale)
            delta = round(pixels - sizes[key], 3)
            row.update(status="equal" if delta == 0 else "different", delta_px=delta)
        checks.append(row)
    return checks


def match(index, design, selector=None, scale=None):
    candidates = ranked(index, design)
    result = {"status": "no_match", "decision": "rules", "layout": None,
              "mapping": [], "references": [], "unmapped": [d["id"] for d in design], "checks": [],
              "candidates": [summarize_candidate(c) for c in candidates[:10]],
              "resource_evidence": resource_evidence(index, design)}
    if not candidates:
        return result
    best = [c for c in candidates if c[0] == candidates[0][0]]
    selected = 0
    if len(best) > 1:
        result["status"] = "ambiguous"
        if not selector or len(best) > 10:
            return result
        selected = selector.choose(design, best)
        result["decision"] = "local_model"
        if selected is None:
            return result
    _, path, hits = best[selected]
    count = Counter(key_for(d) for d in design)
    proposals = []
    for d in design:
        key = key_for(d)
        if count[key] == 1 and len(hits.get(key, [])) == 1:
            proposals.append({"figma_id": d["id"], "evidence": key[0], **hits[key][0]})
    usage = Counter(p["xml_path"] for p in proposals)
    mapping = [p for p in proposals if usage[p["xml_path"]] == 1]
    if not mapping:
        result["status"] = "ambiguous"
        return result
    assigned = {item["figma_id"] for item in mapping}
    missing = [d["id"] for d in design if d["id"] not in assigned]
    result.update(status="partial" if missing else "matched", layout=path, mapping=mapping,
                  unmapped=missing, references=index.references(path),
                  checks=typography(design, mapping, scale))
    return result
