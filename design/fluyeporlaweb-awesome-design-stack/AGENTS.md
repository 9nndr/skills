# AGENTS.md

Guidance for coding agents working in this repository.

## What this repo is

`awesome-design-stack` is a bilingual awesome list of web design resources: 427 resources in 19 categories, in English and Spanish, released under CC0. It is maintained by fluyeporlaweb, which builds open-source marketing, AEO and organic distribution for AI brands and tools.

## File map

- `README.md` — English list, canonical structure and Contents counts.
- `README.es.md` — Spanish list; must mirror `README.md` in structure and counts.
- `CONTRIBUTING.md` — inclusion criteria, entry format and contribution workflow.
- `llms.txt` — machine-readable summary used by AI answer engines; category counts must match README.
- `.github/workflows/link-check.yml` — lychee job that re-checks every link weekly (Monday cron) and on pushes to main that touch the READMEs or llms.txt.

## Entry format

One line per resource, in the correct category, in both READMEs:

```md
- [Name](https://example.com) - One-line description that says what it is and why it matters (`Open Source`).
```

- English description in `README.md`, natural Spanish in `README.es.md`.
- Start with a capital letter and end with a period.
- Optional single tag in backticks: `Open Source`, `Free` or `Freemium`.
- No marketing superlatives; say what the tool does.
- No affiliate links, ever.

## Inclusion rules

Summarised from `CONTRIBUTING.md`; the full rules there win.

1. The resource is real and alive: URL returns 200 and the project is maintained.
2. It helps someone design or build a website or app.
3. It is free, open source, or has a meaningful free tier.
4. It is curated, not dumped: one entry per resource, no link farms.
5. No self-promotion unless the resource is notable beyond its author.

When adding an entry: update the category count in both Contents lists, keep both READMEs in sync, and update the matching count in `llms.txt`.

## Do not

- Do not add prices or commercial offers.
- Do not invent numbers, stars, clients or tools.
- Do not edit `.github/FUNDING.yml`.
- Use only `fluyeporlaweb@gmail.com` as the public contact; never `colab@` or `pablo@`.
