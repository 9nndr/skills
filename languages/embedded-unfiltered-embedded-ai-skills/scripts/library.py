"""Shared repository and ownership validation."""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
LIBRARY = "codex-engineering-skills"
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
VERSION = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+")
DIGEST = re.compile(r"[a-f0-9]{64}")
COMPONENT = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.-]*")
DEVICE = re.compile(r"(?i:CON|PRN|AUX|NUL|COM[0-9¹²³]|LPT[0-9¹²³])")
MARKDOWN_LINK = re.compile(r"\]\((<[^>]+>|[^\s)]+)(?:\s+\"[^\"]*\")?\)")
RESOURCE_CODE = re.compile(r"`((?:scripts|references|assets|agents)/[A-Za-z0-9_./-]+\.[A-Za-z0-9_-]+)`")


class Invalid(ValueError):
    """An input cannot be used safely."""


def require(condition, message):
    if not condition:
        raise Invalid(message)


def unique_dict(items):
    result = {}
    for key, value in items:
        require(isinstance(key, str) and key not in result, f"Duplicate or invalid key: {key!r}")
        result[key] = value
    return result


def read_json(path):
    with path.open(encoding="utf-8") as stream:
        return json.load(stream, object_pairs_hook=unique_dict)


def valid_name(name):
    return (isinstance(name, str) and len(name) <= 64 and NAME.fullmatch(name) is not None
            and DEVICE.fullmatch(name) is None)


def valid_release(version):
    return isinstance(version, str) and VERSION.fullmatch(version) is not None


def windows_path_component(part):
    return (not part.endswith((" ", ".")) and not DEVICE.fullmatch(part.split(".")[0].rstrip())
            and all(ord(char) >= 32 and char not in '<>:"/\\|?*' for char in part))


def safe_asset(path):
    return isinstance(path, str) and all(
        COMPONENT.fullmatch(part) and windows_path_component(part)
        for part in path.split("/")
    )


