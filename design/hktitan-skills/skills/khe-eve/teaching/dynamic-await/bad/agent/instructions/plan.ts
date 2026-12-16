// teaching: fetchPlan reaches the billing API and is awaited outside ctx.memo, so it runs before every model call
import { defineDynamic, defineInstructions } from "eve/instructions";
import { fetchPlan } from "../lib/billing";

export default defineDynamic(async (ctx) => {
  const plan = await fetchPlan(ctx.session.id);
  return defineInstructions({ role: "user", content: `The customer is on the ${plan.name} plan.` });
});
