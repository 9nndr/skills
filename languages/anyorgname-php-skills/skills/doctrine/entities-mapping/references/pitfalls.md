---
parent-skill: entities-mapping
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/doctrine/entities-mapping/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Doctrine Entity Mapping

## Mapping to datetime lets mutable DateTime corrupt change tracking

Mapping a property as the mutable `datetime` type with a `DateTime` object lets in-place mutation slip past dirty checking.

**Why:** Doctrine snapshots the object reference; mutating the same DateTime in place changes both snapshot and value, so the update is missed.

**Fix:** Map as `datetime_immutable` and type the property `DateTimeImmutable` so every change produces a new object the unit of work can detect.

## Entity without an

An entity class annotated `#[ORM\Entity]` but with no `#[ORM\Id]` property throws a MappingException at boot.

**Why:** Doctrine requires an identifier to track entities in the identity map and unit of work; without one it cannot map the class.

**Fix:** Declare exactly one identifier property with `#[ORM\Id]` (or a composite of several) before using the entity.

## Unspecified string length silently defaults to 255

A `#[ORM\Column(type: 'string')]` without an explicit length generates a VARCHAR(255), truncating longer values.

**Why:** The 255 default is silent, so long inputs are cut or rejected by the database only after the schema is deployed.

**Fix:** Set `length` explicitly, or map to the `text` type when the field has no natural bound.