def kind(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return "missing"
    if getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        return "special"
    if stat.S_ISREG(info.st_mode):
        return "file"
    if stat.S_ISDIR(info.st_mode):
        return "directory"
    return "special"


def fingerprint(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest() + (
            "+x" if os.name != "nt" and path.stat().st_mode & 0o111 else ""
        )


def scan_tree(base):
    """Describe ordinary entries without traversing any symlink."""
    require(kind(base) == "directory", f"Expected a real directory: {base}")
    files = {}
    dirs = set()

    def raise_walk_error(error):
        raise error

    for root, subdirs, names in os.walk(base, onerror=raise_walk_error, followlinks=False):
        parent = Path(root)
        require(kind(parent) == "directory", f"Directory changed during scan: {parent}")
        require(len({name.casefold() for name in subdirs + names}) == len(subdirs) + len(names),
                f"Case-insensitive path collision in {parent}")
        for name in sorted(subdirs + names):
            item = parent / name
            key = item.relative_to(base).as_posix()
            entry_type = kind(item)
            if entry_type == "directory":
                dirs.add(key)
            elif entry_type == "file":
                files[key] = fingerprint(item)
            else:
                raise Invalid(f"Symlink or special entry: {item}")
    return files, dirs


def parent_dirs(files):
    return {parent.as_posix() for item in files for parent in PurePosixPath(item).parents
            if parent != PurePosixPath(".")}


def validate_release_manifest(data):
    require(isinstance(data, dict) and set(data) == {"schema", "library", "version", "skills", "profiles"},
            "Invalid repository manifest fields")
    require(type(data["schema"]) is int and data["schema"] == 1
            and data["library"] == LIBRARY and valid_release(data["version"]),
            "Invalid repository schema, library ID or release version")
    names = data["skills"]
    require(isinstance(names, list) and names and all(valid_name(name) for name in names),
            "Invalid skill names in repository manifest")
    require(len(names) == len(set(names)), "Duplicate skill names in repository manifest")
    profiles = data["profiles"]
    require(isinstance(profiles, dict) and {"core", "mcu", "linux", "iot", "complete"} <= profiles.keys(),
            "Missing required profiles")
    for name, entries in profiles.items():
        require(valid_name(name) and isinstance(entries, list) and entries
                and all(valid_name(item) and item in names for item in entries),
                f"Invalid profile: {name}")
        require(len(entries) == len(set(entries)), f"Duplicate entries in profile: {name}")
    require(set(profiles["complete"]) == set(names), "Complete must contain every skill")
    for profile in ("mcu", "linux", "iot"):
        require(set(profiles["core"]) <= set(profiles[profile]), f"{profile} must include core")
    return data


def validate_ownership(data):
    require(isinstance(data, dict) and set(data) == {"schema", "library", "skills"}
            and type(data["schema"]) is int and data["schema"] == 1 and data["library"] == LIBRARY and isinstance(data["skills"], dict),
            "Invalid ownership manifest")
    for name, record in data["skills"].items():
        require(valid_name(name) and isinstance(record, dict) and set(record) == {"version", "files"},
                f"Invalid ownership record: {name}")
        files = record["files"]
        require(valid_release(record["version"]) and isinstance(files, dict) and "SKILL.md" in files,
                f"Invalid installed version or files: {name}")
        for path, digest in files.items():
            require(safe_asset(path) and isinstance(digest, str)
                    and DIGEST.fullmatch(digest.removesuffix("+x")), f"Invalid owned file: {name}/{path}")
        paths = [*files, *parent_dirs(files)]
        require(len({path.casefold() for path in paths}) == len(paths),
                f"Conflicting file paths in record: {name}")
    return data


def validate_skill(folder):
    try:
        import yaml
    except ImportError as exc:
        raise Invalid("PyYAML is required. Install requirements.txt in a virtual environment.") from exc

    class MetadataLoader(yaml.SafeLoader):
        def construct_mapping(self, node, deep=False):
            return unique_dict(self.construct_pairs(node, deep=deep))

    files, dirs = scan_tree(folder)
    require(all(safe_asset(path) for path in files) and dirs == parent_dirs(files),
            f"Invalid asset names or empty resource directories: {folder.name}")
    require("SKILL.md" in files, f"Missing SKILL.md: {folder.name}")
    metadata, body = frontmatter(folder / "SKILL.md")
    try:
        data = yaml.load(metadata, Loader=MetadataLoader)
    except yaml.YAMLError as exc:
        raise Invalid(f"Invalid YAML in {folder.name}: {exc}") from exc
    require(isinstance(data, dict) and data.get("name") == folder.name,
            f"Metadata name must match directory: {folder.name}")
    desc = data.get("description")
    require(isinstance(desc, str) and 0 < len(desc.strip()) <= 1024 and body.strip(),
            f"Missing description or instructions: {folder.name}")
    validate_links(folder / "SKILL.md", body, folder)
    for path in files:
        if path != "SKILL.md" and path.endswith(".md"):
            validate_links(folder / path, (folder / path).read_text(encoding="utf-8"), folder)
    return files


def frontmatter(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    require(bool(lines) and lines[0] == "---" and "---" in lines[1:], f"Missing YAML frontmatter: {path}")
    end = lines.index("---", 1)
    return "\n".join(lines[1:end]), "\n".join(lines[end + 1:])


def validate_links(path, body, boundary):
    inline_resources = RESOURCE_CODE.findall(body)
    resources = [link.strip("<>") for link in MARKDOWN_LINK.findall(body)] + inline_resources
    for resource in resources:
        parsed = urlsplit(resource)
        if parsed.scheme or parsed.netloc:
            continue
        relative = unquote(parsed.path)
        target = (path.parent / relative if relative else path).resolve()
        # Inline script examples can be relative to the skill root from any reference.
        if not target.exists() and resource in inline_resources:
            target = (boundary / relative).resolve()
        require(target.is_relative_to(boundary.resolve()) and target.exists(),
                f"Broken or out-of-scope link in {path}: {resource}")
        if parsed.fragment and target.suffix == ".md":
            require(unquote(parsed.fragment) in markdown_anchors(target.read_text(encoding="utf-8")),
                    f"Broken Markdown anchor in {path}: {resource}")


def markdown_anchors(body):
    anchors = set()
    fenced = None
    for line in body.splitlines():
        fence = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if fence:
            token = fence[1]
            if fenced is None:
                fenced = token
            elif token[0] == fenced[0] and len(token) >= len(fenced):
                fenced = None
            continue
        if fenced:
            continue
        heading = re.match(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$", line)
        if heading:
            slug = re.sub(r"[^\w -]", "", heading[1].lower()).replace(" ", "-")
            anchor = slug
            counter = 1
            while anchor in anchors:
                anchor = f"{slug}-{counter}"
                counter += 1
            anchors.add(anchor)
        anchors.update(re.findall(r"""(?:id|name)=["']([^"']+)["']""", line))
    return anchors


def load_release(root=ROOT):
    manifest = validate_release_manifest(read_json(root / "manifest.json"))
    skill_root = root / "skills"
    require(kind(skill_root) == "directory", "Missing skills directory")
    actual = {path.name for path in skill_root.iterdir()}
    expected = set(manifest["skills"])
    require(actual == expected, f"Skill inventory differs: missing {sorted(expected - actual)}, "
            f"unexpected {sorted(actual - expected)}")
    return manifest, {name: validate_skill(skill_root / name) for name in manifest["skills"]}
