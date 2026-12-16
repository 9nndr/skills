# security-prior-art-survey

A systematic security prior-art survey, end to end — packaged as four procedures over one set
of schema-validated contracts.

## Purpose

Before designing a system, find out what is realistically going to be attacked, with
evidence that it happens to products like this one, and what controls the evidence
prescribes. This skill teaches an agent to (1) derive a threat-vocabulary map — the
translation layer turning a product's surfaces into the terms security corpora actually
index, (2) execute one search angle, a single discovery mechanism worked across its sources
into a reproducible, coverage-audited record, and (3) deep-read one surfaced item into an
extraction whose tier carries its receipts.

It is a research method, not a scanner. It reads and classifies published security
knowledge; it never attacks anything and never runs retrieved code.

Covers all three waves: search, extract and synthesis.

## What makes this survey different from the others

Everything here is built around one distinction: **"we did not look" and "we looked and
found nothing" are different facts**, and confusing them makes a team rebuild what already
exists or ship a threat someone documented years ago.

That distinction is enforced structurally rather than by exhortation. The search-output
schema is a discriminated union over three outcomes — an angle whose precondition was
unmet, an angle whose applicable set was emptied upstream, and an angle that ran — and the
first two *structurally forbid* coverage cells and candidates. An unrun angle cannot be
dressed as an empty search, because the schema rejects the shape. Within a run, every
coverage cell carries a status: only `reached` may carry counts, and `unreachable`,
`partial`, `embargoed-placeholder`, `content-withheld` and `not-attempted` each owe a
cause, with the registry's fallbacks required before the first of them may be claimed.

## The four procedures

**Procedure 1 — threat-vocabulary map.** Translate scope into corpus terms across six group
types (weakness, attack-pattern, control, component, vendor-product, domain-incident), with
three to eight expansions per group beside the canonical term, each carrying provenance and
a relation kind. Negative terms guard ambiguous vocabulary — "injection" means one thing in
web security and another in medical devices. Every group type is present or recorded absent
*with a reason*, because coverage arithmetic downstream is computed from types and a silent
omission empties the angle depending on it. Every active source records the release it read
plus an `as_of` and a sanitization record; a per-angle applicability verdict makes a dropped
angle traceable; and every value the absent-input policy forced is recorded as an assumption
with the signal it was inferred from.

**Procedure 2 — angle execution.** Read the angle brief, check its precondition, and work
only that angle's channels. Queries come from the map — the group's canonical term and
expansions, honouring its negative terms — and at least one per cell is a broad pass.
Later passes rank; they never exclude, and per-cell `returned` versus `kept` makes any
silent relevance cut visible. Candidates carry an identifier appropriate to their source
class, because three of the four always-on angles surface items that have no registry
identifier at all, and a rigid rule would force inventing one.

**Procedure 3 — deep-read one source item.** A cheap relevance skim runs first and bails only on
a confident "applies to none of the scope" — uncertainty *keeps* the item, and this is the only
cut in the entire survey. Past the skim, nine fixed body sections above a machine block carrying
the evidence tier with its receipts, severity as published per system and version, the control
the source itself prescribes, and `aliases` separated from `related` so synthesis can collapse
one vulnerability carrying two database identifiers into one register row.

Two things that record refuses to do: invent a control where the source prescribes none (it says
so instead), and let severity promote an item's tier. Severity orders items *within* a tier and
never moves one between tiers — catalog membership or a matching incident is tier 1, a
proof-of-concept is tier 2, and the validator rejects a tier-1 claim resting only on the latter.

**Procedure 4 — synthesis.** Aggregate the extractions into a threat register and a report.
Threats are named against an external vocabulary — an attack pattern first, a weakness class
where none fits — never coined, because a name invented here means the same threat carries three
names across three requests and the living register can never merge. Duplicates collapse on
`aliases` and never on `related`. A row's tier is its strongest evidence's tier and never above:
synthesis aggregates evidence, it does not create it.

The report leads with the coverage receipt — every angle with its outcome and a cause where it
did not run, every corpus release, every assumed default, and the dependency surface covered
*and* not covered — because a reader must know the shape of the search before trusting any
finding inside it. It carries no mandates in its own voice: the register's teeth are that the
architecture doc owes an answer to every tier-1 and tier-2 row, not that the survey can issue
orders.

