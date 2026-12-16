// teaching: the definition is built inside the memo; a memo saves plain JSON, so what comes back is no longer a definition and the turn fails
import { defineDynamic, defineInstructions } from "eve/instructions";
import { loadBrief } from "../lib/briefs";

export default defineDynamic((ctx) =>
  ctx.memo(ctx.session.id, async () =>
    defineInstructions({ role: "user", content: await loadBrief(ctx.session.id) }),
  ),
);
