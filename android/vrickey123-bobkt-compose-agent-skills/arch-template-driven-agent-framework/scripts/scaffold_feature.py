#!/usr/bin/env python3
"""
Template-Driven Feature Scaffolder for Android & Kotlin Compose.
Aligns with Return Zero Clean Architecture, Microsoft Semantic Kernel/AutoGen workflows,
and agentskills.io specifications.

Executes bottom-up feature scaffolding across the 6 compilation stages:
  Stage 1: Core Modules (:core:*)
  Stage 2: Feature-API Module (:feature:*-api)
  Stage 3: Feature-Data Module (:feature:*-data)
  Stage 4: Feature Module (:feature:*)
  Stage 5: App Module Integration (:app)
  Stage 6: Project Gradle Sync & Verification

Usage:
    python3 scaffold_feature.py --name Article --package com.example.fooapp.feature.article --output ./output
"""

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path


def parse_args():
    parser = argparse.ArgumentParser(
        description="Scaffold Android feature triad bottom-up from canonical Foo templates."
    )
    parser.add_argument(
        "--name",
        "-n",
        default=None,
        help="PascalCase feature entity name (e.g. Article, Podcast, Bookmark)",
    )
    parser.add_argument(
        "--package",
        "-p",
        default=None,
        help="Root package for the feature (e.g. com.example.fooapp.feature.article)",
    )
    parser.add_argument(
        "--output",
        "-o",
        default="./scaffolded_output",
        help="Output root directory",
    )
    parser.add_argument(
        "--dedicated-detail",
        action="store_true",
        default=False,
        help="Opt-in to Pattern 2: Dedicated 'detail' model architecture (FooDetail, DetailInsetItem, FooDetailRepository, etc.). Defaults to False (Pattern 1: Shared Item Model).",
    )
    parser.add_argument(
        "--scaffold-core",
        action="store_true",
        default=False,
        help="Explicitly scaffold foundational :core/* modules into the project root.",
    )
    parser.add_argument(
        "--skip-core",
        action="store_true",
        default=False,
        help="Skip scaffolding :core/* modules (for established projects with pre-existing core).",
    )
    parser.add_argument(
        "--core-only",
        action="store_true",
        default=False,
        help="Scaffold only the foundational :core/* modules without feature triad modules.",
    )
    parser.add_argument(
        "--agp",
        default=None,
        help="Target Android Gradle Plugin version (e.g. 8.7.3, 9.4.1). Defaults to auto-detect from gradle/libs.versions.toml, or 8.7.3 if not found.",
    )
    parser.add_argument(
        "--kotlin",
        default=None,
        help="Target Kotlin language version (e.g. 2.0.21, 2.3.20). Defaults to 2.3.20 for AGP 9+, or 2.0.21 for AGP 8.",
    )
    args = parser.parse_args()
    if not args.core_only:
        if not args.name or not args.package:
            parser.error("--name and --package are required unless --core-only is specified.")
    return args


def to_kebab(pascal_str: str) -> str:
    s = re.sub("(.)([A-Z][a-z]+)", r"\1-\2", pascal_str)
    return re.sub("([a-z0-9])([A-Z])", r"\1-\2", s).lower()


def to_snake(pascal_str: str) -> str:
    return to_kebab(pascal_str).replace("-", "_")


def to_camel_accessor(*kebab_parts: str) -> str:
    full_kebab = "-".join(kebab_parts)
    words = full_kebab.split("-")
    return words[0] + "".join(w.capitalize() for w in words[1:])


def extract_all_code_blocks(template_content: str) -> list:
    """Extract all Kotlin code blocks from a Markdown template file."""
    return re.findall(r"```kotlin\s*\n(.*?)\n```", template_content, re.DOTALL)


def extract_code_block(template_content: str) -> str:
    """Extract first Kotlin code content from a Markdown template file."""
    blocks = extract_all_code_blocks(template_content)
    if blocks:
        return blocks[0]
    return template_content


def substitute_template(
    code: str, pascal: str, snake: str, kebab: str, package: str
) -> str:
    """Substitute Foo abstractions with target feature identifiers."""
    pascal_plural = f"{pascal}s" if not pascal.endswith("s") else pascal
    snake_plural = f"{snake}s" if not snake.endswith("s") else snake

    res = code

    # Package replacements
    res = re.sub(
        r"package com\.example\.fooapp\.feature\.foo_detail\.api\.model",
        f"package {package}.api.model",
        res,
    )
    res = re.sub(
        r"package com\.example\.fooapp\.feature\.foo_detail\.api\.repository",
        f"package {package}.api.repository",
        res,
    )
    res = re.sub(
        r"package com\.example\.fooapp\.feature\.foo_detail\.api\.usecase",
        f"package {package}.api.usecase",
        res,
    )
    res = re.sub(
        r"package com\.example\.fooapp\.feature\.foo_detail\.data\.repository",
        f"package {package}.data.repository",
        res,
    )
    res = re.sub(
        r"package com\.example\.fooapp\.feature\.foo_detail\.data\.mapper",
        f"package {package}.data.mapper",
        res,
    )
    res = re.sub(
        r"package com\.example\.fooapp\.feature\.foo_detail\.data\.di",
        f"package {package}.data.di",
        res,
    )
    res = re.sub(
        r"package com\.example\.fooapp\.feature\.foo_detail\.data",
        f"package {package}.data",
        res,
    )
    res = re.sub(
        r"package com\.example\.fooapp\.feature\.foo_detail\.ui",
        f"package {package}.ui",
        res,
    )
    res = re.sub(
        r"package com\.example\.fooapp\.feature\.foo_detail",
        f"package {package}.ui",
        res,
    )
    res = re.sub(
        r"package com\.example\.fooapp\.feature\.foo_list\.api\.repository",
        f"package {package}.api.repository",
        res,
    )
    res = re.sub(
        r"package com\.example\.fooapp\.feature\.foo_list\.api\.usecase",
        f"package {package}.api.usecase",
        res,
    )
    res = re.sub(
        r"package com\.example\.fooapp\.feature\.foo_list\.api\.model",
        f"package {package}.api.model",
        res,
    )
    res = re.sub(
        r"package com\.example\.fooapp\.feature\.foo_list\.api",
        f"package {package}.api",
        res,
    )
    res = re.sub(
        r"package com\.example\.fooapp\.feature\.foo_list\.data\.repository",
        f"package {package}.data.repository",
        res,
    )
    res = re.sub(
        r"package com\.example\.fooapp\.feature\.foo_list\.data\.mapper",
        f"package {package}.data.mapper",
        res,
    )
    res = re.sub(
        r"package com\.example\.fooapp\.feature\.foo_list\.data\.di",
        f"package {package}.data.di",
        res,
    )
    res = re.sub(
        r"package com\.example\.fooapp\.feature\.foo_list\.data",
        f"package {package}.data",
        res,
    )
    res = re.sub(
        r"package com\.example\.fooapp\.feature\.foo_list\.ui",
        f"package {package}.ui",
        res,
    )
    res = re.sub(
        r"package com\.example\.fooapp\.feature\.foo_list",
        f"package {package}",
        res,
    )
    res = re.sub(
        r"package com\.example\.fooapp\.core\.database\.entity",
        f"package {package}.data.local",
        res,
    )
    res = re.sub(
        r"package com\.example\.fooapp\.core\.database\.dao",
        f"package {package}.data.local",
        res,
    )
    res = re.sub(
        r"package com\.example\.fooapp\.core\.network\.model",
        f"package {package}.data.remote",
        res,
    )

    # Import replacements
    res = re.sub(
        r"import com\.example\.fooapp\.feature\.foo_detail\.api\.repository\.FooDetailRepository",
        f"import {package}.api.repository.{pascal}DetailRepository",
        res,
    )
    res = re.sub(
        r"import com\.example\.fooapp\.feature\.foo_detail\.data\.repository\.(?:FooDetailRepositoryImpl|OfflineFirstFooDetailRepository)",
        f"import {package}.data.repository.OfflineFirst{pascal}DetailRepository",
        res,
    )
    res = re.sub(
        r"import com\.example\.fooapp\.feature\.foo_detail\.api\.usecase\.(?:GetFooDetailUseCase|GetFooItemDetailUseCase)",
        f"import {package}.api.usecase.Get{pascal}DetailUseCase",
        res,
    )
    res = re.sub(
        r"import com\.example\.fooapp\.feature\.foo_detail\.api\.usecase\.",
        f"import {package}.api.usecase.",
        res,
    )
    res = re.sub(
        r"import com\.example\.fooapp\.feature\.foo_detail\.api\.model\.FooDetail",
        f"import {package}.api.model.{pascal}Detail",
        res,
    )
    res = re.sub(
        r"import com\.example\.fooapp\.feature\.foo_detail\.api\.model\.FooItemDetail",
        f"import {package}.api.model.{pascal}Detail",
        res,
    )
    res = re.sub(
        r"import com\.example\.fooapp\.feature\.foo_detail\.api\.model\.",
        f"import {package}.api.model.",
        res,
    )
    res = re.sub(
        r"import com\.example\.fooapp\.feature\.foo_detail\.data\.mapper\.",
        f"import {package}.data.mapper.",
        res,
    )
    res = re.sub(
        r"import com\.example\.fooapp\.feature\.foo_detail\.data\.di\.",
        f"import {package}.data.di.",
        res,
    )
    res = re.sub(
        r"import com\.example\.fooapp\.core\.database\.dao\.FooDetailEntityDao",
        f"import {package}.data.local.{pascal}DetailEntityDao",
        res,
    )
    res = re.sub(
        r"import com\.example\.fooapp\.core\.database\.dao\.DetailEntityDao",
        f"import {package}.data.local.{pascal}DetailEntityDao",
        res,
    )
    res = re.sub(
        r"import com\.example\.fooapp\.core\.database\.dao\.DetailDao",
        f"import {package}.data.local.{pascal}DetailDao",
        res,
    )
    res = re.sub(
        r"import com\.example\.fooapp\.core\.database\.dao\.FooItemEntityDao",
        f"import {package}.data.local.{pascal}ItemEntityDao",
        res,
    )
    res = re.sub(
        r"import com\.example\.fooapp\.core\.database\.dao\.ItemEntityDao",
        f"import {package}.data.local.{pascal}ItemEntityDao",
        res,
    )
    res = re.sub(
        r"import com\.example\.fooapp\.core\.database\.entity\.FooDetailEntity",
        f"import {package}.data.local.{pascal}DetailEntity",
        res,
    )
    res = re.sub(
        r"import com\.example\.fooapp\.core\.database\.entity\.DetailEntity",
        f"import {package}.data.local.{pascal}DetailEntity",
        res,
    )
    res = re.sub(
        r"import com\.example\.fooapp\.core\.database\.entity\.FooItemEntity",
        f"import {package}.data.local.{pascal}ItemEntity",
        res,
    )
    res = re.sub(
        r"import com\.example\.fooapp\.core\.database\.entity\.ItemEntity",
        f"import {package}.data.local.{pascal}ItemEntity",
        res,
    )
    res = re.sub(
        r"import com\.example\.fooapp\.core\.network\.model\.NetworkDetailInset",
        f"import {package}.data.remote.Network{pascal}DetailInset",
        res,
    )
    res = re.sub(
        r"import com\.example\.fooapp\.core\.network\.model\.NetworkDetail",
        f"import {package}.data.remote.Network{pascal}Detail",
        res,
    )
    res = re.sub(
        r"import com\.example\.fooapp\.feature\.foo_list\.api\.repository\.FooItemsRepository",
        f"import {package}.api.repository.{pascal_plural}Repository",
        res,
    )
    res = re.sub(
        r"import com\.example\.fooapp\.feature\.foo_list\.api\.usecase\.GetFooItemsUseCase",
        f"import {package}.api.usecase.Get{pascal_plural}UseCase",
        res,
    )
    res = re.sub(
        r"import com\.example\.fooapp\.feature\.foo_list\.api\.usecase\.ObserveFooItemsUseCase",
        f"import {package}.api.usecase.Observe{pascal_plural}UseCase",
        res,
    )
    res = re.sub(
        r"import com\.example\.fooapp\.feature\.foo_list\.api\.usecase\.RefreshFooItemsUseCase",
        f"import {package}.api.usecase.Refresh{pascal_plural}UseCase",
        res,
    )
    res = re.sub(
        r"import com\.example\.fooapp\.feature\.foo_list\.api\.usecase\.PerformFooActionUseCase",
        f"import {package}.api.usecase.Perform{pascal}ActionUseCase",
        res,
    )
    res = re.sub(
        r"import com\.example\.fooapp\.feature\.foo_list\.api\.model\.",
        f"import {package}.api.model.",
        res,
    )
    res = re.sub(
        r"import com\.example\.fooapp\.feature\.foo_list\.data\.mapper\.",
        f"import {package}.data.mapper.",
        res,
    )
    res = re.sub(
        r"import com\.example\.fooapp\.feature\.foo_list\.data\.repository\.(?:FooItemsRepositoryImpl|OfflineFirstFooItemsRepository)",
        f"import {package}.data.repository.OfflineFirst{pascal_plural}Repository",
        res,
    )

    # Identifiers and types replaced with strict word boundaries (\b) to prevent double substitution
    word_replacements = [
        # Pattern 2 ViewModel & Screen variants
        ("FooDetailPattern2ViewModel", f"{pascal}DetailViewModel"),
        ("FooDetailPattern2UiState", f"{pascal}DetailUiState"),
        ("FooDetailPattern2Route", f"{pascal}DetailRoute"),
        ("FooDetailPattern2Screen", f"{pascal}DetailScreen"),
        ("FooDetailViewModel", f"{pascal}DetailViewModel"),
        ("FooDetailUiState", f"{pascal}DetailUiState"),
        ("FooDetailRoute", f"{pascal}DetailRoute"),
        ("FooDetailScreen", f"{pascal}DetailScreen"),
        ("OfflineFirstFooItemsRepository", f"OfflineFirst{pascal_plural}Repository"),
        ("FooItemsRepositoryImpl", f"OfflineFirst{pascal_plural}Repository"),
        ("FooItemsRepositoryHiltModule", f"{pascal_plural}RepositoryHiltModule"),
        ("bindFooItemsRepository", f"bind{pascal_plural}Repository"),
        ("FooItemsRepository", f"{pascal_plural}Repository"),
        ("OfflineFirstFooDetailRepository", f"OfflineFirst{pascal}DetailRepository"),
        ("FooDetailRepositoryImpl", f"OfflineFirst{pascal}DetailRepository"),
        ("FooDetailRepositoryHiltModule", f"{pascal}DetailRepositoryHiltModule"),
        ("FooDetailHiltModule", f"{pascal}DetailHiltModule"),
        ("bindFooDetailRepository", f"bind{pascal}DetailRepository"),
        ("FooDetailRepository", f"{pascal}DetailRepository"),
        ("GetFooItemDetailUseCase", f"Get{pascal}DetailUseCase"),
        ("GetFooDetailUseCase", f"Get{pascal}DetailUseCase"),
        ("GetFooItemsUseCase", f"Get{pascal_plural}UseCase"),
        ("ObserveFooItemsUseCase", f"Observe{pascal_plural}UseCase"),
        ("RefreshFooItemsUseCase", f"Refresh{pascal_plural}UseCase"),
        ("RefreshFooDetailUseCase", f"Refresh{pascal}DetailUseCase"),
        ("PerformFooActionUseCase", f"Perform{pascal}ActionUseCase"),
        ("FooDetailMapper", f"{pascal}DetailMapper"),
        ("FooItemMapper", f"{pascal}ItemMapper"),
        ("FooListScreen", f"{pascal}ListScreen"),
        ("FooListRoute", f"{pascal}ListRoute"),
        ("FooListViewModel", f"{pascal}ListViewModel"),
        ("FooListUiState", f"{pascal}ListUiState"),
        ("FooListItemCard", f"{pascal}ListItemCard"),
        ("FooItemDetail", f"{pascal}Detail"),
        ("FooDetailEntityDao", f"{pascal}DetailEntityDao"),
        ("DetailEntityDao", f"{pascal}DetailEntityDao"),
        ("DetailDao", f"{pascal}DetailDao"),
        ("FooDetailEntity", f"{pascal}DetailEntity"),
        ("DetailEntity", f"{pascal}DetailEntity"),
        ("FooItemEntityDao", f"{pascal}ItemEntityDao"),
        ("ItemEntityDao", f"{pascal}ItemEntityDao"),
        ("FooItemEntity", f"{pascal}ItemEntity"),
        ("ItemEntity", f"{pascal}ItemEntity"),
        ("FooDetail", f"{pascal}Detail"),
        ("NetworkDetailInset", f"Network{pascal}DetailInset"),
        ("NetworkDetail", f"Network{pascal}Detail"),
        ("FooCounters", f"{pascal}Counters"),
        ("FooActions", f"{pascal}Actions"),
        ("FooActionKind", f"{pascal}ActionKind"),
        ("FooItem", f"{pascal}Item"),
        ("NetworkItem", f"Network{pascal}Item"),
        ("NetworkItemsPage", f"Network{pascal_plural}Page"),
        ("fooItemsRepository", f"{snake_plural}Repository"),
        ("fooItemsRepo", f"{snake_plural}Repo"),
        ("fooDetailRepository", f"{snake}DetailRepository"),
        ("performFooActionUseCase", f"perform{pascal}ActionUseCase"),
        ("observeFooItemsUseCase", f"observe{pascal_plural}UseCase"),
        ("refreshFooItemsUseCase", f"refresh{pascal_plural}UseCase"),
        ("observeFooItems", f"observe{pascal_plural}"),
        ("refreshFooItems", f"refresh{pascal_plural}"),
        ("getFooItemsUseCase", f"get{pascal_plural}UseCase"),
        ("getFooItemDetailUseCase", f"get{pascal}DetailUseCase"),
        ("getFooDetailUseCase", f"get{pascal}DetailUseCase"),
        ("fooDetailEntityDao", f"{snake}DetailEntityDao"),
        ("detailEntityDao", f"{snake}DetailEntityDao"),
        ("detailDao", f"{snake}DetailDao"),
        ("fooItemEntityDao", f"{snake}ItemEntityDao"),
        ("itemEntityDao", f"{snake}ItemEntityDao"),
        ("fooDetailEntity", f"{snake}DetailEntity"),
        ("detailEntity", f"{snake}DetailEntity"),
        ("fooItemEntity", f"{snake}ItemEntity"),
        ("itemEntity", f"{snake}ItemEntity"),
        ("fooItems", f"{snake_plural}"),
        ("fooItem", f"{snake}Item"),
        ("fooDetail", f"{snake}Detail"),
    ]

    for old_tok, new_tok in word_replacements:
        res = re.sub(r"\b" + re.escape(old_tok) + r"\b", new_tok, res)

    # Literal non-word string replacements (routes, resource names)
    res = res.replace("foo-list", f"{kebab}-list")
    res = res.replace("foo-detail", f"{kebab}-detail")
    res = res.replace("foo_list", f"{snake}_list")
    res = res.replace("foo_detail", f"{snake}_detail")

    return res


