import { defineDynamic, defineInstructions } from "eve/instructions";

export default defineDynamic(async (ctx) => {
  const url = `${process.env.BILLING_API_URL}/v1/sessions/${ctx.session.id}/plan`;
  const plan = await ctx.memo(ctx.session.id, async ({ abortSignal }) => {
    const response = await fetch(url, { signal: abortSignal });
    return (await response.json()) as { name: string };
  });
  return defineInstructions({ role: "user", content: `The customer is on the ${plan.name} plan.` });
});
