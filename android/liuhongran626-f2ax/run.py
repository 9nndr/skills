"""F2AX matches a Figma selection to Android Views and generates editable XML layouts."""

import argparse
import getpass
import json
import sys
import tempfile
from pathlib import Path
from zipfile import BadZipFile

from f2ax.ai_mapping import Pipeline, infer
from f2ax.android import Index
from f2ax.design import elements, flatten, read_root, selected_root
from f2ax.figma_input import fetch, link, prepare
from f2ax.layout_xml import render, valid_name
from f2ax.mapper import match
from f2ax.provider import LocalModel

HERE = Path(__file__).resolve().parent


def demo(args):
    examples = HERE / "examples"
    cases = []
    for repo, frame in (("reader", "save"), ("catalog", "save"), ("reader", "unknown")):
        data = match(Index(examples / repo), elements(examples / (frame + ".json")), scale=1.0)
        row = {
            "project": repo,
            "input": frame + ".json",
            "status": data["status"],
            "layout": data["layout"],
        }
        if data["mapping"]:
            widget = data["mapping"][0]
            row.update(
                {
                    "class": widget["class"],
                    "textSize": widget["props"].get("textSize"),
                    "delta_px": data["checks"][0]["delta_px"],
                    "references": data["references"],
                }
            )
        cases.append(row)
    result = {"examples": cases, "px_per_sp": 1}
    if args.generate:
        files = {}
        root = read_root(examples / "reading_card.json")
        for project in ("reader", "catalog"):
            index = Index(examples / project)
            report = match(index, flatten(root), scale=1.0)
            report["input_source"] = "local_json"
            parts = render(index, root, report, "reading_card", 1, 1)
            files.update({project + "/" + path: data for path, data in parts.items()})
        write_bundle(args.generate, files)
        result["output"] = str(args.generate)
    return result


def write_bundle(target, files):
    """Build all files first. Publish only to a new, caller-selected directory."""
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".figma-output-", dir=target.parent) as td:
        stage = Path(td) / "bundle"
        for name, data in files.items():
            dest = stage / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        if target.exists() or target.is_symlink():
            raise ValueError("Refusing to replace an existing directory")
        stage.rename(target)


def selection(args):
    url = args.figma
    if args.input and "://" in args.input:
        url = args.input
    if url:
        key, node = link(url, args.node_id)
        token = None
        if args.ask_token:
            if not sys.stdin.isatty():
                raise ValueError("--ask-token requires an interactive terminal")
            token = getpass.getpass("Figma token (hidden, used once): ")
        return selected_root(fetch(key, node, token), node), "figma_api"
    if args.ask_token:
        raise ValueError("Use --ask-token with --figma in a terminal")
    if args.text:
        if args.node_id or not all(x.strip() for x in args.text):
            raise ValueError("--text expects non-empty labels without --node-id")
        return {
            "type": "FRAME",
            "layoutMode": "VERTICAL",
            "children": [
                {"type": "TEXT", "characters": x.strip(), "id": str(i)}
                for i, x in enumerate(args.text, 1)
            ],
        }, "manual_text"
    if args.input == "-":
        raw = sys.stdin.buffer.read(64 * 1024 * 1024 + 1)
        if len(raw) > 64 * 1024 * 1024:
            raise ValueError("Design exceeds 64 MiB, choose a smaller frame")
        return selected_root(json.loads(raw), args.node_id), "stdin"
    return read_root(Path(args.input), args.node_id), "local_json"


