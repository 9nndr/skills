#!/usr/bin/env python3
"""Regenerate INDEX.md from catalog.tsv.

One row per entry in catalog.tsv:
  area    folder name under the repo root, or the area key
  mode    vendored | link-only
  key     folder path for a copy, URL for a link
  source  upstream URL
  lic     licence as GitHub reports it
  size    copy size for vendored, upstream size for linked
  what    one or two sentences on what it is
  when    when to reach for it
  why     why it is linked instead of copied (link-only rows)

Run: python3 build-index.py
"""
import csv, collections

AREAS = [
    ("general", "General", ""),
    ("android", "Android and Kotlin", ""),
    ("ios", "iOS and Apple platforms", ""),
    ("flutter", "Flutter and Dart", ""),
    ("web", "Web and front end", ""),
    ("languages", "Languages and frameworks", "Per-language and per-framework packs. These are the ones to install when the work is in one stack rather than one app type."),
    ("backend", "Backend, data and platform", ""),
    ("databases", "Databases and search", ""),
    ("devops", "DevOps, cloud and infrastructure", "Infrastructure, cloud CLIs, Kubernetes, CI/CD and cost. Several of these are operational playbooks rather than coding skills: they tell an agent what to check before it changes anything."),
    ("integrations", "Integrations and media", "Payments, email, auth, image and video generation, audio and transcription. These wrap a specific service or API, so the skill is really the provider knowledge plus the guardrails around it."),
    ("design", "Design and UI", "The web design links (impeccable, hallmark, taste-skill) under Web also apply here."),
    ("testing", "Testing and QA", ""),
    ("release-ci", "Release and CI", ""),
    ("apis", "APIs, datasets and collections", "Directories of public APIs, free-tier services, free model endpoints, open datasets, and agent skills for working with an API of your own. The big lists are plain markdown, so a grep is the fastest way in: `grep -i -A2 \"weather\" apis/public-apis-public-apis/README.md`."),
    ("mcp", "MCP servers and packs", "Model Context Protocol servers, directories of them, and skill packs built on top of them. The directories are lists; the servers are installed from their own repo or npm, which is why most are linked."),
    ("data-ml", "Data and ML", ""),
    ("security", "Security", "These packs document offensive techniques. Use them only on systems you own or are authorized to test."),
    ("gamedev", "Game development", ""),
    ("desktop", "Desktop apps", ""),
]

CORE = """## Core entries

Three entries are core to the UI work in this library. Keep them on any app or front-end build.

| Entry | What it is | How to use it |
| --- | --- | --- |
| `design/nextlevelbuilder-ui-ux-pro-max-skill` | UI/UX Pro Max, copied into this repo: a searchable design pack with 80 styles, 194 product palettes, 74 font pairings and screen rules for mobile and web. | Read its `SKILL.md`, copy the skill into the project, and run it before designing a screen. |
| https://github.com/meta/astryx | Astryx, Meta's open-source design system for React 19 with StyleX: 150+ accessible components, theming, dark mode, ready-made templates and a CLI. It ships its own agent skill that tells an assistant to reach for the `astryx` command, and `astryx init` writes Astryx instructions into `AGENTS.md` or `CLAUDE.md`. Linked rather than copied because the repository is about 1.4 GB. | Install `@astryxdesign/core`, a theme such as `@astryxdesign/theme-neutral`, and `@astryxdesign/cli`, then run `astryx init` once. Work from templates: `astryx build "<idea>"`, `astryx template <name> <path>`, `astryx component <Name>` before using a component. |
| https://github.com/21st-dev/magic-mcp | Magic MCP from 21st.dev: an MCP server that searches 10,000+ React and Tailwind components and generates components from a prompt. Linked rather than copied because it is a server. | Current install is the 21st CLI: `npx @21st-dev/cli@latest init --client claude` (also cursor, vscode, windsurf, codex), then sign in. The older `claude mcp add magic -- npx -y @21st-dev/magic@latest API_KEY=...` still works through a proxy. |"""


