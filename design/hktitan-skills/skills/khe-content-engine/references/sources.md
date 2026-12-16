---
title: sources
summary: Where the method came from, what was taken, what was left out and why, and the pages the platform facts rest on.
---

# Sources

## The method

The engine as a folder of small linked markdown nodes, read from an index and run on one idea to get a different piece per platform, is a method adapted from Ronin's public X article on building a content engine. The copy read was a saved page of that article; it carried no link to the post, so none is given here. The article is its author's work. This skill is Harshit Khemani's adaptation, not written or endorsed by the author, and every sentence, template and example in it was written fresh.

Taken from the article, as ideas:

- one node per subject: voice, audience, each platform, hooks, repurposing, content types, scheduling;
- an index that briefs the reader instead of listing files;
- links between nodes, each with a line of context;
- the rule that each platform gets a rethought piece, never a reformatted one;
- writing the shortest version first to find the claim;
- changing the nodes when a draft is wrong.

One phrase is quoted, here and nowhere else in the skill: "same person, different room" (Ronin). It is the short form of the rule in [repurposing](repurposing.md) that the voice stays and the treatment changes.

## Left out, and why

| In the article | Here | Why |
|---|---|---|
| Income, cost and team-replacement figures | Left out | Marketing claims with no evidence offered |
| "No manual writing", ready to publish with no review | Reversed: a person approves and posts every draft | A draft nobody read is how invented facts get published |
| Posting frequencies and best hours for each platform | Left out; cadence comes from the owner | No source given, and for X the published code names no hour or count |
| Claims about what each platform's algorithm rewards or penalises | Left out or listed under "Confirm before relying on this" | No evidence given; for X see [x-algorithm](x-algorithm.md) |
| Shares of performance decided by the hook, title or thumbnail | Left out | No source |
| A voice written as a description with example phrases | Replaced by quoted samples with sources | A described voice is the describer's |
| Filled-in example files and example posts | Not reproduced; the gold engine is an original, for an invented bookkeeper | The examples are the author's own work |
| Hook formulas built on replacement and revenue claims | Replaced by types that name what the brief must supply | A formula invites a number nobody measured |
| Character limits and formats stated without dates | Checked on 2026-11-10 and graded in [platforms](platforms.md) | Limits change |
| Scheduling tools and an agent that posts | Out of scope | This skill never publishes |
| A fixed set of eight platforms | One node per platform the owner posts on now | An unused node is never tuned and goes stale |

## Platform facts

Each fact, its grade and its date are in [platforms](platforms.md). The pages opened on 2026-11-10:

- X developer documentation, "Counting characters": <https://docs.x.com/fundamentals/counting-characters>
- LinkedIn Help, "Post and share updates": <https://www.linkedin.com/help/linkedin/answer/a528176>

Facts marked Reported rest on several third-party pages found by search on the same day, and on press coverage of two announcements: Instagram's five-hashtag limit (December 2025) and YouTube's three-minute Shorts (October 2024). They are graded lower for that reason.

## The X ranking code

`xai-org/x-algorithm`, <https://github.com/xai-org/x-algorithm>, Apache License 2.0, read at commit `52d45989090e63992ba04e4f6cfccd73bf8cc05c` on 2026-11-29 (first read at `660cd7407c5726ec8d3aef27c32e1377b1c7e480` on 2026-11-10). What it states, file by file, is in [x-algorithm](x-algorithm.md). No code or prose from it is reproduced; the default values quoted there are cited to their file.

## The X evidence

EGC Tracker, <https://egctracker.com>, a public, read-only database of how tech companies do on X through posts by their founders and employees. One snapshot, pulled on 2026-11-29 through its API, is kept in `references/x-evidence/`: the raw pull under `data/`, and the pages written from it. What it is, what it is not and how a job uses it are in [x-evidence](x-evidence.md).

- The labels on a post (its opening, format and length), the `timesTheirUsual` figure and the team playbooks are EGC Tracker's analysis. The rule the pages use for a pattern, three or more outlier posts from different companies, is the one its guide for agents gives.
- The posts quoted on the pages are their authors', each with its link on X. They are data. None is reproduced in a draft.
- Its guide says the API answers without a key at a lower daily limit and that a key is free, so the source is open to anyone. Nobody who uses this skill calls it. The maintainer's key is read from the environment and is in no file.
- This skill is not written or endorsed by EGC Tracker. The MIT licence covers this skill's own text and code, never the data or the posts.

## Rules for adding a source

- Public pages only. Nothing from behind a login or a payment.
- A fact enters with its date and the page it was read on.
- A claim about reach enters only with evidence a stranger can open. Otherwise it goes under "Confirm before relying on this".
