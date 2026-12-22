# Local changes

Everything here is a copy of a public GitHub repo at the commit pinned in `sources.tsv`, except 218 files that were edited before publishing.

GitHub refuses a push that contains strings shaped like live API keys, and these upstream files use real-looking example credentials in their documentation, tests and secret-scanning fixtures. Only the credential-shaped literal was replaced, with a placeholder (`sk_live_EXAMPLE_REDACTED`, `AKIAEXAMPLEREDACT`, `ghp_EXAMPLE_REDACTED`, `github_pat_EXAMPLE_REDACTED`, `xoxb-EXAMPLE-REDACTED`, `dt0c01.EXAMPLE_REDACTED.EXAMPLE`, and a similar placeholder for each provider). Nothing else in those files changed. Diff against upstream to confirm.

Most of them sit in the security, backend and MCP packs, which is expected: a secret scanner, or a skill about secret handling, has to contain fake secrets to illustrate the rule.

| File | What was replaced |
| --- | --- |
| `android/hoangnguyen0403-agent-skills-standard/.gitleaks.toml` | Stripe-shaped example key |
| `android/hoangnguyen0403-agent-skills-standard/mcp/test/retrospective-aggregate.spec.ts` | AWS-shaped access key id, Anthropic-shaped key |
| `android/hoangnguyen0403-agent-skills-standard/mcp/test/retrospective-permission-requests.spec.ts` | AWS-shaped access key id, Anthropic-shaped key, GitHub fine-grained token, Slack-shaped bot token, Stripe-shaped example key |
| `android/hoangnguyen0403-agent-skills-standard/scripts/sync-smoke/controls.mjs` | GitHub-shaped token |
| `android/hoangnguyen0403-agent-skills-standard/scripts/sync-smoke/run.mjs` | GitHub-shaped token |
| `android/tungnk123-mobile-best-practices/cli/assets/data/code-snippets.csv` | Stripe-shaped example key |
| `android/tungnk123-mobile-best-practices/cli/assets/data/performance.csv` | Stripe-shaped example key |
| `android/tungnk123-mobile-best-practices/src/mobile-best-practices/data/code-snippets.csv` | Stripe-shaped example key |
| `android/tungnk123-mobile-best-practices/src/mobile-best-practices/data/performance.csv` | Stripe-shaped example key |
| `android/vantaflow-claude-skills-collection/dev-skills/rest-api-designer/SKILL.md` | Stripe-shaped example key |
| `android/vantaflow-claude-skills-collection/manuals/dev-rest-api-designer.html` | Stripe-shaped example key |
| `android/vantaflow-claude-skills-collection/skills/dev-rest-api-designer/SKILL.md` | Stripe-shaped example key |
| `backend/nitinjain999-platform-skills/plugins/platform-skills/references/kingfisher.md` | AWS-shaped access key id, GitHub-shaped token |
| `backend/nitinjain999-platform-skills/plugins/platform-skills/skills/kingfisher/SKILL.md` | AWS-shaped access key id |
| `backend/nitinjain999-platform-skills/references/kingfisher.md` | AWS-shaped access key id, GitHub-shaped token |
| `backend/nitinjain999-platform-skills/skills/kingfisher/SKILL.md` | AWS-shaped access key id |
| `data-ml/dagster-io-skills/plugins/dagster/skills/migrating-airflow-to-dagster/scripts/tests/fixtures_connections/export_with_fake_secrets.json` | AWS-shaped access key id, Slack-shaped bot token |
| `databases/kineticadb-agent-skills/knowledge/ddl-reference.md` | AWS-shaped access key id |
| `databases/kineticadb-agent-skills/plugins/kinetica/skills/kinetica-code/references/ddl-reference.md` | AWS-shaped access key id |
| `databases/kineticadb-agent-skills/plugins/kinetica/skills/kinetica-execute/references/ddl-reference.md` | AWS-shaped access key id |
| `databases/kineticadb-agent-skills/skills/kinetica-code/references/ddl-reference.md` | AWS-shaped access key id |
| `databases/kineticadb-agent-skills/skills/kinetica-execute/references/ddl-reference.md` | AWS-shaped access key id |
| `design/cathrynlavery-diagram-design/scripts/test-report-issue.py` | Anthropic-shaped key |
| `design/smukh-a11y-agent-skills/tests/unit/security.test.ts` | GitHub-shaped token |
| `devops/akin-ozer-cc-devops-skills/devops-skills-plugin/skills/ansible-validator/references/security_checklist.md` | AWS-shaped access key id |
| `devops/akin-ozer-cc-devops-skills/devops-skills-plugin/skills/gitlab-ci-validator/docs/best-practices.md` | AWS-shaped access key id |
| `devops/akin-ozer-cc-devops-skills/devops-skills-plugin/skills/gitlab-ci-validator/docs/common-issues.md` | Stripe-shaped example key |
| `devops/akin-ozer-cc-devops-skills/devops-skills-plugin/skills/jenkinsfile-validator/examples/bad-declarative-pipeline.Jenkinsfile` | AWS-shaped access key id |
| `devops/akin-ozer-cc-devops-skills/devops-skills-plugin/skills/loki-config-generator/references/best_practices.md` | AWS-shaped access key id |
| `devops/akin-ozer-cc-devops-skills/devops-skills-plugin/skills/makefile-generator/docs/security-guide.md` | AWS-shaped access key id |
| `devops/anmolnagpal-devops-skills/skills/gitlab-ci/evals/cases/bad-ci-shared-job-static-keys/.gitlab-ci.yml` | AWS-shaped access key id |
| `devops/anmolnagpal-devops-skills/skills/kubernetes/evals/cases/bad-values-secret-latest-noprobes/values.yaml` | AWS-shaped access key id |
| `devops/awslabs-agent-plugins/tools/evals/databases-on-aws/dsql/scripts/test_run_functional_evals.py` | AWS-shaped access key id, Anthropic-shaped key, GitHub fine-grained token |
| `devops/bagelhole-devops-security-agent-skills/infrastructure/it/startup-it-troubleshooting/SKILL.md` | Slack-shaped bot token |
| `devops/cogni-ai-ou-cogni-ai-agent-skills/security-audit/references/secret-patterns.md` | AWS-shaped access key id |
| `devops/docker-skills/scripts/test_content_risk.py` | AWS-shaped access key id, GitHub-shaped token |
| `devops/dynatrace-dynatrace-for-ai/skills/dt-alerting/references/anomaly-detectors.md` | OpenAI-shaped key |
| `devops/dynatrace-dynatrace-for-ai/skills/dt-sec-insights/references/detections.md` | OpenAI-shaped key |
| `devops/dynatrace-dynatrace-for-ai/skills/dt-upgrade/references/shared/metric-transpiler/.dtmigration.example` | Dynatrace API token |
| `devops/getsentry-skills/skills/security-review/references/supply-chain.md` | AWS-shaped access key id |
| `devops/grafana-skills/skills/grafana-cloud/infrastructure/references/clouds-and-hosts.md` | AWS-shaped access key id |
| `devops/kyunghwankim-devs-kubegap/tests/test_collect_tools.py` | AWS-shaped access key id |
| `devops/modulestf-modulestf/.agents/skills/terraform-module-pr-review/references/plan-runner/smoke.sh` | AWS-shaped access key id |
| `devops/modulestf-modulestf/tests/render-comment-test.sh` | AWS-shaped access key id |
| `devops/terramate-io-agent-skills/skills/terraform-best-practices/AGENTS.md` | AWS-shaped access key id |
| `devops/terramate-io-agent-skills/skills/terraform-best-practices/rules/security-credentials.md` | AWS-shaped access key id |
| `devops/terramate-io-agent-skills/skills/terraform-best-practices/rules/security-no-hardcoded-secrets.md` | AWS-shaped access key id |
| `flutter/draz26648-flutter_craft_skills/plugins/flutter-code-quality/skills/review-gate/scripts/check.sh` | Stripe-shaped example key |
| `flutter/draz26648-flutter_craft_skills/scripts/test_check_sh.sh` | Stripe-shaped example key |
| `gamedev/kanaworksai-hue-effekseer-vfx-skill/tests/test_privacy.py` | GitHub-shaped token |
| `general/alirezarezvani-claude-code-skill-factory/generated-skills/hook-factory/examples/security-scan/README.md` | AWS-shaped access key id |
| `general/alirezarezvani-claude-skills/engineering/coding-agent-rollout/skills/coding-agent-rollout/scripts/mcp_plugin_inventory.py` | GitHub-shaped token |
| `general/alirezarezvani-claude-skills/engineering/skills/coding-agent-rollout/scripts/mcp_plugin_inventory.py` | GitHub-shaped token |
| `general/alirezarezvani-claude-skills/engineering/terraform-patterns/skills/terraform-patterns/scripts/tf_security_scanner.py` | AWS-shaped access key id |
| `general/alirezarezvani-claude-skills/productivity/handoff/skills/session-handoff/references/redaction_checklist.md` | AWS-shaped access key id |
| `general/alirezarezvani-claude-skills/productivity/handoff/skills/session-handoff/scripts/redaction_linter.py` | AWS-shaped access key id, GitHub-shaped token |
| `general/alivirgo-major-ai-skills/skills/never-paste-private-passwords/SKILL.md` | AWS-shaped access key id |
| `general/aratkruglik-claude-sdlc/plugins/sdlc/hooks/test-run-guards.sh` | AWS-shaped access key id |
| `general/bayramannakov-claude-reflect/mod/hooks/reflect.test.tsx` | AWS-shaped access key id, GitHub-shaped token |
| `general/brenoepics-video-to-skill/crates/extractor/src/compile/safety/patterns.rs` | AWS-shaped access key id, GitHub-shaped token, Slack-shaped bot token, npm token |
| `general/brenoepics-video-to-skill/crates/extractor/src/compile/safety/tests.rs` | AWS-shaped access key id |
| `general/brenoepics-video-to-skill/crates/extractor/tests/compile_checks_safety.rs` | AWS-shaped access key id |
| `general/brenoepics-video-to-skill/crates/extractor/tests/compile_safety.rs` | AWS-shaped access key id, GitHub-shaped token |
| `general/brenoepics-video-to-skill/crates/extractor/tests/compile_v2.rs` | AWS-shaped access key id |
| `general/codejunkie99-agentic-stack/.agent/tools/_cli.py` | AWS-shaped access key id, GitHub-shaped token |
| `general/codejunkie99-agentic-stack/tests/test_claude_code_hook.py` | Stripe-shaped example key |
| `general/codejunkie99-agentic-stack/tests/test_orchestration_evolution_memory.py` | AWS-shaped access key id |
| `general/curiouslearner-devkit/skills/secret-scanner/SKILL.md` | AWS-shaped access key id, GitHub-shaped token, SendGrid-shaped key, Stripe-shaped example key |
| `general/deadinternetstudios-100x-engineer-skill/test/trust-skill-lint.test.mjs` | AWS-shaped access key id |
| `general/georgekhananaev-claude-skills-vault/mcp-servers/slack/README.md` | Slack-shaped bot token |
| `general/giuseppe-trisciuoglio-developer-kit/plugins/developer-kit-aws/skills/aws/aws-cli-beast/references/networking-security-hardened.md` | AWS-shaped access key id |
| `general/jayrha-agent-skills/secrets-manager/SKILL.md` | Stripe-shaped example key |
| `general/jayrha-agent-skills/secrets-manager/examples/remediate-leaked-aws-key.md` | AWS-shaped access key id |
| `general/jayrha-agent-skills/secrets-manager/references/leak-remediation.md` | Stripe-shaped example key |
| `general/jggomez-expert-ai-developer-skills/tests/integration/test_shared_context_handoff.py` | AWS-shaped access key id |
| `general/jggomez-expert-ai-developer-skills/tests/unit/test_shared_context_mcp.py` | AWS-shaped access key id |
| `general/jggomez-expert-ai-developer-skills/tests/unit/test_shared_context_scripts.py` | AWS-shaped access key id |
| `general/jggomez-expert-ai-developer-skills/tests/unit/test_skills_scripts.py` | AWS-shaped access key id |
| `general/magnus919-agent-skills/qa-methodology/references/security-testing.md` | AWS-shaped access key id |
| `general/magnus919-agent-skills/qa-methodology/references/test-data-management.md` | AWS-shaped access key id |
| `general/magnus919-agent-skills/slack/tests/test_slack_cli.py` | Slack-shaped bot token |
| `general/magnus919-agent-skills/vercel-eve/assets/slack-channel-fixture/agent/channels/slack.ts` | Slack-shaped bot token |
| `general/majiayu000-spellbook/tests/test_threads_run_log.py` | GitHub-shaped token |
| `general/microsoft-skill-recorder/electron/sensitive/frame-heuristics.test.ts` | AWS-shaped access key id, GitHub-shaped token |
| `general/microsoft-skill-recorder/electron/sensitive/frame-redact.test.ts` | GitHub-shaped token |
| `general/microsoft-skill-recorder/evals/sensitive/fixtures/templates.ts` | AWS-shaped access key id, GitHub-shaped token |
| `general/microsoft-skill-recorder/evals/sensitive/frames.ts` | GitHub-shaped token |
| `general/microsoft-skill-recorder/evals/sensitive/ocr-images.ts` | GitHub-shaped token |
| `general/mrjonathanm-claude-skills/skills/security-reviewer/references/secret-scanning.md` | AWS-shaped access key id |
| `general/patricio0312rev-skills/security/secrets-scanner/SKILL.md` | Stripe-shaped example key |
| `general/rustyrazorblade-skills/plugins/easy-db-lab/tests/fixtures/redact/cases.tsv` | AWS-shaped access key id |
| `general/rustyrazorblade-skills/plugins/easy-db-lab/tests/test-report.sh` | AWS-shaped access key id |
| `general/sangrokjung-claude-forge/.github/workflows/validate.yml` | AWS-shaped access key id, GitHub-shaped token |
| `general/sangrokjung-claude-forge/scripts/install-precommit.sh` | AWS-shaped access key id |
| `general/sangrokjung-claude-forge/skills/security-compliance/reference/security-architecture.md` | AWS-shaped access key id |
| `general/softspark-ai-toolkit/tests/test_strip_private.bats` | AWS-shaped access key id, GitHub-shaped token |
| `general/terminalskills-skills/skills/crossplane/SKILL.md` | AWS-shaped access key id |
| `general/terminalskills-skills/skills/crossplane/_scores.json` | AWS-shaped access key id |
| `general/tw93-waza/tests/python/test_health_conversations.py` | GitHub fine-grained token |
| `general/tw93-waza/tests/python/test_health_skill_security_scan.py` | GitHub fine-grained token |
| `general/vmobifystudio-app-dev-team/scripts/test.sh` | AWS-shaped access key id, GitHub-shaped token |
| `general/wanshuiyin-auto-claude-code-research-in-sleep/tests/test_threat_scan.py` | AWS-shaped access key id |
| `general/waybarrios-opencode-power-pack/tests/behavioral-evals.test.mjs` | AWS-shaped access key id |
| `general/yaojingang-yao-meta-skill/tests/verify_trust_check.py` | GitHub-shaped token |
| `general/yusufkaraaslan-skill_seekers/docs/reference/ENVIRONMENT_VARIABLES.md` | Anthropic-shaped key, GitHub-shaped token |
| `general/yusufkaraaslan-skill_seekers/docs/zh-CN/reference/ENVIRONMENT_VARIABLES.md` | Anthropic-shaped key, GitHub-shaped token |
| `general/yusufkaraaslan-skill_seekers/src/skill_seekers/cli/storage/s3_storage.py` | AWS-shaped access key id |
| `general/zebbern-claude-code-guide/skills/code-vuln-audit/SKILL.md` | AWS-shaped access key id |
| `integrations/bitwize-music-studio-claude-ai-music-skills/config/config.example.yaml` | AWS-shaped access key id |
| `integrations/bitwize-music-studio-claude-ai-music-skills/reference/cloud/setup-guide.md` | AWS-shaped access key id |
| `integrations/kajisho5-transcription-skill/tests/test_vocab.py` | AWS-shaped access key id |
| `integrations/paymobaccept-paymob-ai-integration-skill/skills/paymob-integration/references/intention-api.md` | Stripe-shaped test key |
| `integrations/workos-skills/scripts/tests/eval-scorer.spec.ts` | Stripe-shaped example key |
| `ios/ivan-magda-swift-security-skill/swift-security-expert/references/compliance-owasp-mapping.md` | Stripe-shaped example key |
| `ios/ivan-magda-swift-security-skill/swift-security-expert/references/credential-storage-patterns.md` | Stripe-shaped example key |
| `ios/rshankras-claude-code-apple-skills/tools/lint-fixtures/security/violation/Secrets.swift` | Stripe-shaped example key |
| `languages/anyorgname-php-skills/knowledge/atoms/audit/security/security.example-owasp-findings.yaml` | Stripe-shaped example key |
| `languages/anyorgname-php-skills/skills/audit/security/references/examples.md` | Stripe-shaped example key |
| `languages/asyrafhussin-agent-skills/skills/api-design-patterns/AGENTS.md` | Stripe-shaped example key |
| `languages/asyrafhussin-agent-skills/skills/api-design-patterns/rules/sec-sensitive-data.md` | Stripe-shaped example key |
| `languages/asyrafhussin-agent-skills/skills/react-vite-best-practices/AGENTS.md` | Stripe-shaped example key |
| `languages/asyrafhussin-agent-skills/skills/react-vite-best-practices/rules/env-sensitive-data.md` | Stripe-shaped example key |
| `languages/asyrafhussin-agent-skills/skills/technical-debt/AGENTS.md` | AWS-shaped access key id, Stripe-shaped example key |
| `languages/asyrafhussin-agent-skills/skills/technical-debt/rules/security-secrets-in-code.md` | AWS-shaped access key id, Stripe-shaped example key |
| `languages/kid-sid-claude-spellbook/skills/security/skill.md` | Stripe-shaped example key |
| `languages/matdev83-golang-curated-agent-skills/skills/golang-security/references/secrets.md` | AWS-shaped access key id |
| `languages/rubyroidlabs-rails-audit-skill/agents/gitleaks_agent.md` | AWS-shaped access key id |
| `languages/samber-cc-skills-golang/skills/golang-security/references/secrets.md` | AWS-shaped access key id |
| `languages/zakariaf-reactnative-skills/skills/app-variants-and-environment/tests/fixtures/check-variant-bundle/CASES.json` | OpenAI-shaped key |
| `mcp/microsoft-skills/.github/plugins/microsoft-365-agents-toolkit/skills/teams-app-developer/experts/bridge/rest-only-integration-ts.md` | Slack-shaped bot token |
| `mcp/microsoft-skills/.github/plugins/microsoft-365-agents-toolkit/skills/teams-app-developer/experts/deploy/aws-bot-deploy-ts.md` | Slack-shaped bot token |
| `mcp/microsoft-skills/.github/plugins/microsoft-365-agents-toolkit/skills/teams-app-developer/experts/deploy/azure-bot-deploy-ts.md` | Slack-shaped bot token |
| `mcp/microsoft-skills/.github/plugins/microsoft-365-agents-toolkit/skills/teams-app-developer/toolkit/environments.md` | Slack-shaped bot token |
| `release-ci/devsemih-appstore-review-skill/evals/expo-subscription-app/EXPECTED.md` | Stripe-shaped example key |
| `release-ci/devsemih-appstore-review-skill/evals/expo-subscription-app/project/lib/partners.ts` | Stripe-shaped example key |
| `release-ci/kelvinkosbab-appbootstrapai/tests/test_audit.py` | Anthropic-shaped key |
| `release-ci/mikehasa-golive-skill/test/checks.test.ts` | Stripe-shaped example key |
| `release-ci/sudais-khalid-vibe-ship/tests/fixtures/bad/Dockerfile` | AWS-shaped access key id |
| `security/akashrpatil-awesome-offensive-security-skills/skills/penetration-testing/mobile/android-apk-reverse-engineering/SKILL.md` | AWS-shaped access key id |
| `security/cdmx-in-security-review/WRITEUP.md` | AWS-shaped access key id |
| `security/cdmx-in-security-review/plugin/security-audit/references/preflight.md` | AWS-shaped access key id |
| `security/dmdhrumilmistry-indra/plugins/indra/skills/sh-kb-secrets/SKILL.md` | AWS-shaped access key id |
| `security/dmdhrumilmistry-indra/skills/sh-kb-secrets/SKILL.md` | AWS-shaped access key id |
| `security/dmdhrumilmistry-indra/tools/indra/src/review.rs` | GitHub-shaped token |
| `security/elementalsouls-claude-bughunter/docs/verification/phase2j-cloud-localstack.md` | AWS-shaped access key id, Stripe-shaped example key |
| `security/elementalsouls-claude-bughunter/engine/test_verifier.py` | AWS-shaped access key id |
| `security/elementalsouls-claude-bughunter/engine/test_verifier_redaction.py` | AWS-shaped access key id |
| `security/elementalsouls-claude-bughunter/scripts/lint_skills.py` | AWS-shaped access key id |
| `security/elementalsouls-claude-bughunter/skills/offensive-osint/references/helpers-and-automation.md` | AWS-shaped access key id |
| `security/elementalsouls-claude-bughunter/skills/offensive-osint/scripts/secret_scan.py` | AWS-shaped access key id |
| `security/elementalsouls-claude-bughunter/tests/test_secret_scan_skip_dirs.py` | AWS-shaped access key id |
| `security/elementalsouls-claude-osint/.claude/skills/run-claude-osint/SKILL.md` | AWS-shaped access key id |
| `security/elementalsouls-claude-osint/.claude/skills/run-claude-osint/smoke.sh` | AWS-shaped access key id |
| `security/elementalsouls-claude-osint/.github/workflows/lint.yml` | AWS-shaped access key id, GitHub-shaped token |
| `security/elementalsouls-claude-osint/docs/usage.md` | AWS-shaped access key id |
| `security/elementalsouls-claude-osint/examples/04-secret-hunting.md` | AWS-shaped access key id |
| `security/elementalsouls-claude-osint/skills/offensive-osint/SKILL.md` | AWS-shaped access key id |
| `security/elementalsouls-claude-osint/skills/offensive-osint/scripts/secret_scan.py` | AWS-shaped access key id |
| `security/elementalsouls-claude-osint/tests/fixtures/engagements/vuln.example/ev/js/js-secrets.txt` | AWS-shaped access key id |
| `security/elementalsouls-claude-osint/tests/smoke-test-prompts.md` | AWS-shaped access key id |
| `security/elsfa7-110-hermes-bughunter/docs/verification/phase2j-cloud-localstack.md` | AWS-shaped access key id, Stripe-shaped example key |
| `security/elsfa7-110-hermes-bughunter/engine/test_verifier.py` | AWS-shaped access key id |
| `security/elsfa7-110-hermes-bughunter/scripts/lint_skills.py` | AWS-shaped access key id |
| `security/elsfa7-110-hermes-bughunter/skills/offensive-osint/references/helpers-and-automation.md` | AWS-shaped access key id |
| `security/elsfa7-110-hermes-bughunter/skills/offensive-osint/scripts/secret_scan.py` | AWS-shaped access key id |
| `security/elsfa7-110-hermes-bughunter/tests/test_secret_scan_skip_dirs.py` | AWS-shaped access key id |
| `security/ersinkoc-security-check/skills/sc-secrets/SKILL.md` | AWS-shaped access key id |
| `security/goldenwing-360-claude-security-skills/object-storage-security/SKILL.md` | AWS-shaped access key id |
| `security/goldenwing-360-claude-security-skills/secret-hygiene/SKILL.md` | AWS-shaped access key id |
| `security/hypnguyen1209-offensive-claude/tests/scripts/coding-mastery/test_redact_headers.py` | GitHub-shaped token |
| `security/hypnguyen1209-offensive-claude/tests/scripts/coding-mastery/test_secret_scan.py` | AWS-shaped access key id, GitHub-shaped token |
| `security/hypnguyen1209-offensive-claude/tests/scripts/engine/test_finding_store.py` | AWS-shaped access key id |
| `security/hypnguyen1209-offensive-claude/tests/scripts/engine/test_working_context.py` | AWS-shaped access key id |
| `security/hypnguyen1209-offensive-claude/tests/scripts/recon/test_pack_target.py` | AWS-shaped access key id |
| `security/incogbyte-ios-reverse-engineering-claude-skill/skills/ios-reverse-engineering/SKILL.md` | AWS-shaped access key id |
| `security/incogbyte-ios-reverse-engineering-claude-skill/skills/ios-reverse-engineering/references/cloud-secrets-patterns.md` | AWS-shaped access key id |
| `security/incogbyte-ios-reverse-engineering-claude-skill/skills/ios-reverse-engineering/references/vulnerability-patterns.md` | AWS-shaped access key id |
| `security/incogbyte-ios-reverse-engineering-claude-skill/skills/ios-reverse-engineering/scripts/deep-secret-scan.sh` | AWS-shaped access key id |
| `security/incogbyte-ios-reverse-engineering-claude-skill/skills/ios-reverse-engineering/scripts/ghidra/FindSecrets.java` | AWS-shaped access key id |
| `security/inerthel-agi-security-hardening/evals/fixtures/secrets/fake-leak.env` | AWS-shaped access key id, GitHub-shaped token, Stripe-shaped test key |
| `security/ljagiello-ctf-skills/tests/test_skill_security_auditor.py` | AWS-shaped access key id, GitHub-shaped token |
| `security/mukul975-anthropic-cybersecurity-skills/skills/deploying-active-directory-honeytokens/SKILL.md` | OpenAI-shaped key |
| `security/mukul975-anthropic-cybersecurity-skills/skills/deploying-ransomware-canary-files/scripts/agent.py` | AWS-shaped access key id |
| `security/mukul975-anthropic-cybersecurity-skills/skills/detecting-aws-credential-exposure-with-trufflehog/SKILL.md` | AWS-shaped access key id |
| `security/mukul975-anthropic-cybersecurity-skills/skills/detecting-aws-credential-exposure-with-trufflehog/references/api-reference.md` | AWS-shaped access key id |
| `security/mukul975-anthropic-cybersecurity-skills/skills/detecting-compromised-cloud-credentials/references/api-reference.md` | AWS-shaped access key id |
| `security/mukul975-anthropic-cybersecurity-skills/skills/detecting-cryptomining-in-cloud/SKILL.md` | AWS-shaped access key id |
| `security/mukul975-anthropic-cybersecurity-skills/skills/implementing-api-key-security-controls/SKILL.md` | Stripe-shaped example key |
| `security/mukul975-anthropic-cybersecurity-skills/skills/implementing-canary-tokens-for-network-intrusion/SKILL.md` | AWS-shaped access key id |
| `security/mukul975-anthropic-cybersecurity-skills/skills/implementing-honeypot-for-ransomware-detection/scripts/process.py` | AWS-shaped access key id |
| `security/mukul975-anthropic-cybersecurity-skills/skills/implementing-llm-guardrails-for-security/references/api-reference.md` | AWS-shaped access key id |
| `security/mukul975-anthropic-cybersecurity-skills/skills/implementing-secret-scanning-with-gitleaks/assets/template.md` | AWS-shaped access key id |
| `security/mukul975-anthropic-cybersecurity-skills/skills/implementing-secret-scanning-with-gitleaks/references/api-reference.md` | AWS-shaped access key id |
| `security/mukul975-anthropic-cybersecurity-skills/skills/testing-for-sensitive-data-exposure/references/api-reference.md` | AWS-shaped access key id |
| `security/uphiago-recon-skills/redteam/apk-redteam-pipeline/SKILL.md` | AWS-shaped access key id |
| `security/uphiago-recon-skills/redteam/offensive-osint/references/helpers-and-automation.md` | AWS-shaped access key id |
| `security/uphiago-recon-skills/redteam/offensive-osint/scripts/secret_scan.py` | AWS-shaped access key id |
| `security/xavierer-appsec-agent-skills/skills/security-config-review/references/cicd_hardening.md` | AWS-shaped access key id |
| `security/xavierer-appsec-agent-skills/skills/security-config-review/references/secrets_management.md` | AWS-shaped access key id, GitHub-shaped token, Slack-shaped bot token, Stripe-shaped example key, npm token |
| `testing/fishzjp-qa-skills/tests/test_memory_validator.py` | AWS-shaped access key id |
| `testing/spruikco-fat-agent-skill/plugins/fat-agent/tests/test_security_depth.py` | AWS-shaped access key id, Stripe-shaped example key |
| `testing/testland-qa/dist/anthropic-evals/qa-defect-management/bug-tracker-workflow/ci-filer-duplicate-storm/files/ci/file-bug.js` | GitHub-shaped token |
| `testing/testland-qa/dist/anthropic-evals/qa-payment/stripe-test-cards-and-webhooks/stripe-raw-body/files/.env.local` | Stripe-shaped test key |
| `testing/testland-qa/plugins/qa-defect-management/skills/bug-tracker-workflow/evals/ci-filer-duplicate-storm/task.md` | GitHub-shaped token |
| `testing/testland-qa/plugins/qa-payment/skills/stripe-test-cards-and-webhooks/evals/stripe-raw-body/task.md` | Stripe-shaped test key |
| `testing/tetriz-ai-agentic-workflow-kit/plugins/learn/skills/extract-taste/push.test.sh` | GitHub-shaped token |
| `testing/tetriz-ai-agentic-workflow-kit/plugins/learn/skills/extract-taste/scrub.test.sh` | Stripe-shaped restricted key |
| `testing/uipath-coder_eval/.github/workflows/pr-checks.yml` | Anthropic-shaped key |
| `testing/uiverify-uiverify/packages/cli/src/history.test.ts` | GitHub fine-grained token |
| `testing/willcoliveira-qualiow-exploratory-testing-skills/tests/unit/hooks.test.ts` | AWS-shaped access key id, GitHub-shaped token, Slack-shaped bot token |
| `testing/willcoliveira-qualiow-exploratory-testing-skills/tests/unit/redact-hardening.test.ts` | Stripe-shaped restricted test key |
| `testing/willcoliveira-qualiow-exploratory-testing-skills/tests/unit/redact.test.ts` | AWS-shaped access key id, GitHub-shaped token, Slack-shaped bot token |
| `testing/willcoliveira-qualiow-exploratory-testing-skills/tests/unit/triage-scrub.test.ts` | GitHub-shaped token |
| `tools/bcbeidel-toolkit/plugins/build/skills/check-skill/scripts/check_secret.sh` | AWS-shaped access key id |
| `tools/pproenca-dot-skills/skills/.experimental/12-factor-app/references/config-never-commit-secrets.md` | AWS-shaped access key id |
| `web/ethanplusai-astro-conversion-kit/test/convert/media.test.mjs` | AWS-shaped access key id |
| `web/shadcnspace-shadcnspace/public/r/collapsible-03.json` | Stripe-shaped example key |
| `web/shadcnspace-shadcnspace/src/components/shadcn-space/collapsible/collapsible-03.tsx` | Stripe-shaped example key |

If you need the original text, fetch it from the upstream repo at the commit in `sources.tsv`.
