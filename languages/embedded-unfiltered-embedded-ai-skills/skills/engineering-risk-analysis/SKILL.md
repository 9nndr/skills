---
name: engineering-risk-analysis
description: "Construct or update an embedded engineering risk register, failure mode analysis or mitigation review for safety, reliability, manufacturability, supply, integration and release risks."
---

# Engineering Risk Analysis

## Set scope and criteria

Get functions and interfaces, operating states, failure history, exposure, defined severity/detection scales, acceptance authority and relevant constraints. Keep observed failure rates distinct from estimates and unavailable evidence.

## Analyze and close risks

1. Describe each risk as a cause, failure mode and local/system consequence. Include the state and relevant dependencies. Trace common-cause paths through shared power, clocks, storage, connectivity and software release infrastructure.
2. Record current controls with evidence and explicitly state their coverage. Rank severity and exposure on the agreed scale, documenting uncertainty and escalation conditions. Treat numerical scores as prioritization aids and preserve critical consequences in the review.
3. For material risks, define a prevention or detection/containment action, owner, deadline and measurable closure evidence. Evaluate how the mitigation can fail or combine with independent failures, then review residual and newly introduced risks.
4. Route irreversible changes, safety acceptance and release waivers to the designated owner. Preserve confidentiality when using field incident and supplier data.

## Verify and deliver

For a brownout during metadata write, analyze corrupt persistent state and boot availability, then tie mitigation closure to staged interruption tests. Return the register with scoring rationale, controls, evidence, residual risk and explicit disposition. Report achieved L0–L5 levels and any missing physical or qualification evidence.
