"""Install the locally downloaded skill. No network access or third-party packages."""

import argparse
import shutil
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NAME = "f2ax"
FILES = (
    "SKILL.md",
    "README.md",
    "README.en.md",
    "docs/trail-atlas/android.png",
    "docs/trail-atlas/figma.png",
    "examples/trail-atlas/live-selection.json",
    "examples/trail-atlas/ai-report.json",
    "docs/trail-atlas/comparison.png",
    "docs/trail-atlas/comparison.zh-CN.png",
    "examples/trail-atlas/README.md",
    "examples/trail-atlas/android/src/main/res/layout/trail_saved.xml",
    "examples/trail-atlas/android/src/main/res/font/inter.ttf",
    "examples/trail-atlas/android/Inter-OFL.txt",
    "examples/trail-atlas/figma/code.js",
    "examples/trail-atlas/figma/manifest.json",
    "examples/trail-atlas/figma/ui.html",
    "examples/trail-atlas/selection.json",
    "examples/trail-atlas/trail-atlas.svg",
    "examples/trail-atlas/trail_atlas.xml",
    "docs/demo-comparison.svg",
    "docs/build-demo-figure.py",
    "docs/model-settings.png",
    "docs/model-settings.en.png",
    "docs/model-settings-preview.png",
    "docs/model-settings-preview.en.png",
    "docs/usage.md",
    "references/cli.md",
    "agents/openai.yaml",
    "references/figma.md",
    "references/model.md",
    "run.py",
    "f2ax/__init__.py",
    "f2ax/layout_xml.py",
    "f2ax/android.py",
    "f2ax/mapper.py",
    "f2ax/ai_mapping.py",
    "examples/semantic_card.json",
    "examples/reader/library/src/main/res/layout/remove_from_shelf.xml",
    "f2ax/design.py",
    "f2ax/provider.py",
    "f2ax/model_settings.py",
    "f2ax/model_settings_i18n.py",
    "f2ax/model_vault.py",
    "f2ax/model_settings.html",
    "模型设置.command",
    "settings.cmd",
    "f2ax/figma_input.py",
    "figma-export/manifest.json",
    "figma-export/code.js",
    "figma-export/ui.html",
    "examples/reading_card.json",
    "examples/save.json",
    "examples/unknown.json",
    "examples/reader/library/src/main/kotlin/ReadingScreen.kt",
    "examples/reader/library/src/main/res/layout/reading_bar.xml",
    "examples/reader/library/src/main/res/values/theme.xml",
    "examples/catalog/products/feature/src/main/java/Footer.java",
    "examples/catalog/products/feature/src/main/res/layout/footer.xml",
    "examples/catalog/products/feature/src/main/res/layout/remove.xml",
)


def install():
    target = Path.home() / ".agents" / "skills" / NAME
    for name in FILES:
        path = ROOT / name
        if not path.is_file() or path.resolve() != path:
            raise ValueError(f"Missing or indirect package file: {name}")
    if target.exists() or target.is_symlink():
        if target.resolve() == ROOT or (
            not target.is_symlink()
            and all(
                (target / name).is_file()
                and (target / name).resolve() == target.resolve() / name
                and (target / name).read_bytes() == (ROOT / name).read_bytes()
                for name in FILES
            )
        ):
            return target
        raise ValueError(
            f"Existing installation left unchanged: {target}\n"
            "该目录已有不同版本。请先移出并保留备份，再运行安装命令。"
        )
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".install-", dir=target.parent) as td:
        staging = Path(td) / NAME
        for name in FILES:
            dest = staging / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, dest)
            if name.endswith(".command"):
                dest.chmod(0o755)
        staging.rename(target)
    return target


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.parse_args()
    try:
        print(f"F2AX installed at {install()}\n在 Codex 中输入 ${NAME} 跑内置演示")
    except (OSError, ValueError) as error:
        cli.error(str(error))
