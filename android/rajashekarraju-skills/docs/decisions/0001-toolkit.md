# 0001 · Toolkit operating decisions

Accepted during design review. Revisit distribution when independent teams, incompatible releases or
hosted workers require reproducible per-project pins.

- D01–D02. One public-ready repository named skills under the owner's profile. Apache 2.0.
  Product-specific requirements, artwork, private fixtures and status remain with their products.
  Public intent never authorizes publication.
- D03–D05. Git checkout with global symbolic links for local development. Keep clients portable,
  validate Codex first. CalVer YYYY.M.D with .N for subsequent same-day releases. Conventional
  Commits, changelog, prior revision and migration notes. Delay marketplaces and custom package
  management.
- D06. One authoring location per rule. Flat installable skill names, author metadata, collision
  detection and technology-organized guidance. One primary agent by default, with explicit or
  automatic skill selection.
  Temporary plans stay in conversation. See [delivery](../../workflows/delivery.md). No mandatory
  tracker, workspace or synchronization service.
- D07. Independently author two Kotlin, six Compose, three design and five delivery skills. Put
  control flow in Kotlin guidance. Adapt methods selectively. Defer dedicated benchmark automation,
  delegation tooling and provider-specific hooks. See [sources](../../THIRD_PARTY_NOTICES.md).
- D08. Risk-based deterministic checks, isolated installation tests and executable fixtures. Run all
  inexpensive checks until an expensive component warrants selective CI. Paid model runs require
  prior approval and cost estimates. Behavioral scores are advisory.

Trade-offs include live changes through symlinks, no project lock and no guaranteed automatic
activation. A conflict is surfaced for owner resolution. Retain one canonical source and regenerate
standalone exports after changes.
