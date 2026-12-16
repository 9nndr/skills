# Contributing

Keep changes in the private maintainer workflow. Read the [development guide](docs/development-guide.md) and [repository instructions](AGENTS.md), then update the smallest relevant skill, resource and test or evaluation definition. Use synthetic inputs and direct references to authoritative sources. Verify installation with temporary user directories.

Describe the problem, how routing or engineering behavior changes, and what you verified. Record assumptions and unverified hardware behavior. Review licensing before considering external content or repository distribution.

Run the validation and test commands in the [README](README.md#verify) with Python 3.11 or later. The suite uses disposable user and project directories and exercises the native wrappers. The CI matrix covers Windows, Ubuntu and macOS on Python 3.11 and 3.14. Record which jobs or host checks actually ran. Read the [compatibility matrix](docs/compatibility.md) before adding a host tool requirement.
