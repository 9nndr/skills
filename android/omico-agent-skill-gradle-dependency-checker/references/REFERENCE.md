# Gradle Dependency Checker Reference Documentation

## Overview

This reference documentation provides detailed instructions and examples for using the Gradle Dependency Checker. This tool is used to execute Gradle dependency check commands, retrieve and analyze dependency trees, and extract version information for key dependencies.

## Key Dependency Groups

This tool focuses on extracting version information for the following dependency groups:

### Kotlin

- `org.jetbrains.kotlin:kotlin-*` - Kotlin standard library and related tools
  - `kotlin-stdlib` - Kotlin standard library
  - `kotlin-reflect` - Kotlin reflection library
  - `kotlin-compiler-embeddable` - Kotlin compiler

### Kotlinx

- `org.jetbrains.kotlinx:kotlinx-*` - Kotlin extension libraries
  - `kotlinx-coroutines-core` - Coroutines core library
  - `kotlinx-serialization-core` - Serialization core library
  - `kotlinx-atomicfu` - Atomic operations library

### Skiko

- `org.jetbrains.skiko:skiko-*` - Skia binding library
  - `skiko` - Skia binding library main module

### AndroidX

- `androidx.*:*` - AndroidX libraries
  - `androidx.compose.runtime:runtime` - Compose Runtime
  - `androidx.compose.ui:ui` - Compose UI
  - `androidx.lifecycle:*` - Lifecycle related libraries
  - `androidx.collection:collection` - Collection utility library

## Usage

