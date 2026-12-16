---
name: datasheet-analysis
description: "Extract and reconcile embedded datasheet, reference manual, device appendix and silicon errata requirements for a specific part or peripheral."
---

# Datasheet analysis

Use when a device decision depends on published hardware behavior. Use hardware analysis when the primary artifact is a schematic, PCB or electrical measurement.

## Inputs

Request the full part number, package, silicon revision, voltage and temperature ranges and the document revisions. Obtain the relevant datasheet, reference manual, errata, and vendor application note only where applicable.

## Analysis workflow

1. Check each source's scope and applicability to the exact device and revision. Use datasheet electrical bounds, reference manual register semantics and matching silicon errata in their respective roles. Resolve conflicting claims with document provenance or an explicit open question.
2. Extract design-relevant minima and maxima with units and test conditions. Treat typical values as estimates. Separate operating conditions, absolute maximum ratings and guaranteed timing.
3. For registers and sequences, cite document revision, section/table and field. Verify reset values, reserved bits, access semantics, required delays and clock dependencies before proposing any write.
4. Tie each applicable erratum to the triggering conditions, workaround limits and a test. Distinguish documented guarantees from a bench observation.

## Evidence and output

Produce a traceable constraints and errata table with the decision each row drives, confidence, gaps and verification level. Typical document-only analysis reaches L1. Do not extrapolate undocumented module or silicon behavior.

For example, SPI maximum clock depends on direction, loading and voltage. Use the guaranteed table conditions and budget data-valid margin at the receiver.
