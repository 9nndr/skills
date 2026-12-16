---
name: technical-documentation
description: "Write or revise firmware interface specs, design records, bench procedures, integration guides and release documentation with precise versioning and verifiable instructions."
---

# Technical Documentation

## Establish the reader and source

Get the intended reader and task, document type, accepted terminology, artifact/board scope, existing style, and authoritative implementation or specifications. Identify whose approval or execution evidence is needed.

## Write for the engineering action

1. Trace claims about commands, symbols, registers and timing to the relevant versioned source. Include preconditions, exact inputs and units, observable results, error path and recovery where the reader acts on hardware or persistent state.
2. Choose an artifact suited to the reader. Specify direction, units, valid range and error behavior in an interface contract. In a test procedure pair each stimulus with measurement point, pass threshold and stop conditions.
3. Make assumptions and TODOs visible. Capture jurisdiction- or policy-dependent assertions as source-backed requirements when relevant. Preserve the author's wording and decisions outside the requested edit.
4. Use minimal diagrams or tables when they encode state, ownership or wiring better than prose. Sanitize identifiers, customer data, credentials and protected vendor material.

## Verify and deliver

For a bootloader procedure, walk through power-up, success and interruption checkpoints against actual tooling and approved fixtures. Return the requested document and evidence-backed unresolved items. Report achieved L0–L5 levels for the underlying engineering claims, distinguishing static walkthroughs from executed procedures.
