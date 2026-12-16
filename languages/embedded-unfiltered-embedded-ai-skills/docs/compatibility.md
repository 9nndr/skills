# Compatibility

- **Deployment** targets native Windows 10/11, Linux (including Ubuntu and Debian), WSL2 and macOS. Use Python 3.11+, PyYAML 6.x and a local filesystem that supports file locking and exclusive renames. Use a local drive on Windows, the distro filesystem in WSL2 and a regular local volume on Linux and macOS. Keep skills and installer state on the same filesystem. Network shares, redirected symlink/junction paths and cross-volume transactions are outside the supported layout.
- **Discovery** follows the OpenAI user scope under `$HOME/.agents/skills` and repository scope under `.agents/skills`. `CODEX_HOME` selects the global instruction profile. The skill library is a source checkout until installed. Codex version, organization policy, disabled skills, same-name definitions and remote runtime paths can affect discovery and activation. [OpenAI skills](https://learn.chatgpt.com/docs/build-skills) · [OpenAI instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
- **Local inventory** during initial development found the bundled Skill Creator and Skill Installer, other system skills and document, browser and site-related plugins. The inspected skill and plugin cache directories showed no Superpowers installation. Upstream docs informed the integration. Runtime plugin availability varies by client and account.
- **Engineering scope** covers C, C++, Python and the listed embedded stacks. Skills guide work against the selected MCU, board, toolchain and SDK evidence. Exact device and library behavior depends on those versions. Use project-owned hardware, credentials and procedures for physical verification.
- **Operational risks** include manual edits made during deployment, mount changes, sudden power loss and malformed local ownership state. Close an editor before pruning retained originals. Recovery archives can contain late edits. Each skill is a separate commit of deployment state. A profile can partially succeed and an interrupted transaction can require manual recovery.
- **Dependencies** are Python and PyYAML for validation and installation. PowerShell and Bash are optional launchers. The installed utilities use Python's standard library. ShellCheck and Superpowers are optional. [PyYAML license](https://github.com/yaml/pyyaml/blob/main/LICENSE) · [Superpowers license](https://github.com/obra/superpowers/blob/main/LICENSE)

## Host compatibility

| Operation | Native Windows | Linux | WSL2 | macOS |
| --- | --- | --- | --- | --- |
| Install, validate and manage skills | PowerShell or Python | Bash or Python | Bash or Python in distro | Bash or Python |
| User discovery | User profile under `.agents/skills` | Home under `.agents/skills` | Linux home under `.agents/skills` | Home under `.agents/skills` |
| Project discovery | Project `.agents/skills` | Same | Same in distro | Same |
| Offline diagnostic utilities | Python | Python | Python | Python |
| Run Linux kernel, systemd or Yocto workflows locally | Use a Linux environment | Depends on target and distro | Check kernel, systemd and Yocto requirements | Use a Linux environment |
| Installer lifecycle and regression evidence | Windows 11 local tests and hosted Windows CI | Ubuntu hosted CI | Unverified | macOS hosted CI |

All six hosted jobs passed on Python 3.11 and 3.14 for the merged implementation. These jobs verify the installer and regression suite. Native Windows 11 runtime checks separately verified all 45 user-scoped skills with no missing or duplicate library entries and confirmed the optional global instructions were loaded. Hosted jobs did not exercise Codex discovery on Linux or macOS. [Merged implementation CI](https://github.com/embedded-unfiltered/embedded-ai-skills/actions/runs/47688819440)

Windows 10 and WSL2 have not been run. Recovery tests exercise process interruption. Power-loss durability remains unverified and is outside the atomic namespace guarantee described in [maintenance](maintenance.md#interrupted-transaction).

WSL2 is a separate Codex environment. When Codex runs natively, install to the Windows profile. When it runs in a WSL2 distribution, install to that distribution's Linux home. See [installation](installation.md) for both scopes.

On Windows, ordinary drive-letter paths longer than 260 characters require Win32 long-path support enabled on the host and a compatible Python executable. Explicit `\\?\` paths and UNC paths are rejected. If the host policy restricts long paths, choose a shorter checkout or project path. [Python Windows path guidance](https://docs.python.org/3.11/using/windows.html#removing-the-max-path-limitation)

For isolated Windows runtime tests, redirecting `USERPROFILE` changes Python's installation destination, but the tested Codex binary resolves the real Windows profile independently. A temporary `CODEX_HOME` can be used to probe its legacy user discovery path without using the real profile. [Upstream Windows isolation report](https://github.com/openai/codex/issues/56659)

## Skill classification

All 45 definitions can be read and applied to source or supplied evidence on any host. These groups classify what can actually run on the host.

| Class | Skills | Constraints |
| --- | --- | --- |
| 1 · Cross-platform | `datasheet-analysis`, `embedded-architecture`, `embedded-review`, `engineering-calculators`, `engineering-risk-analysis`, `firmware-reliability`, `hardware-analysis`, `production-failure-analysis`, `requirements-engineering`, `system-design-review`, `technical-documentation` | Local reasoning or offline analysis with supplied evidence. Calculator commands require Python. |
| 2 · Cross-platform with task dependencies | `bluetooth-development`, `bootloader-ota`, `build-system-engineering`, `cellular-connectivity`, `ci-cd-engineering`, `communication-protocols`, `cortex-m-fault-analysis`, `cross-compilation`, `driver-development`, `embedded-c-cpp`, `embedded-debugging`, `embedded-multimedia`, `embedded-security`, `embedded-storage`, `esp32-development`, `firmware-development`, `firmware-logging`, `firmware-performance`, `firmware-refactoring`, `firmware-release-management`, `firmware-testing`, `freertos-development`, `gnss-development`, `hardware-validation`, `iot-networking`, `memory-optimization`, `network-debugging`, `power-optimization`, `python-engineering`, `quectel-development`, `rtos-debugging`, `stm32-development` | Builds, captures, programming and bench tasks depend on the actual SDK, host tools, drivers, hardware and target. |
| 3 · Linux operations by design | `embedded-linux-development`, `yocto-development` | Kernel tracing, systemd diagnostics and Yocto builds require an appropriate Linux environment. Source review and offline BitBake log analysis work on every listed host. |
| 4 · Unsupported host operation | Direct execution of the Linux tasks above on native Windows or macOS, and tasks requiring a missing or incompatible vendor toolchain | Use a supported execution environment and bring back the artifacts. WSL2 suitability depends on the task. |

## Bundled utility classification

| Class | Scripts | Host and input requirements |
| --- | --- | --- |
| 1 · Cross-platform | `calculate.py`, `memory-report.py`, `fault-registers.py`, `firmware-log.py`, `at-log.py`, `nmea-log.py`, `bitbake-log.py`, `task-stats.py`, `trace-stats.py` | Python standard library on all four hosts. Tools consume local artifacts. BitBake itself runs separately. |
| 2 · Cross-platform with dependency | `deploy.py`, `validate-skills.py`, `skill-tokens.py` | Python 3.11+ and PyYAML. Deployment uses the platform's native filesystem operations. |
| 3 · Platform wrappers | `install`, `update`, `uninstall`, `list-skills`, `validate`, `recover` | `.ps1` launchers use Windows PowerShell or PowerShell on Windows. `.sh` launchers use Bash on Linux, WSL2 and macOS. |

The firmware analyzers accept files from Windows-hosted toolchains when the file format matches, including GNU linker maps, ELF files and GNU `size -A` reports. They do not spawn toolchain programs. For commands suggested by a skill, resolve the exact configured compiler or binutils executable and check its version before capture. See [diagnostic utilities](diagnostic-utilities.md).