## The eight angles

| id | mechanism | precondition |
|---|---|---|
| `a1` | Control-standard enumeration (ASVS, Top 10, API Top 10, cheat sheets) | always |
| `a1m` | Mobile control standards (MASVS, MASWE, MASTG) | ships a mobile client, **or the scope is silent** |
| `a2` | Weakness-to-attack-pattern traversal (CWE → CAPEC → ATT&CK) | always |
| `a3` | Real-world incident mining (VERIS community corpus, industry reporting) | always |
| `a4` | Disclosure-corpus mining (bug-bounty disclosures, write-ups, talks) | always |
| `b1` | Ecosystem advisory lookup (OSV, GitHub Advisory) | a named package set exists |
| `b2` | Vendor and service advisory retrieval (CSAF/VEX feeds, and each named vendor's own pages) | named third-party services exist |
| `b3` | Supply-chain attack-pattern enumeration | supply-chain exposure medium or higher, **or unstated** |

Two of those preconditions run on silence rather than treating it as a negative answer —
that is deliberate, and the absent-input policy explains why: in security, under-coverage
is the invisible failure.

## Two source policies worth knowing

**The national vulnerability registry is corroboration, never the package-level primary.**
Its enrichment policy narrowed sharply in 2026 — a large unenriched backlog moved to a
not-scheduled state and ongoing enrichment was restricted to a prioritised subset — so a
record can exist while its severity and affected-version metadata never arrive. The
aggregating open-source advisory database is the primary.

**An embargoed advisory is incomplete, not absent.** At least one major cloud provider
publishes bulletins saying only "security update" until an embargo lifts, then amends them.
That is a typed cell status, never a reached zero.

## Contracts and the gate

Four authoritative JSON Schemas (draft 2020-12), a machine-readable source registry that
doubles as the validator's per-angle applicability input, eight per-source angle briefs, an
extraction template and an evidence-tier rubric, and a deterministic validator with
`keyword-map`, `search`, `extract` and `synthesis` subcommands.

```bash
python scripts/validate_security_prior_art.py keyword-map <map>
python scripts/validate_security_prior_art.py search <output> --keyword-map <map>
python scripts/validate_security_prior_art.py extract <record>
python scripts/validate_security_prior_art.py synthesis <register> --extracts <dir>
```

The validator imports PyYAML and jsonschema. Where they are not installed, prefix each command
with `uv run --no-project --with pyyaml --with jsonschema`.

The map argument is required for `search`: coverage completeness is the cross product of the
map's applicable groups and its active sources, so the check is not computable without it.

The validator checks **shape only** — schema, enums, ranges, required fields, and arithmetic
reconciling two records against each other. It never judges whether a finding matters or
whether a bail was honest; those are the reviewing sibling's numbered conditions. That split
keeps it portable (it needs no scope context) and stops it false-failing an honest artifact.

149 tests, most of them mutation tests that break a valid fixture in exactly one way. Four run
the other direction, asserting that a not-run artifact, a vacated artifact, a tier-3 record with
no evidence, and a control recorded as not-stated all validate clean — a validator that faults
those is what pressures a producer into fabricating coverage, evidence, or a remedy.

## What 1.3.0 changed, and why

Both changes come from the first live end-to-end run, which completed every wave and then showed
two things no unit test had.

**A record's filename now encodes its identity.** `item_id` is an identity and may legitimately
be a stable URL — a bug-bounty report or a conference talk has no registry id, and inventing one
is forbidden. Written verbatim as a filename its slashes become directories, and the record lands
somewhere no consumer looks. The failure is quiet in the worst way: the record is perfectly
valid, so no gate reports it missing, while the caller's queue cursor re-spawns its row forever
and the synthesis loader's flat glob never sees it. `record_filename(item_id)` is identity for
anything already filename-safe (so every registry-shaped id is unchanged) and otherwise a
sanitized prefix plus a digest of the whole id. The validator checks the name against the
record's own frontmatter.

**An unreadable item is a coverage gap, not an absence.** `skip.reason` already distinguished
`irrelevant` from `unavailable` and `withdrawn`, and already required a cause for the latter two
— but everything downstream dropped all three alike. So an item judged relevant that nobody could
read disappeared exactly like one that does not apply. Now only `irrelevant` is dropped; the
other two reach synthesis as gaps carrying their cause, and the register fails validation unless
its coverage receipt names them. They never become threat rows, so the receipt is the only place
they can appear.

## What 1.4.0 changed

**The absent-input policy now says what "absent" means.** It applies only to an input genuinely
missing from the scope. A value that is PRESENT and does not match a precondition is an answer,
not a silence — the precondition is unmet and the angle does not fire. The first live run showed
why this needed saying: the mobile control-standard angle ran a full three-phase ticket against
a product whose stated form was an API service, because "the scope does not mention a mobile
client" was read as "the scope is silent on mobile".

**The coverage receipt is reconciled against the artifacts it restates.** An angle that ran and
whose every source refused it is `ran` with zero-reached cells — not `not_run`, which means the
precondition failed and nothing was attempted. Summarising the first as the second destroys the
distinction the whole survey is built to keep, in the one document a reader trusts to describe
the search. `--search` makes this a deterministic check rather than a matter of judgment, and
degrades with a SKIP line when it is not supplied.

## What 1.5.0 changed

**Every coverage cell now balances exactly: `returned = kept + dropped + deduped`.**

The old contract was self-contradictory. `SKILL.md` told the producer a cell's `kept` counts
RESULTS, while the reviewer's C21 graded it against distinct candidate rows — so a cell whose
queries returned the same item twice was correct by one rule and a finding by the other. Nobody
noticed because the shipped fixture happened to satisfy both.

The cost was real: across two live runs, three tickets rode that arithmetic to the revision cap
and parked for a human — every C21-caused park the survey has ever produced. `kept` now means
distinct candidate rows, the new per-cell `deduped` count carries results that collapsed into an
item already counted, and the validator enforces both the identity and `kept` against the
candidates. A producer self-heals to exit 0 before a reviewer sees the artifact.

What stays with the reviewer is the part a count cannot settle: whether a drop record's pattern
really is the declared cap truncating a weak tail, or a relevance cut wearing its clothes.

## Companion

[`reviewing-security-prior-art-survey`](reviewing-security-prior-art-survey.md) is the
acceptance gate, and its conditions file is the authoritative statement of the quality bar
for everything this skill emits.

## What 1.5.3 changed

The deterministic gate no longer blames the register for a bad `--extracts` path. A missing
directory, an empty one and a genuine citation mismatch all used to arrive as the same per-row
`evidence-resolves` failure, because `Path.glob` returns `[]` for a directory that is not there.
Only the third is the author's fault; the first two are a broken invocation, and the brief asks
the agent to self-heal to exit 0 — whose cheapest route from a per-row failure is deleting the
citations. `extracts-unreadable` and `extracts-empty` now name their own cause, print the
resolved cwd, and suppress the row-level checks.

## What 1.7.0 changed

From the first live map, whose review turned up every one of these by reading.

**Every named vendor now has a channel.** The vendor-advisory angle's sources were Microsoft's
advisory feed, two cloud providers' bulletins and a generic exploitability-feed class, so a product
on any other vendor could only vacate the angle. `named-vendor-advisories` is that vendor's own
advisory, bulletin and trust pages, one instance per vendor on the vendor's own host.

**A class of channel names the channel it used.** Six rows name a kind of channel rather than a
host (a write-up aggregator, a conference archive, a vendor's post-mortems), and the map had nowhere
to say which one it chose. Rows marked `instance: required` now take `instances`, by host or URL,
and one row may be split across the active and skipped lists on disjoint instances, since one
vendor's terms can bar the use while another's allow it.

**The exploitation signals are registry sources.** KEV, EPSS and the exploit archives were named in
the description and in the tier evidence, but no row existed, so a map that read one could not
stamp it without inventing a source. They are rows marked `role: signal`: read for one item's
evidence, owed by no coverage cell.

**The gate checks the source lists against the registry.** An id outside the registry, a source
both worked and skipped, a source of an applicable angle in neither list, and a source left active
for an angle that does not run all used to pass. The last is the tell a blind reviewer found by
eye in the planted silent-narrowing map; the planted file now moves that source to the skip list,
so it stays a test of judgment.

**A source read and then skipped keeps its sanitization record** on its skip entry. Checking a
source's terms means reading it, and the map had nowhere to say the read was sanitized.

**The attack-pattern catalog has a second host.** Its maintainer also publishes it as STIX bundles
in a threat-intelligence repository on a code host. A search found no such copy of the weakness
catalog, and its registry note says so as a search result.

## What 1.8.0 changed

Four things the first live map needed and had no field for, so it wrote them into term strings or
into free-form notes no gate could read.

**Corpus identifiers have their own list.** `CWE-434`, `T1190` and `v5.0.0-5.4` name a concept
inside one corpus; they are not sister terms, but they sat among the expansions and took slots
under the eight-term cap, which pushed real coverage into extra groups. They now go in a group's
`pins`, each with its source, outside the cap. A pin also makes an old reviewer tell
deterministic: citing a corpus identifier means the corpus was read, so the gate fails a pin
whose source is not stamped active.

**ASVS ids are pinned at three levels.** A chapter (`v5.0.0-5`), a section (`v5.0.0-5.4`) or a
requirement (`v5.0.0-5.4.2`). The pattern lives in the registry row, and the gate checks that a
pin's release is the release stamped. The cheat-sheet series has no chapters, so it is selected
at search time against each group's vocabulary, never listed or excluded in the map.

**A group can belong to one branch of an open decision.** `applies_when` names the assumption
that records the open choice, so a control that holds only if, say, attachments are stored is told
apart from one that holds either way.

**A structured field value says which fields hold it.** A VERIS enumeration value carries
`fields`, every field path that holds it, since one value can be coded under several. It is query
vocabulary only for a source the registry marks `query: structured`; run as free text against a
write-up archive it returns a zero that reads as an honest search, and the gate now fails a
free-text query built only from such terms.

## What 1.8.1 changed

**The valid map fixture is one a reviewer would approve.** A blind run of the reviewer skill on the
planted silent-narrowing map, which is derived from this fixture, caught the planted defect and then
six more the two shared: three applicable angles (mobile controls, disclosures, supply chain) with
every source skipped, two on reasons pointing at other skipped sources; an assumption citing a
signal the scope never gives; a risk list skipped because the scope was silent about an API; and
the payouts surface narrowed with no exclusion. The fixture now stamps a source for each of those
angles, adds a business-logic control group for payouts, and cites only signals the scope states.
Its corpus identifiers are pins, and no term is labelled `extracted` unless the scope states it;
the guide's worked example had the same labels, an unknown source id and a source active for an
angle it declared not to run, all corrected. A second blind run on the corrected fixture found
five more: two sources skipped by naming their own registry fallback as the substitute, the
cheat-sheet series skipped against the a1 brief, the supply-chain angle left without a source that
carries incidents, two skip reasons implying a read with no sanitization record, and three unstated
scope inputs missing from the assumptions. The fixture now stamps those sources on the release
current at its date (`v19.1` for the adversary-technique corpus, `rolling` for a mobile weakness
enumeration that had published no release yet), and the a2 search fixture gains the two cells the
newly active corpus owes. A third run caught two class-of-channel sources stamped as read on
reserved `.example` hosts, which no one can fetch: the taxonomy is now read on its publisher's own
host, and the incident catalog and the vendor channel are skipped with their true reasons (a
catalog path that answered not-found, a provider whose name never reached the map), the first
carrying the sanitization record a read-then-skipped source keeps. Both planted files are
regenerated from the corrected originals.

**The validate commands say what they need.** The validator imports PyYAML and jsonschema; every
command now says to run it under `uv run --no-project --with pyyaml --with jsonschema` where they
are not installed.

## What 1.8.2 changed

**The registry's fallbacks no longer loop.** The repository's fallback-graph guard read only the
singular `fallback` key, and this registry uses a `fallbacks` list, so it had never been walked.
Walked, it held one cycle: the aggregating open-source database and the platform advisory database
each named the other. The platform database is now a terminal, since its one substitute already
carries its records and is worked in its own cells of the same angle.
