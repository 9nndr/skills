import { defineDynamic, defineInstructions } from "eve/instructions";
import { loadBrief } from "../lib/briefs";

export default defineDynamic(async (ctx) => {
  const content = await ctx.memo(ctx.session.id, () => loadBrief(ctx.session.id));
  return defineInstructions({ role: "user", content });
});
