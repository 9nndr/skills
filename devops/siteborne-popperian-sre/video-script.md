# Popperian SRE - 5-Minute Video Storyboard

## 0:00–0:25 — Problem
**Visual:** Screen recording of a PagerDuty alert: "Checkout latency rise at 2:13 AM."
**Action:** The user types into their IDE (e.g., Claude Code): "Why did checkout latency rise?"
**Voiceover:** "When an incident strikes, SREs are under immense pressure. The danger with most AI assistants is they jump to the first plausible explanation and look for evidence that agrees with it. This confirmation bias can lead to disastrous automated remediations."

## 0:25–0:55 — Product
**Visual:** Slide showing the Popperian SRE architecture vs Standard RAG.
**Voiceover:** "Popperian SRE does not search only for evidence that agrees with its first guess. It constructs alternatives and asks what evidence would prove each one wrong."

## 0:55–2:30 — Live investigation
**Visual:** Screen recording of the agent executing the `SKILL.md` workflow.
**Action:**
- Terminal output showing `DISCOVER_SCHEMA` hitting OpenSearch mappings.
- Output showing `RETRIEVE_ANALOGUES` fetching past vector matches.
- The agent lists 3 hypotheses (DB Lock, Network Timeout, CPU Queuing).
- The agent outputs PPL query tests explicitly marked as `DESIGN_DISCRIMINATING_TESTS`.
- OpenSearch JSON results stream back. The agent strikes out "Network Timeout" due to contradictory evidence.
**Voiceover:** "Watch as the agent dynamically discovers index schemas, retrieves historical analogies via k-NN, and generates adversarial PPL queries to eliminate hypotheses one by one."

## 2:30–3:20 — Proof-carrying report
**Visual:** The IDE renders the Markdown Incident Report.
**Action:** Highlighting the exact PPL queries and result hashes that led to the conclusion.
**Voiceover:** "The result is not a black-box guess, but a proof-carrying report detailing exactly which tests were run, what data was found, and which hypotheses survived."

## 3:20–3:55 — Safe refusal, enforced twice
**Visual:** A new scenario: "Why did the payment service fail at 4:00 AM?"
**Action:** The agent stops and outputs a RED REFUSAL block. "Required trace telemetry is missing. Unable to discriminate between DB failure and external API failure. Refusing to recommend remediation."
**Voiceover:** "If the evidence is missing or inconclusive, the sufficiency gate refuses to guess. And because a prompted rule can be missed, a second, deterministic check — the report guard — re-scans the agent's own written report before it reaches you, and rejects it if it claims a cause the gate never verified."

## 3:55–4:30 — Measured, not claimed
**Visual:** A slide displaying `artifacts/benchmark/live-results.json` next to `artifacts/mutation-testing/results.json`.
**Voiceover:** "We didn't just build a demo. We evaluated this live against a real OpenSearch cluster across all six incident scenarios in our corpus: 100% accuracy and 83% safe remediation for Popperian SRE, versus 0% safe remediation for a supportive-only baseline that never checks a second hypothesis — with zero false remediations on either side. Every safety check is mutation-tested: we disabled each one in the real source and confirmed the test suite catches it. Sixteen for sixteen."

## 4:30–5:00 — Portability and installation
**Visual:** Terminal split screen.
**Action:** Left side: `npx skills add siteborne/popperian-sre@popperian-sre --full-depth`. Right side: Docker compose spinning up OpenSearch.
**Voiceover:** "Built on open standards. Install it as a portable agent skill in your favorite IDE, or run it through the OpenSearch MCP Server. Thank you."