PICK = PICK = """| I am about to | Start with |
| --- | --- |
| Start an app or a feature from nothing | `general/obra-superpowers` (brainstorm, plan, execute), `general/addyosmani-agent-skills` |
| Work on Android platform features | `android/android-skills` |
| Build on Google Cloud or Gemini | `general/google-skills` |
| Manage context in a long session | `general/parcadei-continuous-claude-v3` |
| Validate a product idea | `general/jakeschincariol-founder-skill` |
| Do SEO, GEO or ads work | `web/nowork-studio-notfair-plugin` |
| Automate a mobile app | `mcp/mobile-next-mobile-mcp` |
| Build an Android screen in Compose | `android/chrisbanes-skills`, `android/krutikjain-android-agent-skills` |
| Build a React interface on a real design system | `meta/astryx` (core entry) |
| Fix a Compose screen that feels slow | `android/skydoves-compose-performance-skills`, `android/hamen-compose_skill` |
| Set up Android architecture, DI, Gradle | `android/new-silvermoon-awesome-android-agent-skills`, `android/josephsanjaya-skills` |
| Pick Android colours, type, spacing | `design/dickwu-apple-design-skill`, `design/nextlevelbuilder-ui-ux-pro-max-skill`, `android/tawhidmonowar-android-design-skills`, `android/mfskys-m3e-skills` |
| Build an iOS or SwiftUI screen | `ios/twostraws-swiftui-agent-skill`, `ios/prisma-labs-dev-apple-skills` |
| Ship to the App Store | `release-ci/rorkai-app-store-connect-cli-skills` |
| Ship to Google Play | `release-ci/erberkk-mobile-app-launch-skills`, `release-ci/saizul-play-store-publishing-skills` |
| Build a Flutter app | `flutter/zakariaf-flutter-skills`, `flutter/evanca-flutter-ai-rules` |
| Build a Python backend | `languages/full-stack-skills-python-skills`, `languages/vivekshevale-eight-eye` |
| Build a Node or TypeScript backend | `languages/hasaneks-node-craft` |
| Write or review Rust | `languages/morganlinton-beautifulrust`, `languages/leonardomso-rust-skills` |
| Do a security audit or pentest | `security/forefy-.context`, `security/dmdhrumilmistry-indra`, `security/akashrpatil-awesome-offensive-security-skills` |
| Check OWASP Top 10 | `security/scholarly360-owasp-top10-web-skills` |
| Work with Kafka | `devops/lensesio-agentic-engineering-for-apache-kafka` |
| Write Kubernetes manifests | `devops/saizul-kubernetes-skills` |
| Design a system or architecture | `general/pinchen147-system-design-skill`, `general/sirius-zuo-architect-skills` |
| Build a terminal UI in Rust | `languages/programmersd21-ratatui-skill` |
| Build on Frappe or ERPNext | `languages/lubusin-frappe-skills` |
| Load-test an API | `testing/mistyrain520-k6auto-public` |
| Work in .NET or C# | `languages/postpartum-genushyacinthus29-dotnet-skills`, `languages/faysilalshareef-dotnet-ai-kit` |
| Work in Kotlin Multiplatform | `android/felipechaux-kmp-compose-multiplatform-skill`, `android/kushpawan-kmp-mobile-skills` |
| Design a gRPC API | `backend/rustlanglatam-aip-proto` |
| Automate a website | `web/browser-act-skills` |
| Write a Python service | `backend/denyszhak-pystack-skills`, `backend/saizul-python-dev-skills` |
| Work on Redis | `databases/redis-agent-skills`, `databases/upstash-skills` |
| Work on MySQL or MariaDB | `databases/mariadb-skills`, `databases/evgeniypatlan-percona-mysql-skills` |
| Design a database schema | `databases/vstlmkh-designing-databases` |
| Do firmware or IoT work | `languages/embedded-unfiltered-embedded-ai-skills` |
| Run an incident or write an RCA | `devops/shaiknoorullah-opsbench`, `devops/ngpayyappilly-author-your-incident-rca` |
| Work on Terraform | `devops/saizul-terraform-iac-skills`, `devops/letur-iac-review` |
| Write idiomatic Rust | `languages/altair-bueno-effective-rust` |
| Work in Symfony | `web/yoanbernabeu-symfony-yoandev-skills`, `web/d9beud-symfony-skills` |
| Start a FastAPI service | `backend/ewtryocb-fastapi-claude-template` |
| Write shell scripts | `backend/saizul-bash-shell-skills` |
| Analyse a dataset | `data-ml/satyearth-data-analysis-skills`, `data-ml/dungnotnull-comprehensive-data-analysis-eda-assistant-agent-skill` |
| Make publication figures | `data-ml/rimagination-easyplot` |
| Review database code | `databases/dhdtech-dba-reviewer` |
| Release to the App Store | `ios/nexuss05-app-store-release-skill`, `ios/moritouch-apple-app-delivery`, `ios/sesamehut-appstore-connect-skill` |
| Improve App Store ranking | `ios/hristo2612-aso-cli` |
| Check a Play Store submission | `android/sunvali-play-store-review-skill` |
| Prepare a Flutter app for release | `flutter/tuvatechvalley-flutter-store-ready` |
| Ship a mobile game | `gamedev/thomaslimited-game-shipping-skills` |
| Run a full git and review loop | `testing/rlajous-claude-code-commands`, `general/yagizdo-quiver` |
| Work in Elixir or Phoenix | `languages/igmarin-elixir-phoenix-skills`, `languages/singularityhacker-estack` |
| Work in Ruby on Rails | `languages/mickzijdel-rails-toolkit`, `languages/rubyroidlabs-rails-audit-skill` |
| Work in Java or Spring Boot | `languages/wkd09-modern-java-guidance`, `languages/rafapeixer-java-skills`, `languages/arconia-io-agent-skills` |
| Build with Next.js | `web/manish1803-nextjs-fullstack-skills` |
| Audit SEO | `web/thisisahsaniqbal-nextjs-seo-audit` |
| Write a Node backend | `backend/saizul-nodejs-backend-skills` |
| Design or review an API | `backend/he8um-api-design-skills` |
| Do accessibility work | `design/community-access-accessibility-agents`, `design/owl-listener-inclusive-design-skills` |
| Write GPU kernels | `data-ml/tensormux-kernel-skills` |
| Localise an app or site | `web/adamgrgs-i18n-agent`, `web/jerry3413-prd-to-i18n-skill` |
| Make agent actions auditable | `general/shimo4228-agent-observability-patterns` |
| Write or review Go | `languages/samber-cc-skills-golang` |
| Work on Java or Spring Boot | `languages/zander-zyx-java-development-skill`, `languages/dancan254-spring-boot-skills` |
| Work on Laravel or PHP | `languages/asyrafhussin-agent-skills` |
| Work below the app layer (C, C++, Zig, assembly) | `languages/mohitmishra786-low-level-dev-skills` |
| Add payments or checkout | `integrations/cwtofficial-payments-integration-skill` |
| Send email from an app | `integrations/resend-skills` |
| Give an agent authenticated tool access | `integrations/scalekit-inc-authstack` |
| Audit API auth and rate limits | `security/milad-ahmd-api-auth-auditor` |
| Make a project runnable with docker compose | `release-ci/sudais-khalid-vibe-ship` |
| Add login or MFA | https://github.com/MojoAuth/skills |
| Generate images or video | `integrations/black-forest-labs-skills`, `integrations/dojocodinglabs-remotion-superpowers` |
| Transcribe or clean up audio | `integrations/kajisho5-transcription-skill`, `integrations/ai-coustics-skills` |
| Take an app live | `release-ci/mikehasa-golive-skill` |
| Build on AWS | `devops/itsmostafa-aws-agent-skills` |
| Build on Cloudflare | `devops/cloudflare-skills` |
| Work a CTF or do OSINT recon | `security/ljagiello-ctf-skills`, `security/elementalsouls-claude-osint` |
| Analyse a stock or portfolio | `data-ml/himself65-finance-skills`, `data-ml/alphagbm-skills` |
| Apply book-grade engineering rules | `general/ciembor-agent-rules-books` |
| Write or review Go | `languages/matdev83-golang-curated-agent-skills`, `languages/saifoelloh-golang-best-practices-skill` |
| Write or review TypeScript | `languages/mkosir-typescript-style-guide` |
| Work in PHP or Laravel | `languages/anyorgname-php-skills` |
| Write modern C++ | `languages/sumimi-modern-cpp-agent-skills`, `languages/petrguan-cpp-agent-skill` |
| Tune or audit Postgres | `databases/gburd-postgres-agent-skills`, `databases/soudai-postgresql-use-improve-agents-skill` |
| Fix a slow SQL query | `databases/scops-sql-optimization-patterns` |
| Debug Kubernetes | `devops/k8s-servant-k8s-skills`, `devops/kyunghwankim-devs-kubegap` |
| Work on AWS | `devops/awslabs-agent-plugins`, `devops/zxkane-aws-skills`, `devops/aws-samples-sample-well-architected-skills-and-steering` |
| Write end-to-end tests | `testing/neonwatty-qa-skills`, `testing/willcoliveira-qualiow-playwright-skills` |
| Check a UI visually | `testing/uiverify-uiverify` |
| Build a React Native app | `web/callstackincubator-agent-skills` |
| Refactor a tangled codebase | `general/mrsavage92-codebase-untangler`, `general/muhiminosim-code-refactoring-skill` |
| Make a game | `gamedev/ilyasgamedev-codex-gamedev-kit`, `gamedev/tjboudreaux-cc-plugin-unity-gamedev` |
| Run a whole project with agents | `general/dzhng-skills`, `general/sno-ai-sno-station-skills` |
| Work on a Gradle build | `languages/gradle-gradle-skills` |
| Containerise an app | `devops/docker-skills` |
| Speed up Xcode builds | `ios/avdlee-xcode-build-optimization-agent-skill` |
| Do embedded firmware work | `languages/asxiangeshennan-embedded-agent-skills` |
| Cut agent context cost | `general/muratcankoylan-agent-skills-for-context-engineering` |
| Run static analysis or coverage | `testing/suresofttechnologies-statica-plugin`, `testing/suresofttechnologies-covera-plugin` |
| Audit code smells | `testing/zhen-bo-smell-check` |
| Work on Terraform or infrastructure as code | `devops/terramate-io-agent-skills`, https://github.com/antonbabenko/terraform-skill |
| Work on a server or cluster | `devops/chaterm-terminal-skills`, `devops/selvarajmurugesan90-ops-engineering-skills` |
| Estimate what a cloud design will cost | https://github.com/OptimNow/cloud-finops-skills |
| Build a React Native or Expo app | `languages/zakariaf-reactnative-skills` |
| Turn a Figma file into code | `design/cosmefae-design-skills`, `design/uladluch-figma-to-swiftui` |
| Work on Firebase | `backend/firebase-agent-skills` |
| Work in .NET with Microsoft own skills | https://github.com/dotnet/skills |
| Run a full spec-to-code process | `general/levnikolaevich-claude-code-skills`, `general/tzachbon-smart-ralph` |
| Audit web quality | `web/addyosmani-web-quality-skills` |
| Build a design system | `design/plugin87-ux-ui-agent-skills`, `design/zanwei-design-dna` |
| Make motion graphics | `design/iart-ai-motion-skills`, `design/oil-oil-oil-motion` |
| Work in .NET | `languages/managedcode-dotnet-skills`, `languages/aaronontheweb-dotnet-skills` |
| Work in Elixir or Symfony | `languages/georgeguimaraes-elixir-agent-tools`, `languages/smnandre-symfony-ux-skills` |
| Instrument a service | `devops/ollygarden-opentelemetry-agent-skills`, `devops/datadog-labs-agent-skills` |
| Work with Swift concurrency | `ios/avdlee-swift-concurrency-agent-skill`, `ios/kylehughes-the-unofficial-swift-concurrency-migration-skill` |
| Parse PDFs or Office files to text | `general/nebutra-mineru-skill` |
| Repeat a workflow deterministically | `general/disler-super-simple-software-factory` |
| Find market or weather data | `apis/rahul-ai-studio-awesome-finance-apis`, `apis/weatherlink-awesome-weatherlink` |
| Test an iOS or Android UI | `testing/loop-ios-simulator-testing-skill`, `testing/relux-works-skill-android-testing-tools` |
| Build on the Gemini API | `integrations/google-gemini-gemini-skills` |
| Draw a chart | `mcp/antvis-mcp-server-chart` |
| Make writing read like a person wrote it | `general/nanako0129-sepia` |
| Stop an agent inventing extra work | `general/lennney-stop-that-shit` |
| Build a memory vault | `general/ar9av-obsidian-wiki` |
| Prove a change works in the real app | https://github.com/reticlehq/reticle |
| Get a CV past ATS | `general/devcelio-resume-template` |
| Make a repo README that sells | `general/oil-oil-beautify-github-readme` |
| Work with MongoDB or Neon Postgres | `databases/mongodb-agent-skills`, `databases/neondatabase-agent-skills` |
| Work on Vue, Rails, Django or Wagtail | `languages/vuejs-ai-skills`, `languages/thibautbaissac-rails-ai-agents`, `languages/viewflow-seedkit`, `languages/wagtail-agent-skills` |
| Measure an LLM feature | `data-ml/langfuse-skills`, https://github.com/ContextJet-ai/awesome-llm-observability |
| Check a skill before trusting it | `testing/sx4im-skillcheck`, https://github.com/cisco-ai-defense/skill-scanner |
| Run marketing with depth | `general/aaron-he-zhu-aaron-marketing-skills`, `integrations/sergebulaev-instagram-skills` |
| Check a skill before trusting it again | `testing/sx4im-skillcheck` |
| Add tenancy or enterprise SSO | `backend/dolevhayut-saasify`, `integrations/atlas-authorization-atlas-claude-skills` |
| Load test a service | https://github.com/rcampos09/performance-testing-skills |
| Set reliability targets or cut alert noise | https://github.com/mawero83/google-sre-skills |
| Do SEO work on a site | `web/agricidaniel-claude-seo` |
| Match a company document template | `general/ferdinandobons-brand-docs` |
| Turn a book into a usable skill | `general/virgiliojr94-book-to-skill` |
| Design or audit a SQL schema | `databases/chris-graffagnino-database-design`, `databases/reylosql-database-deslop` |
| Add vector search or RAG | `databases/qdrant-skills` |
| Work with GraphQL | `backend/apollographql-skills`, `backend/wundergraph-graphql-federation-skill` |
| Build a web front end (React, Next.js) | `web/pymodel-react-frontend-skills`, `web/aurorascharff-nextjs-app-architecture-skill` |
| Audit a site before launch | `web/squirrelscan-skills`, `release-ci/capta1nraj-goshipit` |
| Move a site off WordPress | `web/ethanplusai-astro-conversion-kit` |
| Build a landing page that has to look exceptional | `web/juliobsz-skills` |
| Automate a workflow in n8n | `integrations/d1dx-n8n-skill` |
| Make a web UI move and feel right | `web/emilkowalski-skills`, `web/justinebijupaul-frontend-ai-skills` |
| Work on a backend, database or Supabase | `backend/supabase-agent-skills`, `backend/naimsulejmani-agent-skills-backend` |
| Test and QA what I built | `testing/testdino-hq-playwright-skill`, `testing/fugazi-test-automation-skills-agents` |
| Fix slow or flaky CI | `release-ci/usejog-joggernaut`, `release-ci/yuwen-cool-actions-speedup` |
| Read the Agent Skills spec | `general/agentskills-agentskills` |
| Plan work that outlives one context window | `general/othmanadi-planning-with-files` |
| Delegate a task to a second agent | `general/amelnagdy-delegate-skills` |
| Cut the token bill | `general/jaypokale-chisle` |
| Run a structured research task | `general/weizhena-deep-research-skills` |
| Train or evaluate a model | `data-ml/orchestra-research-ai-research-skills` |
| Make 3D assets | `gamedev/arjun988-blender-skills` |
| Draw a diagram of a system | `design/agents365-ai-drawio-skill` |
| Write a skill of my own | `general/obra-superpowers` (`writing-skills`), `testing/jaktestowac-awesome-copilot-for-testers` (`creating-skills`) |
| Run a security review on an app I own | `security/noorqureshi-security-skills`, `security/elementalsouls-claude-bughunter` |
| Make a game in Unity | https://github.com/Unity-Technologies/skills, `gamedev/luccacerfz-character-factory-skills` |
| Make a game in Unreal | `gamedev/quodsoler-unreal-engine-skills`, `gamedev/chongdashu-unreal-5.9-skill` |
| Add map or routing features | `integrations/mapmapai-mapmap-agent-skills`, `integrations/yeston463-map-aesthetic` |
| Drive a real browser tab | `web/tonyhzk-chrome-agent-skill` |
| Work on WordPress or SEO | `web/jdevalk-skills`, https://github.com/WordPress/agent-skills |
| Turn a PDF or DOCX into text | `general/zwt0204-scribe-md` |
| Make a game | `gamedev/gamedev-skills-awesome-gamedev-agent-skills`, `gamedev/jame581-godotprompter` |
| Build a desktop app | `desktop/fxckcode-tauri-skills`, `desktop/agmmnn-desktop-feel` |
| Work with data or a model | `data-ml/aiopshwang-data-analysis-ml-agent-skills`, `data-ml/ml4t-skills` |
| Connect an agent to a service over MCP | `mcp/wong2-awesome-mcp-servers`, `mcp/punkpeye-awesome-remote-mcp-servers` |
| Check a third-party skill or MCP server before installing it | https://github.com/NVIDIA/SkillSpector |
| Find a public API for something | `apis/public-apis-public-apis`, `apis/marcelscruz-public-apis` |
| Pick a service with a free tier | `apis/255kb-stack-on-a-budget` |
| Give an agent a real API to call | `apis/neutree-ai-openapi-to-skills`, `apis/speakeasy-api-sdk-generation-skills` |"""

