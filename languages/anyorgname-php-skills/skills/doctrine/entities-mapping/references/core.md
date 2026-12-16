---
parent-skill: entities-mapping
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/doctrine/entities-mapping/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Doctrine Entity Mapping

## Map value objects with embeddables or custom types

Persist a value object (money, email, coordinates) with an `#[ORM\Embedded]`
embeddable or a registered custom DBAL type, rather than flattening it into loose
scalar columns by hand.

**Why:** Embeddables and custom types keep the value object intact on both sides of the
boundary, so conversion happens in one place instead of scattered mapping code.

## Match the id generation strategy to the database

Declare the identifier with `#[ORM\Id]`, `#[ORM\GeneratedValue]`, and choose the
strategy to fit the driver — IDENTITY for MySQL auto-increment, SEQUENCE for
PostgreSQL, or an application-assigned UUID when ids must be known before insert.

**Why:** AUTO delegates to the platform default, which differs per driver; pinning the
strategy avoids surprises when the database changes and enables pre-insert ids.

## Keep column nullability aligned with the PHP type

Set `nullable: true` on the column only when the PHP property type is nullable
(`?string`), and keep them in sync — a non-nullable typed property must map to a
NOT NULL column.

**Why:** A mismatch lets a NULL row hydrate into a non-nullable property, producing a
TypeError at load time far from the actual bad data.
