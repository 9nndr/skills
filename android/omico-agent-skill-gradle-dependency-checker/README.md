# Gradle Dependency Checker - Agent Skill

An Agent Skill for checking and analyzing Gradle project dependencies, specifically designed for Compose Multiplatform projects. It can extract version information for key dependencies such as Kotlin, Kotlinx, Skiko, AndroidX, etc.

> **Note**: This skill follows the [Agent Skills open standard](https://cursor.com/docs/context/skills) and is not limited to Cursor IDE. It can be used in any IDE that supports Agent Skills, including but not limited to Cursor, Claude Code, Windsurf, etc.

## Features

- **Automatic Dependency Checking**: Executes Gradle dependency tree commands to obtain complete dependency information
- **Smart Parsing**: Extracts version information for key dependencies from the dependency tree
- **Markdown Reports**: Generates formatted dependency version reports
- **Categorized Organization**: Organizes dependencies by Kotlin, Kotlinx, Skiko, Compose Multiplatform, AndroidX, etc.
- **One-Click Scripts**: Provides convenient one-click scripts that automatically complete dependency tree generation and report generation

## Compatibility

This skill follows the Agent Skills open standard and can be used in the following IDEs:

- **Cursor IDE** - Project skills: `.cursor/skills/`, Personal skills: `~/.cursor/skills/`
- **Claude Code** - Supports Agent Skills standard
- **Windsurf** - Supports Agent Skills standard
- **Other IDEs that support Agent Skills**

> Skill directory paths may differ across IDEs. Please refer to each IDE's documentation. The paths above are examples for Cursor IDE.

## Installation

### Quick Installation (using Cursor IDE as an example)

**As a project skill (recommended for teams)**:

```bash
cd your-project
mkdir -p .cursor/skills
git clone https://github.com/Omico/agent-skill-gradle-dependency-checker.git .cursor/skills/gradle-dependency-checker
chmod +x .cursor/skills/gradle-dependency-checker/scripts/*.sh
```

**As a personal skill (recommended for personal use)**:

```bash
mkdir -p ~/.cursor/skills
git clone https://github.com/Omico/agent-skill-gradle-dependency-checker.git ~/.cursor/skills/gradle-dependency-checker
chmod +x ~/.cursor/skills/gradle-dependency-checker/scripts/*.sh
```

> **Tip**: Installation paths for other IDEs may differ. Please refer to the Agent Skills documentation for your specific IDE.

After installation, restart your IDE to use the skill.

## Quick Start

### 1. Check Dependency Reports

In an IDE that supports Agent Skills, directly ask the AI:

```txt
Check the dependency versions for Compose Multiplatform 1.10.0
```

The AI will automatically find or generate dependency reports.

### 2. Generate Dependency Reports

If you need to generate a new dependency report, you can manually execute the script:

```bash
# Process a single version
./scripts/compose-multiplatform-check-and-parse.sh 1.10.0

# Process multiple versions
./scripts/compose-multiplatform-check-and-parse.sh 1.9.3 1.10.0 1.8.2
```

## Directory Structure

```txt
gradle-dependency-checker/
├── README.md              # This file
├── SKILL.md               # Main skill document (required)
├── LICENSE                # Apache License 2.0
├── scripts/               # Utility scripts
│   ├── compose-multiplatform-check-and-parse.sh
│   └── compose-multiplatform-parse-dependencies.py
├── assets/                # Gradle check project
│   └── dependency-checker/
│       ├── compose-multiplatform-checker/
│       │   └── results/   # Dependency tree output files (generated)
│       └── ...
└── references/            # Reference documentation and dependency reports (generated)
    ├── REFERENCE.md       # Reference documentation
    └── compose-multiplatform-dependencies-{VERSION}.md
```

## Usage

### Using in IDEs that Support Agent Skills

After installation, the AI assistant will automatically recognize this skill. When you ask questions about Gradle dependency checking, the AI will:

1. First check if a dependency report for the corresponding version already exists
2. If it doesn't exist, prompt you to execute the script to generate it
3. Read and display dependency version information

### Manual Script Usage

#### One-Click Script (Recommended)

```bash
# Process a single version
./scripts/compose-multiplatform-check-and-parse.sh 1.10.0

# Process multiple versions (executed sequentially)
./scripts/compose-multiplatform-check-and-parse.sh 1.9.3 1.10.0 1.8.2
```

## Output Format

The generated dependency report follows this format:

```markdown
# Compose Multiplatform 1.10.0 Dependencies

## Kotlin
- `org.jetbrains.kotlin:kotlin-stdlib`: **2.2.20**

## Kotlinx
- `org.jetbrains.kotlinx:atomicfu`: **0.27.0**
- `org.jetbrains.kotlinx:kotlinx-coroutines-core`: **1.9.0**

## Skiko
- `org.jetbrains.skiko:skiko`: **0.9.37.3**

## Compose Multiplatform
- `org.jetbrains.compose.runtime:runtime`: **1.10.0**
...
```

## Supported Dependency Types

- **Kotlin**: Kotlin standard library and related tools
- **Kotlinx**: Kotlin extension libraries (coroutines, serialization, atomicfu, etc.)
- **Skiko**: Skia binding library
- **Compose Multiplatform**: Compose Multiplatform related libraries
- **JetBrains AndroidX Lifecycle**: AndroidX Lifecycle libraries maintained by JetBrains
- **JetBrains AndroidX SavedState**: AndroidX SavedState libraries maintained by JetBrains
- **AndroidX**: Standard AndroidX libraries

## System Requirements

- **Python 3**: For parsing dependency tree scripts
- **Gradle**: For executing dependency checks (Gradle Wrapper included)
- **Bash**: For executing one-click scripts (macOS/Linux)

## Technical Details

### Dependency Parsing Features

- Supports standard dependency format: `group:artifact:version`
- Supports version upgrade markers: `version -> finalVersion`
- Supports strict version constraints: `{strictly version} -> finalVersion`
- Uses semantic version comparison to ensure version number accuracy

### Script Features

- **Auto-skip**: If dependency tree files already exist and are not empty, skips the generation step
- **Batch Processing**: Supports processing multiple versions at once (executed sequentially)
- **Error Handling**: Comprehensive error messages and failure handling

## Contributing

Issues and Pull Requests are welcome!

## License

This project is licensed under the [Apache License 2.0](LICENSE).