HOWTO = """Copy the skill folder you need into the project where the agent runs:

- Claude Code: `.claude/skills/<skill-name>/SKILL.md`
- Codex, Cursor, Copilot and other Agent Skills readers: `.agents/skills/<skill-name>/SKILL.md`

Some packs keep their skills one level down (`skills/<name>/SKILL.md`, `.github/skills/`, or `plugins/<plugin>/skills/`). Copy the individual skill folder, not the whole pack, unless the pack says otherwise in its README."""

NOTHERE = """- GPL and AGPL packs, and repos with no licence file, are linked only. Copying them into a public repo would force their terms onto everything here.
- Nothing was copied from a repo whose copy was over 40 MB; those stay as links.
- No dedicated skill was found for Kotlin backend services, for Android Play Console API automation beyond the two Play packs, for Xcode project generation, or for C and C++ toolchains.
- Stale repos are left out on purpose: anything whose last push is more than about a year old does not go in, however many stars it has."""


def main():
    rows = list(csv.DictReader(open("catalog.tsv", encoding="utf-8"), delimiter="\t"))
    by_area = collections.defaultdict(lambda: {"vendored": [], "link-only": []})
    for r in rows:
        by_area[r["area"]][r["mode"]].append(r)

    vend = sum(1 for r in rows if r["mode"] == "vendored")
    link = sum(1 for r in rows if r["mode"] == "link-only")

    out = []
    out.append("# Skills library, index\n")
    out.append(f"Agent skills (SKILL.md packs), API collections and reference lists collected from GitHub so they can be reused on any build without hunting for links again. {vend + link} entries: {vend} copied into this repo, {link} linked.\n")
    redacted = sum(1 for l in open("LOCAL-CHANGES.md", encoding="utf-8") if l.startswith("| `"))
    out.append(f"- {vend} repos are copied into this repo, each with its own LICENSE file. {redacted} files carry redacted example credentials; see LOCAL-CHANGES.md.")
    out.append(f"- {link} more are linked but not copied, because their licence does not allow redistribution or the repo is too large to keep here.")
    out.append("- Every entry was checked against the GitHub API when it was added: repo resolves, licence read, size measured, last push date read, SKILL.md or collection content counted. `sources.tsv` pins the exact commit of each copy.")
    out.append("- Folder names are `<owner>-<repo>`, lowercased, which is the GitHub repo the copy came from.\n")
    out.append(CORE + "\n")
    out.append("## Pick by task\n")
    out.append(PICK + "\n")
    out.append("## How to use a skill\n")
    out.append(HOWTO + "\n")

    for key, title, note in AREAS:
        v = by_area[key]["vendored"]
        l = by_area[key]["link-only"]
        if not v and not l:
            continue
        out.append(f"## {title}\n")
        if note:
            out.append(note + "\n")
        if v:
            out.append("| Folder | Source | What it is | Licence | Size | Use when |")
            out.append("| --- | --- | --- | --- | --- | --- |")
            for r in v:
                out.append(f"| `{r['key']}` | {r['source']} | {r['what']} | {r['lic']} | {r['size']} | {r['when']} |")
            out.append("")
        if l:
            out.append("Linked only:\n")
            out.append("| Source | What it is | Licence | Size | Use when | Why linked |")
            out.append("| --- | --- | --- | --- | --- | --- |")
            for r in l:
                out.append(f"| {r['source']} | {r['what']} | {r['lic']} | {r['size']} | {r['when']} | {r['why']} |")
            out.append("")

    out.append("## What is not here\n")
    out.append(NOTHERE + "\n")

    open("INDEX.md", "w", encoding="utf-8").write("\n".join(out))
    print(f"wrote INDEX.md: {len(rows)} entries, {vend} vendored, {link} linked")


if __name__ == "__main__":
    main()
