# Symfony Skills

A set of [Agent Skills](https://docs.claude.com/en/docs/agents-and-tools/agent-skills) for **Symfony 8.1**, built from the official Symfony documentation. They give AI coding agents accurate, version-correct guidance for building Symfony applications.

These skills are designed for **autonomous agents running small / local models** (limited context, low temperature, loop-prone). Each `SKILL.md` is a short, deterministic router: it points the agent to exactly one reference file per task, uses numbered imperative steps, and includes explicit anti-loop and stop criteria. Detailed code examples live in `references/*.md` and are loaded only when needed (progressive disclosure).

## Skills

| Skill | Scope |
|-------|-------|
| `symfony-architecture` | Service container, dependency injection, autowiring, tags, factories, decoration, event dispatcher, bundles, kernel, configuration & secrets |
| `symfony-basics` | Routing, controllers, Twig templates, Doctrine entities & CRUD, forms, validation |
| `symfony-advanced` | Messenger (async/queues), Serializer, Workflow, HTTP Client, Cache, Rate Limiter, Lock, Scheduler, Mercure, Webhook |
| `symfony-security` | Authentication, authorization, login, firewalls, user providers, password hashing, voters, CSRF |
| `symfony-frontend` | CSS/JS assets via AssetMapper or Webpack Encore, Stimulus, Symfony UX, Turbo, Tailwind/Sass |
| `symfony-utilities` | Console commands, Mailer, Notifier, translations/i18n, String, emoji, HTML sanitizer, sessions, WebLink |
| `symfony-production` | Deployment, production config, performance/OPcache, HTTP cache, profiler, logging, testing, best practices |
| `symfony-ai` | [Symfony AI](https://github.com/symfony/ai) components: Platform, Agent + tool calling, vector Store/RAG, Chat, AI Bundle, MCP/Mate |

## Layout

```
skills/
└── symfony-<name>/
    ├── SKILL.md            # short router: when to use, numbered steps, anti-loop rules
    └── references/         # detailed, code-rich docs loaded on demand
        └── *.md
```

## Installation

Copy the skills you want into your agent's skills directory. For example:

```bash
# Claude Code / agents using a .claude/skills directory
cp -R skills/symfony-* /path/to/your/project/.claude/skills/

# or an .agents/skills directory
cp -R skills/symfony-* /path/to/your/project/.agents/skills/
```

Each skill is self-contained — install only the ones you need.

## Versioning

Content targets **Symfony 8.1** (PHP 8.2+, attributes, constructor injection). The `symfony-ai` skill follows the `symfony/ai` component packages, which are referenced by name (the upstream docs do not pin versions).

## Contributing

Issues and pull requests are welcome — corrections, new references, or additional skills. Keep `SKILL.md` files short and router-style; put detail in `references/`.

## License

[MIT](LICENSE) © 2026 Vincent Bathelier.

Skill content is derived from the official [Symfony documentation](https://symfony.com/doc) and [Symfony AI docs](https://github.com/symfony/ai), which are licensed under Creative Commons BY-SA 3.0 / MIT respectively. "Symfony" is a trademark of Symfony SAS; this is an independent, unofficial project.
