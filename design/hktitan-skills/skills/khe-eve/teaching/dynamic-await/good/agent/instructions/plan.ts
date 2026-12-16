import { defineDynamic, defineInstructions } from "eve/instructions";
import { fetchPlan } from "../lib/billing";

export default defineDynamic(async (ctx) => {
  const plan = await ctx.memo(ctx.session.id, () => fetchPlan(ctx.session.id));
  return defineInstructions({ role: "user", content: `The customer is on the ${plan.name} plan.` });
});