def execute(args):
    if args.demo:
        return demo(args)
    if args.prepare_figma:
        return prepare(args.prepare_figma, args.node_id)
    if not args.repo.is_dir():
        raise ValueError("Choose a valid Android project with --repo")
    index = Index(args.repo.resolve(), args.locale, args.aar)
    if args.layout:
        index.layouts = [layout for layout in index.layouts if layout[0] == args.layout]
        if not index.layouts:
            raise ValueError("--layout must exactly match a project-relative layout path")
    if not index.layouts and not (args.generate or args.xml):
        raise ValueError(
            "No readable Android XML layouts. Choose a View module with --repo. "
            "纯 Compose 工程暂不支持。"
        )
    if args.check:
        return index.summary()
    engine = None
    if args.ai and args.model is None:
        from f2ax.model_settings import default_pipeline

        engine = default_pipeline()
    elif args.ai:
        engine = Pipeline(
            args.model, args.port, args.adapter, base_url=args.base_url, provider=args.provider,
            api_key_env=args.api_key_env, response_model=args.response_model,
        )
    root, source = selection(args)
    design = flatten(root)
    if source == "manual_text":
        for item in design:
            item["id"] = int(item["id"])
    selector = LocalModel(args.model, args.port) if args.model and not args.ai else None
    result = match(index, design, selector, args.px_per_sp)
    if engine is not None:
        infer(index, root, design, result, engine, args.px_per_sp)
    result["input_source"] = source
    if source == "manual_text":
        for row in result["mapping"]:
            row["text_index"] = row.pop("figma_id")
    if args.generate or args.xml:
        name = args.xml.stem if args.xml else (args.name or "figma_screen")
        files = render(
            index,
            root,
            result,
            name,
            args.px_per_dp,
            args.px_per_sp or args.px_per_dp,
            single=bool(args.xml),
        )
        if args.generate:
            write_bundle(args.generate, files)
        else:
            args.xml.parent.mkdir(parents=True, exist_ok=True)
            with args.xml.open("xb") as stream:
                stream.write(files["res/layout/" + name + ".xml"])
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    inputs = cli.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--figma", metavar="URL", help="Read one Figma frame via the official REST API")
    inputs.add_argument(
        "--prepare-figma", metavar="URL", help="Prepare a read-only Figma MCP query offline"
    )
    inputs.add_argument("--input", help="JSON file, single-region directory or - for stdin")
    inputs.add_argument(
        "--text", action="append", help="Visible text from a screenshot, repeat per label"
    )
    inputs.add_argument(
        "--check", action="store_true", help="Count usable Android layouts and resources"
    )
    inputs.add_argument("--settings", action="store_true", help="Open the local model settings page")
    cli.add_argument("--no-browser", action="store_true", help="Print a private settings link instead of opening it")
    inputs.add_argument("--demo", action="store_true", help="Offline comparison using built-in samples")
    cli.add_argument(
        "--repo", type=Path, default=Path.cwd(), help="Android root or module (default: cwd)"
    )
    cli.add_argument("--node-id", help="Select one frame in a file or URL")
    cli.add_argument("--ask-token", action="store_true", help="Prompt once for a token without echo")
    cli.add_argument("--px-per-sp", type=float, help="Explicit design pixels per Android sp")
    cli.add_argument(
        "--ai",
        action="store_true",
        help="Use the saved model for component matching, or supply --model for this run",
    )
    cli.add_argument("--model", help="Model ID for --ai, or optional local tie-breaker without --ai")
    route = cli.add_mutually_exclusive_group()
    route.add_argument("--port", type=int, help="Model server on 127.0.0.1 (default 11434)")
    route.add_argument("--adapter", type=Path, help="Absolute path to a trusted Python bridge for --ai")
    route.add_argument("--base-url", help="Explicit API base including version, e.g. https://gateway.example/v1")
    cli.add_argument(
        "--provider", choices=("openai", "anthropic"),
        help="Wire format with --base-url: OpenAI Chat Completions (default) or Anthropic Messages",
    )
    cli.add_argument("--api-key-env", help="Name of a model key variable for --base-url or --adapter")
    cli.add_argument("--response-model", help="Exact model ID expected when the API resolves an alias")
    cli.add_argument("--locale", default="", help="Values directory qualifier, e.g. zh or zh-rCN")
    cli.add_argument("--aar", action="append", default=[], type=Path, help="Optional local AAR values")
    cli.add_argument("--out", type=Path, help="Also save to a new JSON file")
    outputs = cli.add_mutually_exclusive_group()
    outputs.add_argument(
        "--generate",
        type=Path,
        metavar="NEW_DIR",
        help="Write Android res/ and report.json into a new directory",
    )
    outputs.add_argument(
        "--xml", type=Path, metavar="FILE", help="Write a single new Android layout XML"
    )
    cli.add_argument("--name", help="Resource name for --generate, default figma_screen")
    cli.add_argument("--layout", help="Match only this exact project-relative layout path")
    cli.add_argument("--px-per-dp", type=float, default=1.0, help="Design pixels per dp for generation")
    args = cli.parse_args()
    if args.settings:
        if any(arg not in ("--settings", "--no-browser") for arg in sys.argv[1:]):
            cli.error("Use --settings alone or with --no-browser")
        from f2ax.model_settings import open_settings

        return open_settings(args.no_browser)
    if args.no_browser:
        cli.error("--no-browser requires --settings")
    ai_options = (args.adapter, args.base_url, args.provider, args.api_key_env, args.response_model)
    if args.ai and not args.model and any(o is not None for o in (*ai_options, args.port, args.model)):
        cli.error("Use --ai alone for the saved profile, or specify --model for explicit options")
    if args.port is None:
        args.port = 11434
    if not args.ai and any(option is not None for option in ai_options):
        cli.error("--adapter, --base-url, --provider, --api-key-env and --response-model require --ai")
    if (args.provider is not None or args.response_model is not None) and args.base_url is None:
        cli.error("--provider and --response-model require --base-url")
    if args.api_key_env is not None and args.base_url is None and args.adapter is None:
        cli.error("--api-key-env requires --base-url or --adapter")
    if args.ai and (args.demo or args.check or args.prepare_figma):
        cli.error("For --ai use --input, --text or --figma. The --demo command is offline.")
    if not 0.001 <= args.px_per_dp <= 1000:
        cli.error("Expected a positive finite scale for --px-per-dp")
    if ((args.xml or args.generate) and (args.check or args.prepare_figma)) or (args.demo and args.xml):
        cli.error("Use --generate or --xml with design input, or --demo --generate NEW_DIR")
    if args.name is not None and (not args.generate or args.demo or not valid_name(args.name)):
        cli.error("--name requires --generate with a valid Android resource name")
    if args.xml and (args.xml.suffix != ".xml" or not valid_name(args.xml.stem)):
        cli.error("Use a valid Android layout filename such as reading_card.xml")
    for target in (args.xml, args.generate):
        if target and (target.exists() or target.is_symlink()):
            cli.error("Refusing to overwrite an existing XML or resource directory")
        if (
            target
            and args.out
            and (
                target.resolve() == args.out.resolve()
                or target.resolve() in args.out.resolve().parents
                or args.out.resolve() in target.resolve().parents
            )
        ):
            cli.error("Choose separate XML and JSON output paths")
    if args.px_per_sp is not None and not 0.001 <= args.px_per_sp < 10000:
        cli.error("Expected a positive finite scale for --px-per-sp")
    if args.out and (args.out.exists() or args.out.is_symlink()):
        cli.error("Refusing to overwrite an existing output")
    try:
        result = execute(args)
        encoded = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False)
        if args.out:
            with args.out.open("x", encoding="utf-8") as f:
                f.write(encoded + "\n")
        print(encoded)
    except (ValueError, TypeError, OSError, BadZipFile, EOFError, RecursionError) as err:
        cli.error(str(err))


if __name__ == "__main__":
    main()