For detailed usage instructions, see [SKILL.md](SKILL.md#usage).

## Dependency Tree Parsing

### Gradle Dependency Tree Format

Example Gradle dependency tree output format:

```text
commonMainResolvableDependenciesMetadata
+--- org.jetbrains.kotlin:kotlin-stdlib:2.2.20
+--- org.jetbrains.compose.foundation:foundation:1.10.0
|    +--- org.jetbrains.compose.runtime:runtime:1.10.0
|    |    \--- androidx.compose.runtime:runtime:1.10.0
|    |         +--- org.jetbrains.kotlin:kotlin-stdlib:2.0.21 -> 2.2.20
|    |         +--- org.jetbrains.kotlinx:kotlinx-coroutines-core:1.9.0
|    |         \--- org.jetbrains.kotlinx:atomicfu:0.27.0
+--- org.jetbrains.skiko:skiko:0.9.37.3
```

### Key Symbol Descriptions

- `+---`: Direct dependency
- `|`: Transitive dependency level
- `\---`: Last transitive dependency
- `->`: Version upgrade marker (e.g., `1.8.21 -> 2.2.20`)
- `(*)`: Dependency already listed elsewhere
- `{strictly X.X.X}`: Strict version constraint (e.g., `{strictly 2.2.20} -> 2.2.20`)

### Parsing Rules

- Identify dependency coordinates (`group:artifact:version` format)
- Extract version numbers (note version upgrade markers `->`)
- Identify version constraints (such as `{strictly X.X.X}`), supporting format: `group:artifact:{strictly VERSION} -> VERSION`
- Prefer using the final resolved version after `->`
- When the same dependency appears multiple times, keep the larger version number (using semantic version comparison)
- Organize by categories: Kotlin, Kotlinx, Skiko, Compose Multiplatform, JetBrains AndroidX Lifecycle, JetBrains AndroidX SavedState, AndroidX

## Dependency Identification Patterns

### Kotlin Dependency Patterns

```text
org.jetbrains.kotlin:kotlin-stdlib:VERSION
org.jetbrains.kotlin:kotlin-reflect:VERSION
org.jetbrains.kotlin:kotlin-compiler-embeddable:VERSION
org.jetbrains.kotlin:kotlin-stdlib-jdk8:VERSION
org.jetbrains.kotlin:kotlin-stdlib-jdk7:VERSION
org.jetbrains.kotlin:kotlin-stdlib-common:VERSION
```

### Kotlinx Dependency Patterns

```text
org.jetbrains.kotlinx:kotlinx-coroutines-core:VERSION
org.jetbrains.kotlinx:kotlinx-coroutines-core-jvm:VERSION
org.jetbrains.kotlinx:kotlinx-serialization-core:VERSION
org.jetbrains.kotlinx:kotlinx-serialization-core-jvm:VERSION
org.jetbrains.kotlinx:kotlinx-atomicfu:VERSION
org.jetbrains.kotlinx:kotlinx-atomicfu-jvm:VERSION
```

### Skiko Dependency Patterns

```text
org.jetbrains.skiko:skiko:VERSION
```

### AndroidX Dependency Patterns

```text
androidx.compose.runtime:runtime:VERSION
androidx.compose.runtime:runtime-retain:VERSION
androidx.compose.runtime:runtime-saveable:VERSION
androidx.compose.runtime:runtime-annotation:VERSION
androidx.compose.ui:ui:VERSION
androidx.compose.foundation:foundation:VERSION
androidx.compose.animation:animation:VERSION
androidx.collection:collection:VERSION
androidx.annotation:annotation:VERSION
androidx.lifecycle:lifecycle-common:VERSION
androidx.lifecycle:lifecycle-runtime:VERSION
androidx.lifecycle:lifecycle-runtime-compose:VERSION
androidx.lifecycle:lifecycle-viewmodel:VERSION
androidx.savedstate:savedstate:VERSION
androidx.arch.core:core-common:VERSION
```

## Output Format

For detailed output format, see [SKILL.md](SKILL.md#output-format).

## Common Scenarios

- **Check specific version (recommended)**: Use `./scripts/compose-multiplatform-check-and-parse.sh VERSION` to complete dependency tree generation and report generation in one click
- **Check multiple versions (recommended)**: Use `./scripts/compose-multiplatform-check-and-parse.sh VERSION1 VERSION2 ...` to process multiple versions at once (executed sequentially)
- **Read existing results**: Directly read the `assets/dependency-checker/compose-multiplatform-checker/results/compose-multiplatform-dependencies-{VERSION}.txt` file
- **Generate dependency report only**: Use `python3 scripts/compose-multiplatform-parse-dependencies.py VERSION` to generate Markdown report (requires dependency tree file to already exist)

## Troubleshooting

### Issue 1: File Does Not Exist or Is Empty

**Symptoms**: Cannot find output file or file is empty

**Solution**:

1. Check if the `assets/dependency-checker/compose-multiplatform-checker/results/` directory exists
2. Confirm the version number is correct
3. If the file exists but is empty, use `./scripts/compose-multiplatform-check-and-parse.sh VERSION` to regenerate
4. Or manually execute the Gradle command to generate the dependency tree file

### Issue 2: Dependency Tree Parsing Error

**Symptoms**: Cannot correctly extract dependency versions

**Solution**:

1. Check if the Gradle output format is correct
2. Confirm if the dependency tree output is complete
3. Verify if the dependency coordinate format is correct

### Issue 3: Version Conflict Identification

**Symptoms**: Cannot identify version conflicts

**Solution**:

1. Pay attention to version upgrade markers `->`
2. Check strict version constraints `{strictly X.X.X}`
3. View dependency transitive paths

## Best Practices

- Prioritize reading files to avoid repeatedly executing commands
- Check if files exist and are not empty, if empty need to re-execute commands
- Each version's result files are stored independently
- When checking multiple versions, need to run commands sequentially, cannot execute in parallel
- Strictly follow output format specifications when generating reports

## Related Resources

- Main documentation: See [SKILL.md](SKILL.md)
- Output file location: `assets/dependency-checker/compose-multiplatform-checker/results/` directory
- Dependency tree file: `assets/dependency-checker/compose-multiplatform-checker/results/compose-multiplatform-dependencies-{VERSION}.txt`
- Dependency report file: `references/compose-multiplatform-dependencies-{VERSION}.md`
- Gradle official documentation: <https://docs.gradle.org/>