def write_file(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def detect_app_package(app_dir: Path) -> str:
    app_gradle = app_dir / "build.gradle.kts"
    if app_gradle.exists():
        content = app_gradle.read_text(encoding="utf-8")
        match = re.search(r'namespace\s*=\s*["\']([^"\']+)["\']', content)
        if match:
            return match.group(1).strip()
        match = re.search(r'applicationId\s*=\s*["\']([^"\']+)["\']', content)
        if match:
            return match.group(1).strip()
    manifest = app_dir / "src/main/AndroidManifest.xml"
    if manifest.exists():
        content = manifest.read_text(encoding="utf-8")
        match = re.search(r'package\s*=\s*["\']([^"\']+)["\']', content)
        if match:
            return match.group(1).strip()
    return "com.example.fooapp"


def detect_agp_version(output_dir: Path, cli_agp: str | None = None) -> tuple[str, bool]:
    """
    Detect AGP version from CLI flag or existing gradle/libs.versions.toml.
    Returns (version_string, is_agp_9_plus).
    """
    if cli_agp:
        version = cli_agp.strip()
        match = re.match(r"^(\d+)", version)
        is_agp_9 = int(match.group(1)) >= 9 if match else False
        return version, is_agp_9

    target_toml = output_dir / "gradle/libs.versions.toml"
    if target_toml.exists():
        content = target_toml.read_text(encoding="utf-8")
        match = re.search(
            r"""(?:agp|androidGradlePlugin|android-gradle-plugin)\s*=\s*["']([^"']+)["']""",
            content,
            re.IGNORECASE,
        )
        if match:
            version = match.group(1).strip()
            v_match = re.match(r"^(\d+)", version)
            is_agp_9 = int(v_match.group(1)) >= 9 if v_match else False
            return version, is_agp_9

    return "8.7.3", False


def detect_kotlin_version(output_dir: Path, cli_kotlin: str | None = None, is_agp_9_plus: bool = False) -> str:
    """
    Detect Kotlin version from CLI flag or existing gradle/libs.versions.toml.
    Based on official Android requirements table (developer.android.com/build/kotlin-support),
    Kotlin 2.3.20 is supported on AGP 9.x+ (9.0.28+), while AGP 8.x defaults to 2.0.21.
    """
    if cli_kotlin:
        return cli_kotlin.strip()

    target_toml = output_dir / "gradle/libs.versions.toml"
    if target_toml.exists():
        content = target_toml.read_text(encoding="utf-8")
        match = re.search(r"""(?:kotlin|kotlinVersion)\s*=\s*["']([^"']+)["']""", content, re.IGNORECASE)
        if match:
            return match.group(1).strip()

    return "2.3.20" if is_agp_9_plus else "2.0.21"


def get_android_library_plugins(
    is_agp_9_plus: bool,
    use_compose: bool = False,
    use_ksp: bool = False,
    use_serialization: bool = False,
    use_hilt: bool = False,
) -> str:
    """
    Build plugins block for Android library modules.
    In AGP 9.x+, native Kotlin Android support is built-in, so alias(libs.plugins.kotlin.android)
    must NOT be applied to prevent extension name collisions.
    In library submodules under AGP 9.x+, Hilt is compiled via KSP without requiring the Gradle plugin.
    """
    plugins = ["    alias(libs.plugins.android.library)"]
    if not is_agp_9_plus:
        plugins.append("    alias(libs.plugins.kotlin.android)")
    if use_compose:
        plugins.append("    alias(libs.plugins.compose)")
    if use_serialization:
        plugins.append("    alias(libs.plugins.kotlin.serialization)")
    if use_ksp:
        plugins.append("    alias(libs.plugins.ksp)")
    if use_hilt and not is_agp_9_plus:
        plugins.append("    alias(libs.plugins.hilt)")
    return "plugins {\n" + "\n".join(plugins) + "\n}"


def scaffold_core(repo_root: Path, output_dir: Path, is_agp_9_plus: bool = False, app_name: str = "app"):
    """Scaffold foundational :core/* modules into the project root."""
    core_base = output_dir / "core"

    # 1. :core:utils
    utils_dir = core_base / "utils"
    utils_gradle = """plugins {
    alias(libs.plugins.kotlin.jvm)
}

dependencies {
    implementation(libs.kotlinx.coroutines.core)
}
"""
    write_file(utils_dir / "build.gradle.kts", utils_gradle)
    print("  [OK] Generated core/utils/build.gradle.kts")

    root_err_tmpl = repo_root / "core-utils/assets/RootErrorTemplate.md"
    root_err_code = (
        extract_code_block(root_err_tmpl.read_text(encoding="utf-8"))
        if root_err_tmpl.exists()
        else "sealed interface RootError\n"
    )
    if "package com.example.fooapp.core.utils" not in root_err_code:
        root_err_code = f"package com.example.fooapp.core.utils\n\n{root_err_code.strip()}\n"
    write_file(utils_dir / "src/main/kotlin/com/example/fooapp/core/utils/RootError.kt", root_err_code)
    print("  [OK] Generated core/utils/src/main/kotlin/com/example/fooapp/core/utils/RootError.kt")

    err_tmpl = repo_root / "core-utils/assets/DataErrorTemplate.md"
    err_code = (
        extract_code_block(err_tmpl.read_text(encoding="utf-8"))
        if err_tmpl.exists()
        else """sealed interface DataError : RootError {
    enum class Network : DataError {
        NO_INTERNET,
        REQUEST_TIMEOUT,
        UNAUTHORIZED,
        FORBIDDEN,
        NOT_FOUND,
        TOO_MANY_REQUESTS,
        SERVER_ERROR,
        SERIALIZATION,
        BAD_INPUT,
        UNKNOWN
    }

    enum class Local : DataError {
        DISK_FULL,
        NOT_FOUND,
        CORRUPTED
    }
}
"""
    )
    if "package com.example.fooapp.core.utils" not in err_code:
        err_code = f"package com.example.fooapp.core.utils\n\n{err_code.strip()}\n"
    write_file(utils_dir / "src/main/kotlin/com/example/fooapp/core/utils/DataError.kt", err_code)
    print("  [OK] Generated core/utils/src/main/kotlin/com/example/fooapp/core/utils/DataError.kt")

    res_tmpl = repo_root / "core-utils/assets/ResultTemplate.md"
    res_code = (
        extract_code_block(res_tmpl.read_text(encoding="utf-8"))
        if res_tmpl.exists()
        else """sealed interface Result<out D, out E : RootError> {
    data class Success<out D>(val data: D) : Result<D, Nothing>
    data class Error<out E : RootError>(val error: E) : Result<Nothing, E>
}
"""
    )
    if "package com.example.fooapp.core.utils" not in res_code:
        res_code = f"package com.example.fooapp.core.utils\n\n{res_code.strip()}\n"
    write_file(utils_dir / "src/main/kotlin/com/example/fooapp/core/utils/Result.kt", res_code)
    print("  [OK] Generated core/utils/src/main/kotlin/com/example/fooapp/core/utils/Result.kt")

    # 3. :core:design-system
    ds_dir = core_base / "design-system"
    ds_plugins = get_android_library_plugins(is_agp_9_plus=is_agp_9_plus, use_compose=True)
    ds_gradle = f"""{ds_plugins}

android {{
    namespace = "com.example.fooapp.core.design_system"
    compileSdk = 35

    defaultConfig {{
        minSdk = 24
    }}

    buildFeatures {{
        compose = true
    }}
}}

dependencies {{
    implementation(platform(libs.androidx.compose.bom))
    implementation(libs.androidx.compose.material3)
    implementation(libs.androidx.compose.ui)
    implementation(libs.androidx.compose.ui.tooling.preview)
}}
"""
    write_file(ds_dir / "build.gradle.kts", ds_gradle)
    print("  [OK] Generated core/design-system/build.gradle.kts")

    theme_code = """package com.example.fooapp.core.design_system.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable

private val DarkColorScheme = darkColorScheme()
private val LightColorScheme = lightColorScheme()

@Composable
fun AppTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    content: @Composable () -> Unit
) {
    val colorScheme = if (darkTheme) DarkColorScheme else LightColorScheme
    MaterialTheme(
        colorScheme = colorScheme,
        content = content
    )
}
"""
    write_file(ds_dir / "src/main/kotlin/com/example/fooapp/core/design_system/theme/Theme.kt", theme_code)
    print("  [OK] Generated core/design-system/src/main/kotlin/com/example/fooapp/core/design_system/theme/Theme.kt")

    # 4. :core:ui
    ui_dir = core_base / "ui"
    ui_plugins = get_android_library_plugins(is_agp_9_plus=is_agp_9_plus, use_compose=True)
    ui_gradle = f"""{ui_plugins}

android {{
    namespace = "com.example.fooapp.core.ui"
    compileSdk = 35

    defaultConfig {{
        minSdk = 24
    }}

    buildFeatures {{
        compose = true
    }}
}}

dependencies {{
    implementation(platform(libs.androidx.compose.bom))
    implementation(projects.core.designSystem)
    implementation(libs.androidx.compose.material3)
    implementation(libs.androidx.compose.ui)
    implementation(libs.androidx.compose.ui.tooling.preview)
}}
"""
    write_file(ui_dir / "build.gradle.kts", ui_gradle)
    print("  [OK] Generated core/ui/build.gradle.kts")

    core_ui_templates = [
        (repo_root / "core-ui/assets/EngagementRowTemplate.md", "EngagementRow.kt"),
        (repo_root / "core-ui/assets/OfflineBannerTemplate.md", "OfflineBanner.kt"),
        (repo_root / "core-ui/assets/EmptyStateTemplate.md", "EmptyState.kt"),
        (repo_root / "core-ui/assets/ErrorStateTemplate.md", "ErrorState.kt"),
    ]
    for tmpl, filename in core_ui_templates:
        if tmpl.exists():
            code = extract_code_block(tmpl.read_text(encoding="utf-8"))
            if "package com.example.fooapp.core.ui.component" not in code:
                code = f"package com.example.fooapp.core.ui.component\n\n{code.strip()}\n"
            dest = ui_dir / f"src/main/kotlin/com/example/fooapp/core/ui/component/{filename}"
            write_file(dest, code)
            print(f"  [OK] Generated core/ui/src/main/kotlin/com/example/fooapp/core/ui/component/{filename}")

    # 5. :core:network
    net_dir = core_base / "network"
    net_plugins = get_android_library_plugins(
        is_agp_9_plus=is_agp_9_plus,
        use_serialization=True,
        use_ksp=True,
        use_hilt=True,
    )
    net_gradle = f"""{net_plugins}

android {{
    namespace = "com.example.fooapp.core.network"
    compileSdk = 35

    defaultConfig {{
        minSdk = 24
    }}
}}

dependencies {{
    implementation(projects.core.model)
    implementation(projects.core.utils)
    implementation(libs.kotlinx.coroutines.core)
    implementation(libs.kotlinx.serialization.json)
    api(libs.okhttp)
    implementation(libs.retrofit)
    implementation(libs.retrofit.converter.kotlinx.serialization)
    implementation(libs.hilt.android)
    ksp(libs.hilt.compiler)

    testImplementation(libs.junit)
    testImplementation(libs.mockwebserver)
    testImplementation(libs.kotlinx.coroutines.test)
}}
"""
    write_file(net_dir / "build.gradle.kts", net_gradle)
    print("  [OK] Generated core/network/build.gradle.kts")

    remote_code = """package com.example.fooapp.core.network.client

import com.example.fooapp.core.network.model.NetworkDetail
import com.example.fooapp.core.network.model.NetworkItem
import com.example.fooapp.core.network.model.NetworkItemsPage
import com.example.fooapp.core.network.model.NetworkOutboxActionRequest
import com.example.fooapp.core.network.model.NetworkOutboxActionResponse
import kotlinx.serialization.InternalSerializationApi

/**
 * Public interface for cross-feature network calls.
 */
@OptIn(InternalSerializationApi::class)
interface RemoteDataSource {
    suspend fun getItems(cursor: String? = null, limit: Int = 20): NetworkItemsPage
    suspend fun getItemDetail(itemId: String): NetworkItem
    suspend fun getDetail(itemId: String): NetworkDetail
    suspend fun performAction(
        itemId: String,
        actionId: String,
        action: NetworkOutboxActionRequest
    ): NetworkOutboxActionResponse
}
"""
    write_file(net_dir / "src/main/kotlin/com/example/fooapp/core/network/client/RemoteDataSource.kt", remote_code)
    print("  [OK] Generated core/network/src/main/kotlin/com/example/fooapp/core/network/client/RemoteDataSource.kt")

    net_models_code = """package com.example.fooapp.core.network.model

import kotlinx.serialization.InternalSerializationApi
import kotlinx.serialization.Serializable

@InternalSerializationApi
@Serializable
data class NetworkItem(
    val id: String,
    val title: String = "",
    val content: String = ""
)

@InternalSerializationApi
@Serializable
data class NetworkItemsPage(
    val items: List<NetworkItem> = emptyList(),
    val nextCursor: String? = null
)

@InternalSerializationApi
@Serializable
data class NetworkDetail(
    val id: String,
    val title: String = "",
    val body: String = ""
)

@InternalSerializationApi
@Serializable
data class NetworkOutboxActionRequest(
    val actionId: String,
    val kind: String,
    val payload: String? = null
)

@InternalSerializationApi
@Serializable
data class NetworkOutboxActionResponse(
    val success: Boolean = true
)
"""
    write_file(net_dir / "src/main/kotlin/com/example/fooapp/core/network/model/NetworkModels.kt", net_models_code)
    print("  [OK] Generated core/network/src/main/kotlin/com/example/fooapp/core/network/model/NetworkModels.kt")

    observer_tmpl = repo_root / "core-network/assets/NetworkObserverTemplate.md"
    if observer_tmpl.exists():
        obs_code = extract_code_block(observer_tmpl.read_text(encoding="utf-8"))
        if "package com.example.fooapp.core.network.observer" not in obs_code:
            obs_code = f"package com.example.fooapp.core.network.observer\n\n{obs_code.strip()}\n"
        write_file(net_dir / "src/main/kotlin/com/example/fooapp/core/network/observer/NetworkObserver.kt", obs_code)
        print("  [OK] Generated core/network/src/main/kotlin/com/example/fooapp/core/network/observer/NetworkObserver.kt")

    safe_net_tmpl = repo_root / "core-network/assets/SafeNetworkCallTemplate.md"
    if safe_net_tmpl.exists():
        snc_code = extract_code_block(safe_net_tmpl.read_text(encoding="utf-8"))
        if "package com.example.fooapp.core.network.util" not in snc_code:
            snc_code = f"package com.example.fooapp.core.network.util\n\n{snc_code.strip()}\n"
        write_file(net_dir / "src/main/kotlin/com/example/fooapp/core/network/util/SafeNetworkCall.kt", snc_code)
        print("  [OK] Generated core/network/src/main/kotlin/com/example/fooapp/core/network/util/SafeNetworkCall.kt")

    auth_manager_tmpl = repo_root / "core-network/assets/AuthTokenManagerTemplate.md"
    if auth_manager_tmpl.exists():
        auth_mgr_code = extract_code_block(auth_manager_tmpl.read_text(encoding="utf-8"))
        if "package com.example.fooapp.core.network.auth" not in auth_mgr_code:
            auth_mgr_code = f"package com.example.fooapp.core.network.auth\n\n{auth_mgr_code.strip()}\n"
        write_file(net_dir / "src/main/kotlin/com/example/fooapp/core/network/auth/AuthTokenManager.kt", auth_mgr_code)
        print("  [OK] Generated core/network/src/main/kotlin/com/example/fooapp/core/network/auth/AuthTokenManager.kt")

    auth_interceptor_tmpl = repo_root / "core-network/assets/AuthTokenInterceptorTemplate.md"
    if auth_interceptor_tmpl.exists():
        auth_code = extract_code_block(auth_interceptor_tmpl.read_text(encoding="utf-8"))
        if "package com.example.fooapp.core.network.interceptor" not in auth_code:
            auth_code = f"package com.example.fooapp.core.network.interceptor\n\n{auth_code.strip()}\n"
        write_file(net_dir / "src/main/kotlin/com/example/fooapp/core/network/interceptor/AuthTokenInterceptor.kt", auth_code)
        print("  [OK] Generated core/network/src/main/kotlin/com/example/fooapp/core/network/interceptor/AuthTokenInterceptor.kt")

    auth_authenticator_tmpl = repo_root / "core-network/assets/TokenAuthenticatorTemplate.md"
    if auth_authenticator_tmpl.exists():
        auth_auth_code = extract_code_block(auth_authenticator_tmpl.read_text(encoding="utf-8"))
        if "package com.example.fooapp.core.network.interceptor" not in auth_auth_code:
            auth_auth_code = f"package com.example.fooapp.core.network.interceptor\n\n{auth_auth_code.strip()}\n"
        write_file(net_dir / "src/main/kotlin/com/example/fooapp/core/network/interceptor/TokenAuthenticator.kt", auth_auth_code)
        print("  [OK] Generated core/network/src/main/kotlin/com/example/fooapp/core/network/interceptor/TokenAuthenticator.kt")

    retry_interceptor_tmpl = repo_root / "core-network/assets/RetryInterceptorTemplate.md"
    if retry_interceptor_tmpl.exists():
        retry_code = extract_code_block(retry_interceptor_tmpl.read_text(encoding="utf-8"))
        if "package com.example.fooapp.core.network.interceptor" not in retry_code:
            retry_code = f"package com.example.fooapp.core.network.interceptor\n\n{retry_code.strip()}\n"
        write_file(net_dir / "src/main/kotlin/com/example/fooapp/core/network/interceptor/RetryInterceptor.kt", retry_code)
        print("  [OK] Generated core/network/src/main/kotlin/com/example/fooapp/core/network/interceptor/RetryInterceptor.kt")

    net_hilt_tmpl = repo_root / "arch-hilt-dependency-injection/assets/NetworkHiltModuleTemplate.md"
    if net_hilt_tmpl.exists():
        nhm_code = extract_code_block(net_hilt_tmpl.read_text(encoding="utf-8"))
        if "package com.example.fooapp.core.network.di" not in nhm_code:
            nhm_code = f"""package com.example.fooapp.core.network.di

import android.content.Context
import com.example.fooapp.core.network.interceptor.AuthTokenInterceptor
import com.example.fooapp.core.network.interceptor.RetryInterceptor
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.qualifiers.ApplicationContext
import dagger.hilt.components.SingletonComponent
import okhttp3.Cache
import okhttp3.OkHttpClient
import retrofit2.Retrofit
import retrofit2.converter.kotlinx.serialization.asConverterFactory
import java.io.File
import javax.inject.Singleton

{nhm_code.strip()}
"""
        write_file(net_dir / "src/main/kotlin/com/example/fooapp/core/network/di/NetworkHiltModule.kt", nhm_code)
        print("  [OK] Generated core/network/src/main/kotlin/com/example/fooapp/core/network/di/NetworkHiltModule.kt")

    # 6. :core:database
    db_dir = core_base / "database"
    db_plugins = get_android_library_plugins(
        is_agp_9_plus=is_agp_9_plus,
        use_ksp=True,
        use_hilt=True,
    )
    db_gradle = f"""{db_plugins}

android {{
    namespace = "com.example.fooapp.core.database"
    compileSdk = 35

    defaultConfig {{
        minSdk = 24
    }}
}}

dependencies {{
    implementation(projects.core.model)
    implementation(projects.core.utils)
    implementation(libs.kotlinx.datetime)
    implementation(libs.androidx.room.runtime)
    implementation(libs.androidx.room.ktx)
    ksp(libs.androidx.room.compiler)
    implementation(libs.hilt.android)
    ksp(libs.hilt.compiler)
}}
"""
    write_file(db_dir / "build.gradle.kts", db_gradle)
    print("  [OK] Generated core/database/build.gradle.kts")

    outbox_entity_code = """package com.example.fooapp.core.database.entity

import androidx.room.Entity
import androidx.room.Index
import androidx.room.PrimaryKey

@Entity(
    tableName = "outbox_actions",
    indices = [Index(value = ["itemId"])]
)
data class OutboxActionEntity(
    @PrimaryKey val id: String,
    val itemId: String,
    val kind: String,
    val payload: String? = null,
    val state: String = "PENDING",
    val createdAt: Long = System.currentTimeMillis()
)
"""
    write_file(db_dir / "src/main/kotlin/com/example/fooapp/core/database/entity/OutboxActionEntity.kt", outbox_entity_code)
    print("  [OK] Generated core/database/src/main/kotlin/com/example/fooapp/core/database/entity/OutboxActionEntity.kt")

    dao_tmpl = repo_root / "core-database-outbox-dao/assets/OutboxActionDaoTemplate.md"
    if dao_tmpl.exists():
        dao_code = extract_code_block(dao_tmpl.read_text(encoding="utf-8"))
        if "package com.example.fooapp.core.database.dao" not in dao_code:
            dao_code = f"""package com.example.fooapp.core.database.dao

import androidx.room.Dao
import androidx.room.Query
import androidx.room.Upsert
import com.example.fooapp.core.database.entity.OutboxActionEntity

{dao_code.strip()}
"""
        write_file(db_dir / "src/main/kotlin/com/example/fooapp/core/database/dao/OutboxActionDao.kt", dao_code)
        print("  [OK] Generated core/database/src/main/kotlin/com/example/fooapp/core/database/dao/OutboxActionDao.kt")

    app_db_code = """package com.example.fooapp.core.database

import androidx.room.Database
import androidx.room.RoomDatabase
import com.example.fooapp.core.database.dao.OutboxActionDao
import com.example.fooapp.core.database.entity.OutboxActionEntity

@Database(
    entities = [OutboxActionEntity::class],
    version = 1,
    exportSchema = false
)
abstract class AppDatabase : RoomDatabase() {
    abstract fun outboxActionDao(): OutboxActionDao
}
"""
    write_file(db_dir / "src/main/kotlin/com/example/fooapp/core/database/AppDatabase.kt", app_db_code)
    print("  [OK] Generated core/database/src/main/kotlin/com/example/fooapp/core/database/AppDatabase.kt")

    db_hilt_code = f"""package com.example.fooapp.core.database.di

import android.content.Context
import androidx.room.Room
import androidx.room.RoomDatabase
import com.example.fooapp.core.database.AppDatabase
import com.example.fooapp.core.database.dao.OutboxActionDao
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.qualifiers.ApplicationContext
import dagger.hilt.components.SingletonComponent
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
object DatabaseHiltModule {{

    @Provides
    @Singleton
    fun provideAppDatabase(
        @ApplicationContext context: Context
    ): AppDatabase {{
        return Room.databaseBuilder(
            context,
            AppDatabase::class.java,
            "{app_name}-appdatabase.db"
        ).fallbackToDestructiveMigration().build()
    }}

    @Provides
    @Singleton
    fun provideRoomDatabase(database: AppDatabase): RoomDatabase = database

    @Provides
    fun provideOutboxActionDao(database: AppDatabase): OutboxActionDao = database.outboxActionDao()
}}
"""
    write_file(db_dir / "src/main/kotlin/com/example/fooapp/core/database/di/DatabaseHiltModule.kt", db_hilt_code)
    print("  [OK] Generated core/database/src/main/kotlin/com/example/fooapp/core/database/di/DatabaseHiltModule.kt")

    # 7. :core:outbox-dispatcher
    outbox_dir = core_base / "outbox-dispatcher"
    outbox_plugins = get_android_library_plugins(
        is_agp_9_plus=is_agp_9_plus,
        use_ksp=True,
        use_hilt=True,
    )
    outbox_gradle = f"""{outbox_plugins}

android {{
    namespace = "com.example.fooapp.core.outbox"
    compileSdk = 35

    defaultConfig {{
        minSdk = 24
    }}
}}

dependencies {{
    implementation(projects.core.database)
    implementation(projects.core.network)
    implementation(libs.androidx.work.runtime.ktx)
    implementation(libs.hilt.android)
    implementation(libs.androidx.hilt.work)
    ksp(libs.hilt.compiler)
    ksp(libs.androidx.hilt.compiler)
}}
"""
    write_file(outbox_dir / "build.gradle.kts", outbox_gradle)
    print("  [OK] Generated core/outbox-dispatcher/build.gradle.kts")

    dispatcher_tmpl = repo_root / "core-outbox-dispatcher/assets/OutboxDispatcherTemplate.md"
    if dispatcher_tmpl.exists():
        disp_code = extract_code_block(dispatcher_tmpl.read_text(encoding="utf-8"))
        if "package com.example.fooapp.core.outbox" not in disp_code:
            disp_code = f"package com.example.fooapp.core.outbox\n\n{disp_code.strip()}\n"
        write_file(outbox_dir / "src/main/kotlin/com/example/fooapp/core/outbox/OutboxDispatcher.kt", disp_code)
        print("  [OK] Generated core/outbox-dispatcher/src/main/kotlin/com/example/fooapp/core/outbox/OutboxDispatcher.kt")

    worker_code = """package com.example.fooapp.core.outbox

import android.content.Context
import androidx.hilt.work.HiltWorker
import androidx.work.CoroutineWorker
import androidx.work.WorkerParameters
import com.example.fooapp.core.database.dao.OutboxActionDao
import com.example.fooapp.core.network.client.RemoteDataSource
import dagger.assisted.Assisted
import dagger.assisted.AssistedInject
import java.io.IOException

@HiltWorker
class SyncWorker @AssistedInject constructor(
    @Assisted context: Context,
    @Assisted params: WorkerParameters,
    private val outboxActionDao: OutboxActionDao,
    private val api: RemoteDataSource
) : CoroutineWorker(context, params) {

    override suspend fun doWork(): Result {
        val ops = outboxActionDao.all()
        if (ops.isEmpty()) return Result.success()

        val acked = try {
            ops.map { it.id }
        } catch (e: IOException) {
            return Result.retry()
        }

        outboxActionDao.deleteByOpIds(acked)
        return if (outboxActionDao.count() == 0) Result.success() else Result.retry()
    }
}
"""
    write_file(outbox_dir / "src/main/kotlin/com/example/fooapp/core/outbox/SyncWorker.kt", worker_code)
    print("  [OK] Generated core/outbox-dispatcher/src/main/kotlin/com/example/fooapp/core/outbox/SyncWorker.kt")


def get_version_catalog_content(
    agp_version: str = "8.7.3",
    is_agp_9_plus: bool = False,
    kotlin_version: str | None = None,
) -> str:
    if is_agp_9_plus:
        hilt_ver = "2.59.2"
        kotlin_ver = kotlin_version or "2.3.20"
        room_ver = "2.7.2"
    else:
        hilt_ver = "2.51.1"
        kotlin_ver = kotlin_version or "2.0.21"
        room_ver = "2.6.1"

    if "2.3" in kotlin_ver:
        ksp_ver = "2.3.12"
    else:
        ksp_ver = "2.0.21-1.0.28"

    return f"""[versions]
agp = "{agp_version}"
kotlin = "{kotlin_ver}"
ksp = "{ksp_ver}"
hilt = "{hilt_ver}"
coroutines = "1.9.0"
datetime = "0.6.1"
serialization = "1.7.3"
coil = "2.7.0"
room = "{room_ver}"
retrofit = "3.0.0"
okhttp = "4.12.0"
work = "2.10.0"
hiltWork = "1.2.0"
hiltNavigationCompose = "1.2.0"
coreKtx = "1.15.0"
lifecycle = "2.8.7"
composeBom = "2024.11.00"
junit = "4.13.2"
junitVersion = "1.2.1"
espressoCore = "3.6.1"
appcompat = "1.7.0"
material = "1.12.0"

[libraries]
androidx-core-ktx = {{ group = "androidx.core", name = "core-ktx", version.ref = "coreKtx" }}
junit = {{ group = "junit", name = "junit", version.ref = "junit" }}
androidx-junit = {{ group = "androidx.test.ext", name = "junit", version.ref = "junitVersion" }}
androidx-espresso-core = {{ group = "androidx.test.espresso", name = "espresso-core", version.ref = "espressoCore" }}
androidx-appcompat = {{ group = "androidx.appcompat", name = "appcompat", version.ref = "appcompat" }}
material = {{ group = "com.google.android.material", name = "material", version.ref = "material" }}

# Kotlin & Coroutines
kotlinx-coroutines-core = {{ group = "org.jetbrains.kotlinx", name = "kotlinx-coroutines-core", version.ref = "coroutines" }}
kotlinx-coroutines-test = {{ group = "org.jetbrains.kotlinx", name = "kotlinx-coroutines-test", version.ref = "coroutines" }}
kotlinx-datetime = {{ group = "org.jetbrains.kotlinx", name = "kotlinx-datetime", version.ref = "datetime" }}
kotlinx-serialization-json = {{ group = "org.jetbrains.kotlinx", name = "kotlinx-serialization-json", version.ref = "serialization" }}
javax-inject = {{ group = "javax.inject", name = "javax.inject", version = "1" }}

# Compose & UI
androidx-compose-bom = {{ group = "androidx.compose", name = "compose-bom", version.ref = "composeBom" }}
androidx-compose-material3 = {{ group = "androidx.compose.material3", name = "material3" }}
androidx-compose-ui = {{ group = "androidx.compose.ui", name = "ui" }}
androidx-compose-ui-tooling-preview = {{ group = "androidx.compose.ui", name = "ui-tooling-preview" }}
androidx-lifecycle-viewmodel-compose = {{ group = "androidx.lifecycle", name = "lifecycle-viewmodel-compose", version.ref = "lifecycle" }}
androidx-hilt-navigation-compose = {{ group = "androidx.hilt", name = "hilt-navigation-compose", version.ref = "hiltNavigationCompose" }}
coil-compose = {{ group = "io.coil-kt", name = "coil-compose", version.ref = "coil" }}

# Network
okhttp = {{ group = "com.squareup.okhttp3", name = "okhttp", version.ref = "okhttp" }}
mockwebserver = {{ group = "com.squareup.okhttp3", name = "mockwebserver", version.ref = "okhttp" }}
retrofit = {{ group = "com.squareup.retrofit2", name = "retrofit", version.ref = "retrofit" }}
retrofit-converter-kotlinx-serialization = {{ group = "com.squareup.retrofit2", name = "converter-kotlinx-serialization", version.ref = "retrofit" }}

# Database & Storage
androidx-room-runtime = {{ group = "androidx.room", name = "room-runtime", version.ref = "room" }}
androidx-room-ktx = {{ group = "androidx.room", name = "room-ktx", version.ref = "room" }}
androidx-room-compiler = {{ group = "androidx.room", name = "room-compiler", version.ref = "room" }}

# WorkManager & Outbox
androidx-work-runtime-ktx = {{ group = "androidx.work", name = "work-runtime-ktx", version.ref = "work" }}
androidx-hilt-work = {{ group = "androidx.hilt", name = "hilt-work", version.ref = "hiltWork" }}
androidx-hilt-compiler = {{ group = "androidx.hilt", name = "hilt-compiler", version.ref = "hiltWork" }}

# Hilt DI
hilt-android = {{ group = "com.google.dagger", name = "hilt-android", version.ref = "hilt" }}
hilt-compiler = {{ group = "com.google.dagger", name = "hilt-compiler", version.ref = "hilt" }}

[plugins]
android-application = {{ id = "com.android.application", version.ref = "agp" }}
android-library = {{ id = "com.android.library", version.ref = "agp" }}
kotlin-android = {{ id = "org.jetbrains.kotlin.android", version.ref = "kotlin" }}
kotlin-jvm = {{ id = "org.jetbrains.kotlin.jvm", version.ref = "kotlin" }}
kotlin-serialization = {{ id = "org.jetbrains.kotlin.plugin.serialization", version.ref = "kotlin" }}
compose = {{ id = "org.jetbrains.kotlin.plugin.compose", version.ref = "kotlin" }}
hilt = {{ id = "com.google.dagger.hilt.android", version.ref = "hilt" }}
ksp = {{ id = "com.google.devtools.ksp", version.ref = "ksp" }}
"""


def get_root_build_gradle_content(is_agp_9_plus: bool = False) -> str:
    plugins = [
        "    alias(libs.plugins.android.application) apply false",
        "    alias(libs.plugins.android.library) apply false",
    ]
    if not is_agp_9_plus:
        plugins.append("    alias(libs.plugins.kotlin.android) apply false")
    plugins.extend([
        "    alias(libs.plugins.kotlin.jvm) apply false",
        "    alias(libs.plugins.kotlin.serialization) apply false",
        "    alias(libs.plugins.compose) apply false",
        "    alias(libs.plugins.hilt) apply false",
        "    alias(libs.plugins.ksp) apply false",
    ])
    return "// Top-level build file where you can add configuration options common to all sub-projects/modules.\nplugins {\n" + "\n".join(plugins) + "\n}\n"


VERSION_CATALOG_CONTENT = get_version_catalog_content("8.7.3", False, "2.0.21")
ROOT_BUILD_GRADLE_CONTENT = get_root_build_gradle_content(False)


def merge_version_catalog(existing_toml: str, new_toml: str) -> str:
    """Merge missing keys from new_toml ([versions], [libraries], [plugins]) into existing_toml."""
    def extract_sections(text: str):
        sec_pattern = re.compile(r"^\[([a-zA-Z0-9_-]+)\]", re.MULTILINE)
        matches = list(sec_pattern.finditer(text))
        sec_dict = {}
        for i, m in enumerate(matches):
            sec_name = m.group(1)
            start = m.end()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            body = text[start:end]
            keys = {}
            for line in body.splitlines():
                km = re.match(r"^\s*([a-zA-Z0-9_-]+)\s*=", line)
                if km:
                    keys[km.group(1)] = line
            sec_dict[sec_name] = (m.start(), end, keys, body)
        return sec_dict

    result = existing_toml
    new_secs = extract_sections(new_toml)

    for sec_name in ["versions", "libraries", "plugins"]:
        if sec_name not in new_secs:
            continue
        _, _, new_keys, _ = new_secs[sec_name]
        curr_secs = extract_sections(result)
        if sec_name in curr_secs:
            _, sec_end, curr_keys, _ = curr_secs[sec_name]
            missing_lines = [line for k, line in new_keys.items() if k not in curr_keys]
            if missing_lines:
                result = result[:sec_end].rstrip() + "\n" + "\n".join(missing_lines) + "\n\n" + result[sec_end:].lstrip()
        else:
            lines_to_add = [f"[{sec_name}]"] + list(new_keys.values())
            result = result.rstrip() + "\n\n" + "\n".join(lines_to_add) + "\n"

    return result


def merge_root_build_gradle(existing_build: str, root_build_content: str) -> str:
    """Ensure all plugin aliases in root_build_content are present in existing_build plugins block."""
    plugin_lines = [
        line.strip()
        for line in root_build_content.splitlines()
        if "alias(libs.plugins." in line and "apply false" in line
    ]
    if "plugins {" in existing_build:
        missing = [line for line in plugin_lines if line not in existing_build]
        if missing:
            idx = existing_build.find("plugins {") + len("plugins {")
            insertion = "\n    " + "\n    ".join(missing)
            return existing_build[:idx] + insertion + existing_build[idx:]
        return existing_build
    else:
        return root_build_content + "\n\n" + existing_build


def generate_gradle_sync_artifacts(
    output_dir: Path,
    modules: list,
    pascal: str,
    kebab: str,
    should_scaffold_core: bool,
    core_only: bool = False,
    agp_version: str = "8.7.3",
    is_agp_9_plus: bool = False,
    kotlin_version: str = "2.0.21",
):
    sync_dir = output_dir / "gradle-sync"
    write_file(
        sync_dir / ".gitignore",
        "# Ephemeral scaffolding sync artifacts — keep untracked and delete after Gradle sync succeeds\n*\n",
    )

    # 1. Version Catalog (gradle/libs.versions.toml — updated directly as single source of truth)
    catalog_content = get_version_catalog_content(
        agp_version=agp_version,
        is_agp_9_plus=is_agp_9_plus,
        kotlin_version=kotlin_version,
    )

    target_toml = output_dir / "gradle/libs.versions.toml"
    if not target_toml.exists():
        write_file(target_toml, catalog_content)
        print("  [OK] Generated gradle/libs.versions.toml")
    else:
        existing_toml = target_toml.read_text(encoding="utf-8")
        merged_toml = merge_version_catalog(existing_toml, catalog_content)
        if merged_toml != existing_toml:
            write_file(target_toml, merged_toml)
            print("  [OK] Merged missing plugins and dependencies into gradle/libs.versions.toml")

    # 2. Root build.gradle.kts with plugin classpath declarations
    root_build_content = get_root_build_gradle_content(is_agp_9_plus=is_agp_9_plus)
    write_file(sync_dir / "root_build_gradle_snippet.txt", root_build_content)
    print("  [OK] Generated gradle-sync/root_build_gradle_snippet.txt")

    target_root_build = output_dir / "build.gradle.kts"
    if not target_root_build.exists() and (should_scaffold_core or core_only):
        write_file(target_root_build, root_build_content)
        print("  [OK] Generated root build.gradle.kts")
    elif target_root_build.exists():
        existing_root_build = target_root_build.read_text(encoding="utf-8")
        merged_root_build = merge_root_build_gradle(existing_root_build, root_build_content)
        if merged_root_build != existing_root_build:
            write_file(target_root_build, merged_root_build)
            print("  [OK] Updated root build.gradle.kts with subproject plugin declarations")

    # 3. settings.gradle.kts with TYPESAFE_PROJECT_ACCESSORS
    settings_lines = [
        "// At the top of settings.gradle.kts:",
        'enableFeaturePreview("TYPESAFE_PROJECT_ACCESSORS")',
        "",
        "pluginManagement {",
        "    repositories {",
        "        google {",
        "            content {",
        '                includeGroupByRegex("com\\\\.android.*")',
        '                includeGroupByRegex("com\\\\.google.*")',
        '                includeGroupByRegex("androidx.*")',
        "            }",
        "        }",
        "        mavenCentral()",
        "        gradlePluginPortal()",
        "    }",
        "}",
        "dependencyResolutionManagement {",
        "    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)",
        "    repositories {",
        "        google()",
        "        mavenCentral()",
        "    }",
        "}",
        "",
        'rootProject.name = "App"',
        'include(":app")',
        "",
    ]
    if should_scaffold_core or core_only:
        settings_lines.append("// Core Platform Modules")
        settings_lines.extend([f'include("{m}")' for m in modules if m.startswith(":core:")])
        settings_lines.append("")

    if not core_only:
        settings_lines.append("// Feature Modules")
        settings_lines.extend([f'include("{m}")' for m in modules if m.startswith(":feature:")])
        settings_lines.append("")

    settings_snippet = "\n".join(settings_lines)
    write_file(sync_dir / "settings_gradle_snippet.txt", settings_snippet)
    print("  [OK] Generated gradle-sync/settings_gradle_snippet.txt")

    target_settings = output_dir / "settings.gradle.kts"
    if not target_settings.exists() and (should_scaffold_core or core_only):
        write_file(target_settings, settings_snippet)
        print("  [OK] Generated root settings.gradle.kts")
    elif target_settings.exists():
        existing_content = target_settings.read_text(encoding="utf-8")
        modified = False
        if 'enableFeaturePreview("TYPESAFE_PROJECT_ACCESSORS")' not in existing_content:
            existing_content = 'enableFeaturePreview("TYPESAFE_PROJECT_ACCESSORS")\n\n' + existing_content
            modified = True
        missing_includes = []
        for m in modules:
            if f'"{m}"' not in existing_content and f"'{m}'" not in existing_content:
                missing_includes.append(f'include("{m}")')
        if missing_includes:
            existing_content = existing_content.rstrip() + "\n\n" + "\n".join(missing_includes) + "\n"
            modified = True
        if modified:
            write_file(target_settings, existing_content)
            print("  [OK] Updated settings.gradle.kts with TYPESAFE_PROJECT_ACCESSORS and module includes")

    # 4. gradle.properties compatibility configuration
    props_lines = [
        "# Kotlin & AGP compatibility configuration",
        "# Suppress JVM target compatibility validation errors when Gradle daemon runs on Java 25+",
        "kotlin.jvm.target.validation.mode=warning",
        "# Allow KSP and annotation processors to configure Kotlin sourceSets in AGP 9.x+",
        "android.disallowKotlinSourceSets=false",
    ]
    props_snippet = "\n".join(props_lines) + "\n"
    write_file(sync_dir / "gradle_properties_snippet.txt", props_snippet)
    print("  [OK] Generated gradle-sync/gradle_properties_snippet.txt")

    target_props = output_dir / "gradle.properties"
    if not target_props.exists() and (should_scaffold_core or core_only):
        write_file(target_props, props_snippet)
        print("  [OK] Generated root gradle.properties")
    elif target_props.exists():
        existing_props = target_props.read_text(encoding="utf-8")
        modified = False
        # Remove deprecated/fatal android.enableLegacyVariantApi in AGP 9
        if "android.enableLegacyVariantApi" in existing_props:
            existing_props = re.sub(r"^.*android\.enableLegacyVariantApi.*$\n?", "", existing_props, flags=re.MULTILINE)
            modified = True
        if "kotlin.jvm.target.validation.mode" not in existing_props:
            existing_props = existing_props.rstrip() + "\nkotlin.jvm.target.validation.mode=warning\n"
            modified = True
        if "android.disallowKotlinSourceSets" not in existing_props:
            existing_props = existing_props.rstrip() + "\nandroid.disallowKotlinSourceSets=false\n"
            modified = True
        if modified:
            write_file(target_props, existing_props)
            print("  [OK] Updated gradle.properties with compatibility flags")

    # 5. verification_plan.md with prerequisite steps
    verif_lines = [
        f"# Bottom-Up Compilation & Verification Plan for {pascal}",
        "",
        "### Prerequisites (Clears Kotlin DSL & Accessor Red Lines):",
        '1. Ensure `enableFeaturePreview("TYPESAFE_PROJECT_ACCESSORS")` is at the top of `settings.gradle.kts`.',
        "2. Ensure root `build.gradle.kts` declares all subproject plugins with `apply false`.",
        "3. Ensure `gradle/libs.versions.toml` defines all required plugins and dependencies.",
        "4. Ensure `gradle.properties` includes `kotlin.jvm.target.validation.mode=warning` and `android.disallowKotlinSourceSets=false`.",
        '5. In Android Studio: Click the **"Sync Project with Gradle Files" elephant icon** (or run `./gradlew tasks`).',
        "",
    ]
    if is_agp_9_plus:
        verif_lines.extend([
            "### AGP 9.x+ Compatibility Notes:",
            "- **Built-in Kotlin Support**: In AGP 9.x+, Android modules (`com.android.library` / `com.android.application`) have native Kotlin support. Do NOT apply `alias(libs.plugins.kotlin.android)` in Android library submodules to prevent extension name collisions. Pure Kotlin JVM modules (`:core:utils`, `:core:model`, `:feature:*-api`) continue applying `alias(libs.plugins.kotlin.jvm)`.",
            "- **Hilt KSP-First Compilation**: Library submodules process Hilt annotations via `ksp(libs.hilt.compiler)` and `implementation(libs.hilt.android)` without applying `alias(libs.plugins.hilt)`.",
            "- **Kotlin & Java Compatibility**: Per official Android requirements (developer.android.com/build/kotlin-support), AGP 9.x+ requires Kotlin 2.3+. When running Gradle daemons on Java 25+, `kotlin.jvm.target.validation.mode=warning` is configured in `gradle.properties` to suppress bytecode target mismatch warnings.",
            "- **KSP SourceSets**: Under AGP 9.x+, `android.disallowKotlinSourceSets=false` is configured in `gradle.properties` to allow KSP to configure sourceSets.",
            "- **Legacy Variant API Removed**: AGP 9 completely removed `android.enableLegacyVariantApi`. Do NOT set this flag as it causes an `EvalIssueException`.",
            "",
        ])
    step_num = 1
    if should_scaffold_core or core_only:
        verif_lines.append(f"{step_num}. Compile Core Foundation Modules:")
        verif_lines.append("   ./gradlew :core:utils:compileKotlin")
        verif_lines.append("   ./gradlew :core:model:compileKotlin")
        verif_lines.append("   ./gradlew :core:network:compileDebugKotlin")
        verif_lines.append("   ./gradlew :core:database:compileDebugKotlin")
        verif_lines.append("   ./gradlew :core:outbox-dispatcher:compileDebugKotlin")
        verif_lines.append("   ./gradlew :core:ui:compileDebugKotlin")
        verif_lines.append("")
        step_num += 1

    if not core_only:
        verif_lines.append(f"{step_num}. Compile Feature-API (Pure Kotlin Domain):")
        verif_lines.append(f"   ./gradlew :feature:{kebab}-api:compileKotlin\n")
        step_num += 1
        verif_lines.append(f"{step_num}. Compile Feature-Data (Room Persistence, Mappers, Repositories):")
        verif_lines.append(f"   ./gradlew :feature:{kebab}-data:compileDebugKotlin\n")
        step_num += 1
        verif_lines.append(f"{step_num}. Compile Feature List UI (ViewModels, Compose Screens, Routes):")
        verif_lines.append(f"   ./gradlew :feature:{kebab}-list:compileDebugKotlin\n")
        step_num += 1
        verif_lines.append(f"{step_num}. Compile Feature Detail UI (ViewModels, Compose Screens, Routes):")
        verif_lines.append(f"   ./gradlew :feature:{kebab}-detail:compileDebugKotlin\n")
        step_num += 1
        verif_lines.append(f"{step_num}. Verify Feature NavGraph Entry in AppNavHost:")
        verif_lines.append(f"   - Ensure :feature:{kebab}-list and :feature:{kebab}-detail have corresponding NavGraph entries registered in `AppNavHost` following `app-navigation/assets/NavHostNestedNavGraphTemplate.md`.")
        verif_lines.append(f"   - Verify that `app-integration/{pascal}NavGraph.kt` or nested `navigation<{pascal}Graph>` is wired into the root `AppNavHost` navigation graph.\n")
        step_num += 1
        verif_lines.append(f"{step_num}. Assemble Application Binary:")
        verif_lines.append("   ./gradlew :app:assembleDebug\n")

    verif_lines.extend([
        "### Final Post-Scaffolding Steps:",
        "1. Stage changes with `git add .` so modifications are visible in Android Studio Version Control (`gradle-sync/` is automatically excluded via `gradle-sync/.gitignore`).",
        "2. Run `./gradlew tasks` to sync Gradle modules and warm daemon caches.",
        '3. Click the **"Sync Project with Gradle Files" elephant icon** in the top toolbar of Android Studio.',
        "4. Once Gradle sync and compilation succeed, delete the ephemeral `gradle-sync/` directory so reference snippets never drift from `gradle/libs.versions.toml`.",
        "",
    ])

    write_file(sync_dir / "verification_plan.md", "\n".join(verif_lines))
    print("  [OK] Generated gradle-sync/verification_plan.md")


def execute_final_sync_steps(output_dir: Path, repo_root: Path):
    """
    Executes the final post-scaffolding steps:
    1. Stages the changes with `git add .` so that the human can see them in Android Studio.
    2. Runs `./gradlew tasks` to sync the modules.
    3. Displays a reminder message to "Click the Sync Project with Gradle Files elephant icon".
    """
    print("=" * 70)
    print("[FINAL STEPS] Project Staging & Gradle Sync")
    print("=" * 70)

    # 1. Stage the changes with git add .
    git_cwd = output_dir if output_dir.exists() else repo_root
    try:
        git_res = subprocess.run(
            ["git", "add", "."],
            cwd=str(git_cwd),
            capture_output=True,
            text=True,
            check=False,
        )
        if git_res.returncode == 0:
            print("  [OK] 1. Staged changes with `git add .` (visible in Android Studio Version Control).")
        else:
            stderr_msg = git_res.stderr.strip()
            print(f"  [NOTE] 1. `git add .` status: {stderr_msg or 'Exit code ' + str(git_res.returncode)}")
    except Exception as e:
        print(f"  [NOTE] 1. Could not run `git add .`: {e}")

    # 2. Run ./gradlew tasks to sync the modules
    gradlew_bin = None
    curr = output_dir.resolve()
    while curr != curr.parent:
        candidate = curr / ("gradlew.bat" if os.name == "nt" else "gradlew")
        if candidate.exists():
            gradlew_bin = candidate
            break
        curr = curr.parent

    if not gradlew_bin:
        root_candidate = repo_root / ("gradlew.bat" if os.name == "nt" else "gradlew")
        if root_candidate.exists():
            gradlew_bin = root_candidate

    if gradlew_bin:
        try:
            if os.name != "nt" and not os.access(gradlew_bin, os.X_OK):
                try:
                    gradlew_bin.chmod(gradlew_bin.stat().st_mode | 0o111)
                except Exception:
                    pass
            print(f"  Executing `./{gradlew_bin.name} tasks` in {gradlew_bin.parent} to sync modules...")
            gradle_res = subprocess.run(
                [str(gradlew_bin), "tasks"],
                cwd=str(gradlew_bin.parent),
                capture_output=True,
                text=True,
                timeout=180,
                check=False,
            )
            if gradle_res.returncode == 0:
                print("  [OK] 2. Ran `./gradlew tasks` - modules synced successfully.")
            else:
                stderr_msg = gradle_res.stderr.strip()
                print(f"  [NOTE] 2. `./gradlew tasks` completed with exit code {gradle_res.returncode}" + (f": {stderr_msg}" if stderr_msg else ""))
        except subprocess.TimeoutExpired:
            print("  [NOTE] 2. `./gradlew tasks` timed out after 180s.")
        except Exception as e:
            print(f"  [NOTE] 2. Could not run `./gradlew tasks`: {e}")
    else:
        print("  [NOTE] 2. `gradlew` wrapper not found; skipped `./gradlew tasks`.")

    # 3. Give the human a reminder message
    print("\n" + "=" * 70)
    print("👉 REMINDER FOR ANDROID STUDIO:")
    print('   Click the "Sync Project with Gradle Files" elephant icon')
    print("   in the top toolbar to complete project synchronization.")
    print("=" * 70 + "\n")


def main():
    args = parse_args()
    core_only = args.core_only
    pascal = args.name or "Core"
    kebab = to_kebab(pascal) if args.name else "core"
    snake = to_snake(pascal) if args.name else "core"
    package = args.package or "com.example.fooapp.core"
    pkg_path = package.replace(".", "/")
    output_dir = Path(args.output).resolve()
    pascal_plural = f"{pascal}s" if not pascal.endswith("s") else pascal
    dedicated_detail = args.dedicated_detail
    agp_version, is_agp_9_plus = detect_agp_version(output_dir, args.agp)
    kotlin_version = detect_kotlin_version(output_dir, args.kotlin, is_agp_9_plus)
    pattern_label = (
        "Core Infrastructure Platform Bootstrap"
        if core_only
        else (
            "Pattern 2: Dedicated 'detail' model (vrickey123 spec)"
            if dedicated_detail
            else "Pattern 1: Shared Item model (Return Zero spec)"
        )
    )

    # Determine project root
    script_dir = Path(__file__).resolve().parent
    repo_root = script_dir.parent.parent

    title_label = "Core Infrastructure Platform Bootstrap" if core_only else f"Six-Stage Bottom-Up Feature Scaffolder: {pascal}"
    print("\n" + "=" * 70)
    print(f"=== {title_label} ===")
    if not core_only:
        print(f"Package: {package}")
    print(f"Pattern: {pattern_label}")
    print(f"AGP:     {agp_version} (AGP 9+ mode: {is_agp_9_plus})")
    print(f"Kotlin:  {kotlin_version}")
    print(f"Output:  {output_dir}")
    print("=" * 70 + "\n")

    # =========================================================================
    # Stage 1: Core Modules Verification & Greenfield Scaffolding
    # =========================================================================
    core_dir = output_dir / "core"
    has_existing_core = (
        (core_dir / "ui/build.gradle.kts").exists()
        and (core_dir / "database/build.gradle.kts").exists()
    )

    should_scaffold_core = (
        args.scaffold_core
        or core_only
        or (not args.skip_core and not has_existing_core)
    )

    if should_scaffold_core:
        print("[STAGE 1] Scaffolding Core Infrastructure Modules (:core:*)...")
        app_name_db = f"{kebab}App" if kebab else "app"
        scaffold_core(repo_root, output_dir, is_agp_9_plus=is_agp_9_plus, app_name=app_name_db)
        print("  [OK] Stage 1 Core scaffolding completed.\n")
    else:
        print("[STAGE 1] Verifying Existing Core Infrastructure Dependencies (:core:*)...")
        core_modules = [
            ":core:model",
            ":core:utils",
            ":core:network",
            ":core:database",
            ":core:outbox-dispatcher",
            ":core:ui",
            ":core:design-system",
        ]
        for core in core_modules:
            rel_path = core.strip(":").replace(":", "/")
            core_path = output_dir / rel_path / "build.gradle.kts"
            status = "FOUND" if core_path.exists() else "MISSING"
            print(f"  - Core Module `{core}`: {status}")
        print("  [OK] Stage 1 Core verification completed (pre-existing modules detected).\n")

    if core_only:
        core_modules = [
            ":core:model",
            ":core:utils",
            ":core:network",
            ":core:database",
            ":core:outbox-dispatcher",
            ":core:ui",
            ":core:design-system",
        ]
        generate_gradle_sync_artifacts(
            output_dir=output_dir,
            modules=core_modules,
            pascal="Core",
            kebab="core",
            should_scaffold_core=True,
            core_only=True,
            agp_version=agp_version,
            is_agp_9_plus=is_agp_9_plus,
            kotlin_version=kotlin_version,
        )
        print("=" * 70)
        print("Core platform scaffolding completed successfully.")
        print("=" * 70 + "\n")
        execute_final_sync_steps(output_dir, repo_root)
        return

    # =========================================================================
    # Stage 2: Feature-API Module (:feature:*-api) - Pure Domain Contracts
    # =========================================================================
    print(f"[STAGE 2] Scaffolding Feature-API Module (:feature:{kebab}-api)...")
    api_dir = output_dir / "feature" / f"{kebab}-api"

    # API build.gradle.kts
    api_gradle = """plugins {
    alias(libs.plugins.kotlin.jvm)
    alias(libs.plugins.kotlin.serialization)
}

dependencies {
    implementation(projects.core.model)
    implementation(libs.kotlinx.coroutines.core)
    implementation(libs.kotlinx.datetime)
    implementation(libs.kotlinx.serialization.json)
    implementation(libs.javax.inject)
}
"""
    write_file(api_dir / "build.gradle.kts", api_gradle)
    print(f"  [OK] Generated feature/{kebab}-api/build.gradle.kts")

    # Domain Models
    model_templates = [
        (repo_root / "data-model/assets/FooItemTemplate.md", f"api/model/{pascal}Item.kt"),
        (repo_root / "data-model/assets/FooCountersTemplate.md", f"api/model/{pascal}Counters.kt"),
        (repo_root / "data-model/assets/FooActionsTemplate.md", f"api/model/{pascal}Actions.kt"),
        (repo_root / "data-model/assets/FooActionKindTemplate.md", f"api/model/{pascal}ActionKind.kt"),
        (repo_root / "data-model/assets/CommentTemplate.md", "api/model/Comment.kt"),
    ]
    if dedicated_detail:
        model_templates.extend([
            (repo_root / "data-model/assets/FooDetailTemplate.md", f"api/model/{pascal}Detail.kt"),
            (repo_root / "data-model/assets/DetailInsetItemTemplate.md", "api/model/DetailInsetItem.kt"),
        ])
    else:
        model_templates.append(
            (repo_root / "data-model/assets/FooItemDetailTemplate.md", f"api/model/{pascal}Detail.kt")
        )

    for tmpl, rel in model_templates:
        if tmpl.exists():
            code = extract_code_block(tmpl.read_text(encoding="utf-8"))
            subbed = substitute_template(code, pascal, snake, kebab, package)
            dest = api_dir / f"src/main/kotlin/{pkg_path}/{rel}"
            write_file(dest, subbed)
            print(f"  [OK] Generated feature/{kebab}-api/src/main/kotlin/{pkg_path}/{rel}")

    # Domain Repository Interface(s)
    repo_tmpl = repo_root / "data-repository/assets/OfflineFirstFooItemsRepositoryTemplate.md"
    if not repo_tmpl.exists():
        repo_tmpl = repo_root / "data-repository/assets/FooItemsRepositoryTemplate.md"
    if repo_tmpl.exists():
        blocks = extract_all_code_blocks(repo_tmpl.read_text(encoding="utf-8"))
        if blocks:
            part1_code = re.sub(r"^(?://[^\n]*\n|\s*)*package\s+", "package ", blocks[0]).strip()
            subbed_interface = substitute_template(part1_code, pascal, snake, kebab, package)
            dest = api_dir / f"src/main/kotlin/{pkg_path}/api/repository/{pascal_plural}Repository.kt"
            write_file(dest, subbed_interface)
            print(f"  [OK] Generated feature/{kebab}-api/src/main/kotlin/{pkg_path}/api/repository/{pascal_plural}Repository.kt")

    if dedicated_detail:
        detail_repo_tmpl = repo_root / "data-repository/assets/OfflineFirstFooDetailRepositoryTemplate.md"
        if not detail_repo_tmpl.exists():
            detail_repo_tmpl = repo_root / "data-repository/assets/FooDetailRepositoryTemplate.md"
        if detail_repo_tmpl.exists():
            blocks = extract_all_code_blocks(detail_repo_tmpl.read_text(encoding="utf-8"))
            if blocks:
                part1_code = re.sub(r"^(?://[^\n]*\n|\s*)*package\s+", "package ", blocks[0]).strip()
                subbed_interface = substitute_template(part1_code, pascal, snake, kebab, package)
                dest = api_dir / f"src/main/kotlin/{pkg_path}/api/repository/{pascal}DetailRepository.kt"
                write_file(dest, subbed_interface)
                print(f"  [OK] Generated feature/{kebab}-api/src/main/kotlin/{pkg_path}/api/repository/{pascal}DetailRepository.kt")

    # Domain UseCases
    usecase_templates = [
        (repo_root / "domain-usecase/assets/ObserveFooItemsUseCaseTemplate.md", f"api/usecase/Observe{pascal_plural}UseCase.kt"),
        (repo_root / "domain-usecase/assets/RefreshFooItemsUseCaseTemplate.md", f"api/usecase/Refresh{pascal_plural}UseCase.kt"),
        (repo_root / "domain-usecase/assets/PerformFooActionUseCaseTemplate.md", f"api/usecase/Perform{pascal}ActionUseCase.kt"),
    ]
    if dedicated_detail:
        usecase_templates.append(
            (repo_root / "domain-usecase/assets/RefreshFooDetailUseCaseTemplate.md", f"api/usecase/Refresh{pascal}DetailUseCase.kt")
        )
    else:
        usecase_templates.append(
            (repo_root / "domain-usecase/assets/GetFooItemDetailUseCaseTemplate.md", f"api/usecase/Get{pascal}DetailUseCase.kt")
        )

    for tmpl, rel in usecase_templates:
        if tmpl.exists():
            code = extract_code_block(tmpl.read_text(encoding="utf-8"))
            subbed = substitute_template(code, pascal, snake, kebab, package)
            dest = api_dir / f"src/main/kotlin/{pkg_path}/{rel}"
            write_file(dest, subbed)
            print(f"  [OK] Generated feature/{kebab}-api/src/main/kotlin/{pkg_path}/{rel}")

    print("  [OK] Stage 2 Feature-API scaffolding completed.\n")

    # =========================================================================
    # Stage 3: Feature-Data Module (:feature:*-data) - Persistence & Networking
    # =========================================================================
    print(f"[STAGE 3] Scaffolding Feature-Data Module (:feature:{kebab}-data)...")
    data_dir = output_dir / "feature" / f"{kebab}-data"
    api_accessor = to_camel_accessor(kebab, "api")

    data_plugins = get_android_library_plugins(
        is_agp_9_plus=is_agp_9_plus,
        use_serialization=True,
        use_ksp=True,
        use_hilt=True,
    )
    data_gradle = f"""{data_plugins}

android {{
    namespace = "{package}.data"
    compileSdk = 35

    defaultConfig {{
        minSdk = 24
    }}
}}

dependencies {{
    implementation(projects.feature.{api_accessor})
    implementation(projects.core.database)
    implementation(projects.core.network)
    implementation(projects.core.outboxDispatcher)

    implementation(libs.kotlinx.datetime)
    implementation(libs.kotlinx.serialization.json)

    implementation(libs.androidx.room.runtime)
    implementation(libs.androidx.room.ktx)
    ksp(libs.androidx.room.compiler)

    implementation(libs.hilt.android)
    ksp(libs.hilt.compiler)
}}
"""
    write_file(data_dir / "build.gradle.kts", data_gradle)
    print(f"  [OK] Generated feature/{kebab}-data/build.gradle.kts")

    # Local Room Entity for Item
    entity_tmpl = repo_root / "core-database-item-dao/assets/FooItemEntityTemplate.md"
    if entity_tmpl.exists():
        code = extract_code_block(entity_tmpl.read_text(encoding="utf-8"))
        subbed = substitute_template(code, pascal, snake, kebab, package)
        dest = data_dir / f"src/main/kotlin/{pkg_path}/data/local/{pascal}ItemEntity.kt"
        write_file(dest, subbed)
        print(f"  [OK] Generated feature/{kebab}-data/src/main/kotlin/{pkg_path}/data/local/{pascal}ItemEntity.kt")

    # Local Room DAO for Item
    dao_tmpl = repo_root / "core-database-item-dao/assets/FooItemEntityDaoTemplate.md"
    if dao_tmpl.exists():
        code = extract_code_block(dao_tmpl.read_text(encoding="utf-8"))
        subbed = substitute_template(code, pascal, snake, kebab, package)
        dest = data_dir / f"src/main/kotlin/{pkg_path}/data/local/{pascal}ItemEntityDao.kt"
        write_file(dest, subbed)
        print(f"  [OK] Generated feature/{kebab}-data/src/main/kotlin/{pkg_path}/data/local/{pascal}ItemEntityDao.kt")

    # Three-Model Mappers
    mapper_tmpl = repo_root / "data-repository/assets/FooItemMapperTemplate.md"
    if mapper_tmpl.exists():
        code = extract_code_block(mapper_tmpl.read_text(encoding="utf-8"))
        subbed = substitute_template(code, pascal, snake, kebab, package)
        dest = data_dir / f"src/main/kotlin/{pkg_path}/data/mapper/{pascal}ItemMapper.kt"
        write_file(dest, subbed)
        print(f"  [OK] Generated feature/{kebab}-data/src/main/kotlin/{pkg_path}/data/mapper/{pascal}ItemMapper.kt")

    # Repository Implementation (Part 2 of OfflineFirstFooItemsRepositoryTemplate)
    if repo_tmpl.exists():
        blocks = extract_all_code_blocks(repo_tmpl.read_text(encoding="utf-8"))
        if len(blocks) > 1:
            part2_code = re.sub(r"^(?://[^\n]*\n|\s*)*package\s+", "package ", blocks[1]).strip()
            subbed_impl = substitute_template(part2_code, pascal, snake, kebab, package)
            dest = data_dir / f"src/main/kotlin/{pkg_path}/data/repository/OfflineFirst{pascal_plural}Repository.kt"
            write_file(dest, subbed_impl)
            print(f"  [OK] Generated feature/{kebab}-data/src/main/kotlin/{pkg_path}/data/repository/OfflineFirst{pascal_plural}Repository.kt")

    # Hilt DI Module
    hilt_tmpl = repo_root / "arch-hilt-dependency-injection/assets/FooItemsRepositoryHiltModuleTemplate.md"
    if hilt_tmpl.exists():
        code = extract_code_block(hilt_tmpl.read_text(encoding="utf-8"))
        subbed = substitute_template(code, pascal, snake, kebab, package)
        dest = data_dir / f"src/main/kotlin/{pkg_path}/data/di/{pascal_plural}RepositoryHiltModule.kt"
        write_file(dest, subbed)
        print(f"  [OK] Generated feature/{kebab}-data/src/main/kotlin/{pkg_path}/data/di/{pascal_plural}RepositoryHiltModule.kt")

    if dedicated_detail:
        # Pattern 2 Dedicated Detail Infrastructure
        net_detail_tmpl = repo_root / "core-network/assets/NetworkDetailTemplate.md"
        if net_detail_tmpl.exists():
            code = extract_code_block(net_detail_tmpl.read_text(encoding="utf-8"))
            subbed = substitute_template(code, pascal, snake, kebab, package)
            dest = data_dir / f"src/main/kotlin/{pkg_path}/data/remote/Network{pascal}Detail.kt"
            write_file(dest, subbed)
            print(f"  [OK] Generated feature/{kebab}-data/src/main/kotlin/{pkg_path}/data/remote/Network{pascal}Detail.kt")

        det_entity_tmpl = repo_root / "core-database-item-dao/assets/DetailEntityTemplate.md"
        if det_entity_tmpl.exists():
            code = extract_code_block(det_entity_tmpl.read_text(encoding="utf-8"))
            subbed = substitute_template(code, pascal, snake, kebab, package)
            dest = data_dir / f"src/main/kotlin/{pkg_path}/data/local/{pascal}DetailEntity.kt"
            write_file(dest, subbed)
            print(f"  [OK] Generated feature/{kebab}-data/src/main/kotlin/{pkg_path}/data/local/{pascal}DetailEntity.kt")

        det_dao_tmpl = repo_root / "core-database-item-dao/assets/FooDetailEntityDaoTemplate.md"
        if not det_dao_tmpl.exists():
            det_dao_tmpl = repo_root / "core-database-item-dao/assets/DetailEntityDaoTemplate.md"
        if not det_dao_tmpl.exists():
            det_dao_tmpl = repo_root / "core-database-item-dao/assets/DetailDaoTemplate.md"
        if det_dao_tmpl.exists():
            code = extract_code_block(det_dao_tmpl.read_text(encoding="utf-8"))
            subbed = substitute_template(code, pascal, snake, kebab, package)
            dest = data_dir / f"src/main/kotlin/{pkg_path}/data/local/{pascal}DetailEntityDao.kt"
            write_file(dest, subbed)
            print(f"  [OK] Generated feature/{kebab}-data/src/main/kotlin/{pkg_path}/data/local/{pascal}DetailEntityDao.kt")

        det_mapper_tmpl = repo_root / "data-repository/assets/FooDetailMapperTemplate.md"
        if det_mapper_tmpl.exists():
            code = extract_code_block(det_mapper_tmpl.read_text(encoding="utf-8"))
            subbed = substitute_template(code, pascal, snake, kebab, package)
            dest = data_dir / f"src/main/kotlin/{pkg_path}/data/mapper/{pascal}DetailMapper.kt"
            write_file(dest, subbed)
            print(f"  [OK] Generated feature/{kebab}-data/src/main/kotlin/{pkg_path}/data/mapper/{pascal}DetailMapper.kt")

        detail_repo_tmpl = repo_root / "data-repository/assets/OfflineFirstFooDetailRepositoryTemplate.md"
        if not detail_repo_tmpl.exists():
            detail_repo_tmpl = repo_root / "data-repository/assets/FooDetailRepositoryTemplate.md"
        if detail_repo_tmpl.exists():
            blocks = extract_all_code_blocks(detail_repo_tmpl.read_text(encoding="utf-8"))
            if len(blocks) > 1:
                part2_code = re.sub(r"^(?://[^\n]*\n|\s*)*package\s+", "package ", blocks[1]).strip()
                subbed_impl = substitute_template(part2_code, pascal, snake, kebab, package)
                dest = data_dir / f"src/main/kotlin/{pkg_path}/data/repository/OfflineFirst{pascal}DetailRepository.kt"
                write_file(dest, subbed_impl)
                print(f"  [OK] Generated feature/{kebab}-data/src/main/kotlin/{pkg_path}/data/repository/OfflineFirst{pascal}DetailRepository.kt")

        det_hilt_tmpl = repo_root / "arch-hilt-dependency-injection/assets/FooDetailHiltModuleTemplate.md"
        if det_hilt_tmpl.exists():
            code = extract_code_block(det_hilt_tmpl.read_text(encoding="utf-8"))
            subbed = substitute_template(code, pascal, snake, kebab, package)
            dest = data_dir / f"src/main/kotlin/{pkg_path}/data/di/{pascal}DetailHiltModule.kt"
            write_file(dest, subbed)
            print(f"  [OK] Generated feature/{kebab}-data/src/main/kotlin/{pkg_path}/data/di/{pascal}DetailHiltModule.kt")

    print("  [OK] Stage 3 Feature-Data scaffolding completed.\n")

    # =========================================================================
    # Stage 4: Feature UI Modules (:feature:*-list, :feature:*-detail)
    # =========================================================================
    print(f"[STAGE 4] Scaffolding Feature List UI Module (:feature:{kebab}-list)...")
    list_ui_dir = output_dir / "feature" / f"{kebab}-list"

    ui_plugins = get_android_library_plugins(
        is_agp_9_plus=is_agp_9_plus,
        use_compose=True,
        use_ksp=True,
        use_hilt=True,
    )
    list_ui_gradle = f"""{ui_plugins}

android {{
    namespace = "{package}.list"
    compileSdk = 35

    defaultConfig {{
        minSdk = 24
    }}

    buildFeatures {{
        compose = true
    }}
}}

dependencies {{
    implementation(platform(libs.androidx.compose.bom))
    implementation(projects.feature.{api_accessor})
    implementation(projects.core.ui)
    implementation(projects.core.designSystem)
    implementation(projects.core.network)

    implementation(libs.androidx.lifecycle.viewmodel.compose)
    implementation(libs.androidx.compose.material3)
    implementation(libs.androidx.hilt.navigation.compose)
    implementation(libs.coil.compose)

    implementation(libs.hilt.android)
    ksp(libs.hilt.compiler)
}}
"""
    write_file(list_ui_dir / "build.gradle.kts", list_ui_gradle)
    print(f"  [OK] Generated feature/{kebab}-list/build.gradle.kts")

    # UI State
    state_tmpl = repo_root / "arch-mobile-client-unidirectional-data-flow/assets/FooUiStateTemplate.md"
    if state_tmpl.exists():
        raw_state = extract_code_block(state_tmpl.read_text(encoding="utf-8"))
        subbed = substitute_template(raw_state, pascal, snake, kebab, package)
        dest = list_ui_dir / f"src/main/kotlin/{pkg_path}/ui/{pascal}ListUiState.kt"
        write_file(dest, subbed)
        print(f"  [OK] Generated feature/{kebab}-list/src/main/kotlin/{pkg_path}/ui/{pascal}ListUiState.kt")

    # ViewModel
    vm_tmpl = repo_root / "arch-mobile-client-unidirectional-data-flow/assets/FooListViewModelTemplate_MVVM.md"
    if vm_tmpl.exists():
        code = extract_code_block(vm_tmpl.read_text(encoding="utf-8"))
        subbed = substitute_template(code, pascal, snake, kebab, package)
        dest = list_ui_dir / f"src/main/kotlin/{pkg_path}/ui/{pascal}ListViewModel.kt"
        write_file(dest, subbed)
        print(f"  [OK] Generated feature/{kebab}-list/src/main/kotlin/{pkg_path}/ui/{pascal}ListViewModel.kt")

    # Screen
    screen_tmpl = repo_root / "ui-screen/assets/FooListScreenTemplate.md"
    if screen_tmpl.exists():
        code = extract_code_block(screen_tmpl.read_text(encoding="utf-8"))
        subbed = substitute_template(code, pascal, snake, kebab, package)
        dest = list_ui_dir / f"src/main/kotlin/{pkg_path}/ui/{pascal}ListScreen.kt"
        write_file(dest, subbed)
        print(f"  [OK] Generated feature/{kebab}-list/src/main/kotlin/{pkg_path}/ui/{pascal}ListScreen.kt")

    # Feature Detail Module (:feature:*-detail)
    print(f"[STAGE 4b] Scaffolding Feature Detail UI Module (:feature:{kebab}-detail)...")
    detail_ui_dir = output_dir / "feature" / f"{kebab}-detail"

    detail_ui_gradle = f"""{ui_plugins}

android {{
    namespace = "{package}.detail"
    compileSdk = 35

    defaultConfig {{
        minSdk = 24
    }}

    buildFeatures {{
        compose = true
    }}
}}

dependencies {{
    implementation(platform(libs.androidx.compose.bom))
    implementation(projects.feature.{api_accessor})
    implementation(projects.core.ui)
    implementation(projects.core.designSystem)

    implementation(libs.androidx.lifecycle.viewmodel.compose)
    implementation(libs.androidx.compose.material3)
    implementation(libs.androidx.hilt.navigation.compose)
    implementation(libs.coil.compose)

    implementation(libs.hilt.android)
    ksp(libs.hilt.compiler)
}}
"""
    write_file(detail_ui_dir / "build.gradle.kts", detail_ui_gradle)
    print(f"  [OK] Generated feature/{kebab}-detail/build.gradle.kts")

    # Detail UI (Pattern 2 vs Pattern 1)
    if dedicated_detail:
        det_vm_tmpl = repo_root / "ui-viewmodel/assets/FooDetailViewModelTemplate_Pattern2.md"
        det_screen_tmpl = repo_root / "ui-screen/assets/FooDetailScreenTemplate_Pattern2.md"
    else:
        det_vm_tmpl = repo_root / "ui-viewmodel/assets/FooDetailViewModelTemplate.md"
        det_screen_tmpl = repo_root / "ui-screen/assets/FooDetailScreenTemplate.md"

    if det_vm_tmpl.exists():
        code = extract_code_block(det_vm_tmpl.read_text(encoding="utf-8"))
        subbed = substitute_template(code, pascal, snake, kebab, package)
        dest = detail_ui_dir / f"src/main/kotlin/{pkg_path}/ui/{pascal}DetailViewModel.kt"
        write_file(dest, subbed)
        print(f"  [OK] Generated feature/{kebab}-detail/src/main/kotlin/{pkg_path}/ui/{pascal}DetailViewModel.kt")

    if det_screen_tmpl.exists():
        code = extract_code_block(det_screen_tmpl.read_text(encoding="utf-8"))
        subbed = substitute_template(code, pascal, snake, kebab, package)
        dest = detail_ui_dir / f"src/main/kotlin/{pkg_path}/ui/{pascal}DetailScreen.kt"
        write_file(dest, subbed)
        print(f"  [OK] Generated feature/{kebab}-detail/src/main/kotlin/{pkg_path}/ui/{pascal}DetailScreen.kt")

    print("  [OK] Stage 4 Feature UI scaffolding completed.\n")

    # =========================================================================
    # Stage 5: App Module Integration (:app)
    # =========================================================================
    print("[STAGE 5] Generating App Module Integration (:app)...")
    app_dir = output_dir / "app"
    data_accessor = to_camel_accessor(kebab, "data")
    list_ui_accessor = to_camel_accessor(kebab, "list")
    detail_ui_accessor = to_camel_accessor(kebab, "detail")

    if app_dir.is_dir() and (app_dir / "src/main").is_dir():
        app_pkg = detect_app_package(app_dir)
        app_src = (
            app_dir / "src/main/kotlin"
            if (app_dir / "src/main/kotlin").is_dir()
            else app_dir / "src/main/java"
        )
        app_pkg_path = app_pkg.replace(".", "/")
        app_nav_dir = app_src / app_pkg_path / "navigation"
        app_pkg_prefix = f"package {app_pkg}.navigation"
        print(f"  [OK] Pre-existing :app module detected at app/. Target package: '{app_pkg}'")
    else:
        app_nav_dir = output_dir / "app-integration"
        app_pkg_prefix = "package com.example.fooapp.navigation"

    nav_graph = f"""{app_pkg_prefix}

import androidx.navigation.NavGraphBuilder
import androidx.navigation.compose.composable
import {package}.ui.{pascal}ListRoute
import {package}.ui.{pascal}DetailRoute

fun NavGraphBuilder.{kebab}NavGraph(
    onNavigateToDetail: (String) -> Unit,
    onBackClick: () -> Unit
) {{
    composable("{kebab}-list") {{
        {pascal}ListRoute(
            onItemClick = onNavigateToDetail
        )
    }}
    composable("{kebab}-detail/{{itemId}}") {{
        {pascal}DetailRoute(
            onBackClick = onBackClick
        )
    }}
}}
"""
    write_file(app_nav_dir / f"{pascal}NavGraph.kt", nav_graph)

    app_nav_host = f"""{app_pkg_prefix}

import androidx.compose.runtime.Composable
import androidx.navigation.NavHostController
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.navigation
import {package}.ui.{pascal}ListRoute
import {package}.ui.{pascal}DetailRoute
import kotlinx.serialization.Serializable

@Serializable data object {pascal}Graph
@Serializable data object {pascal}List
@Serializable data class {pascal}Detail(val itemId: String)

/**
 * Root AppNavHost with nested feature NavGraph registration
 * following app-navigation/assets/NavHostNestedNavGraphTemplate.md.
 */
@Composable
fun AppNavHost(controller: NavHostController) {{
    NavHost(controller, startDestination = {pascal}Graph) {{
        navigation<{pascal}Graph>(startDestination = {pascal}List) {{
            composable<{pascal}List> {{
                {pascal}ListRoute(
                    onItemClick = {{ itemId -> controller.navigate({pascal}Detail(itemId)) }}
                )
            }}
            composable<{pascal}Detail> {{
                {pascal}DetailRoute(
                    onBackClick = {{ controller.popBackStack() }}
                )
            }}
        }}
    }}
}}
"""
    write_file(app_nav_dir / "AppNavHost.kt", app_nav_host)

    if not app_dir.is_dir():
        main_activity_tmpl = repo_root / "arch-hilt-dependency-injection/assets/AndroidEntryPointTemplate_MainActivity.md"
        if main_activity_tmpl.exists():
            activity_code = extract_code_block(main_activity_tmpl.read_text(encoding="utf-8"))
            write_file(app_nav_dir / "MainActivity.kt", activity_code)
            print("  [OK] Generated app-integration/MainActivity.kt")

        app_deps = f"""// Add to app/build.gradle.kts dependencies block:
dependencies {{
    implementation(projects.feature.{list_ui_accessor})
    implementation(projects.feature.{detail_ui_accessor})
    implementation(projects.feature.{data_accessor})
}}
"""
        write_file(app_nav_dir / "app_build_dependencies.txt", app_deps)
        print("  [OK] Generated app-integration/app_build_dependencies.txt")
    else:
        app_gradle = app_dir / "build.gradle.kts"
        if app_gradle.exists():
            existing_gradle = app_gradle.read_text(encoding="utf-8")
            feature_deps = [
                f'implementation(projects.feature.{list_ui_accessor})',
                f'implementation(projects.feature.{data_accessor})',
            ]
            updated = False
            for dep in feature_deps:
                if dep not in existing_gradle and f'":feature:{kebab}' not in existing_gradle:
                    if "dependencies {" in existing_gradle:
                        existing_gradle = existing_gradle.replace("dependencies {", f"dependencies {{\n    {dep}")
                        updated = True
            if updated:
                write_file(app_gradle, existing_gradle)
                print("  [OK] Updated app/build.gradle.kts with feature module dependencies")

    print(f"  [OK] Generated {app_nav_dir.relative_to(output_dir)}/{pascal}NavGraph.kt")
    print(f"  [OK] Generated {app_nav_dir.relative_to(output_dir)}/AppNavHost.kt")
    print("  [OK] Stage 5 App integration completed.\n")

    # =========================================================================
    # Stage 6: Project Gradle Sync & Verification
    # =========================================================================
    print("[STAGE 6] Generating Project Gradle Sync Snippets & Verification Plan...")
    all_modules = []
    if should_scaffold_core:
        all_modules.extend([
            ":core:utils",
            ":core:network",
            ":core:database",
            ":core:outbox-dispatcher",
            ":core:ui",
            ":core:design-system",
        ])
    else:
        for c in [":core:utils", ":core:network", ":core:database", ":core:outbox-dispatcher", ":core:ui", ":core:design-system"]:
            c_path = output_dir / c.strip(":").replace(":", "/") / "build.gradle.kts"
            if c_path.exists():
                all_modules.append(c)
    all_modules.extend([
        f":feature:{kebab}-api",
        f":feature:{kebab}-data",
        f":feature:{kebab}-list",
        f":feature:{kebab}-detail",
    ])

    generate_gradle_sync_artifacts(
        output_dir=output_dir,
        modules=all_modules,
        pascal=pascal,
        kebab=kebab,
        should_scaffold_core=should_scaffold_core,
        core_only=False,
        agp_version=agp_version,
        is_agp_9_plus=is_agp_9_plus,
        kotlin_version=kotlin_version,
    )
    print("  [OK] Stage 6 Gradle Sync & verification configuration completed.\n")

    print("=" * 70)
    print(f"Feature '{pascal}' scaffolding completed successfully across all 6 stages.")
    print("=" * 70 + "\n")

    execute_final_sync_steps(output_dir, repo_root)


if __name__ == "__main__":
    main()
