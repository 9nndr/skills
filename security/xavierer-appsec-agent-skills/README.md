# appsec-agent-skills

Application security scanning skills for AI coding agents. Drop these into any agent that supports the [agentskills.io](https://agentskills.io) open standard and get comprehensive security auditing — no external tools, no SaaS subscriptions, no CI pipeline changes.

The AI agent *is* the scanner. It reads your code, analyzes data flows, identifies vulnerabilities, and maps findings to compliance frameworks.

## Skills

| Skill | Description |
|-------|-------------|
| **security-audit** | Orchestrator — auto-detects your stack and runs applicable skills in sequence, producing a unified report |
| **llm-sast-scanner** | Static analysis for 34+ vulnerability classes with source-to-sink taint tracking |
| **dast-scanner** | Dynamic testing against running HTTP endpoints with crafted payloads |
| **dependency-audit** | Scans package manifests for known CVEs across npm, pip, maven, cargo, go, composer, bundler, and NuGet |
| **secrets-scanner** | Detects hardcoded credentials in source code, config files, and git history |
| **security-config-review** | Reviews Docker, Kubernetes, CI/CD, and web framework configurations for misconfigurations |
| **api-contract-testing** | Validates API behavior against OpenAPI/Swagger specs and discovers undocumented endpoints |
| **compliance-mapper** | Maps findings to OWASP Top 10, CWE, NIST SP 800-53, PCI DSS, and SANS/CWE Top 25 |
| **remediation-validator** | Re-scans after fixes to confirm vulnerabilities are resolved and detect regressions |

## Features

- **Language-agnostic** — works on any codebase: TypeScript, Python, Java, Go, Ruby, PHP, Rust, C#, and more
- **No external dependencies** — no CLI tools to install, no API keys to configure, no Docker images to pull
- **Compliance-ready** — findings map to OWASP Top 10 (2021), CWE Top 25, NIST 800-53 Rev 5, PCI DSS v4.0, and ISO 27001
- **Smart orchestration** — the security-audit skill auto-detects your tech stack and selectively runs only applicable scans
- **Platform-agnostic** — follows the [agentskills.io](https://agentskills.io) open standard, compatible with any supporting AI coding agent

## Installation

Copy the `skills/` directory into your project's agent skills location:

```bash
# Example for Claude Code
cp -r skills/* .claude/skills/

# Or clone and symlink
git clone https://github.com/<your-org>/appsec-agent-skills.git
ln -s appsec-agent-skills/skills/* .claude/skills/
```

Refer to your AI coding agent's documentation for the correct skills directory path.

## Usage

Once installed, trigger the skills through your agent:

- **Full audit**: "Run a security audit on this project"
- **SAST only**: "Scan this code for vulnerabilities"
- **Dependencies**: "Check my dependencies for known CVEs"
- **Secrets**: "Scan for hardcoded secrets"
- **Config review**: "Review my Docker and CI/CD configuration for security issues"
- **After fixing**: "Validate that my security fix resolved the vulnerability"

The orchestrator (`security-audit`) is the recommended entry point — it detects your stack and runs all applicable skills automatically.

## Compatibility

These skills follow the [agentskills.io](https://agentskills.io) open standard and work with any AI coding agent that supports it. Each skill is defined as a `SKILL.md` file with optional `references/` containing domain-specific knowledge that augments the agent's analysis.

## Acknowledgments

The `llm-sast-scanner` skill is based on [SunWeb3Sec/llm-sast-scanner](https://github.com/SunWeb3Sec/llm-sast-scanner), an LLM-powered static analysis tool for smart contract and application security. The original reference patterns and vulnerability detection methodology were adapted and extended to support additional vulnerability classes and the agentskills.io standard.

## License

MIT — see [LICENSE](LICENSE) for details.

This project includes work derived from [llm-sast-scanner](https://github.com/SunWeb3Sec/llm-sast-scanner) by [SunWeb3Sec](https://github.com/SunWeb3Sec), also licensed under MIT.
