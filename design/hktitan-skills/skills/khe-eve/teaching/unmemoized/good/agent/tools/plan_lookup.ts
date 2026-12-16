import { defineDynamic, defineTool } from "eve/tools";
import { z } from "zod";

// The resolver's own read is memoized. The fetch in execute runs when the tool is called, so it is not a read before every model call.
export default defineDynamic(async (ctx) => {
  const billing = await ctx.memo(ctx.session.id, async ({ abortSignal }) => {
    const response = await fetch(`${process.env.BILLING_API_URL}/v1/endpoint`, { signal: abortSignal });
    return (await response.json()) as { url: string };
  });
  return defineTool({
    description: "Look up the plan a customer is on.",
    inputSchema: z.object({ customerId: z.string() }),
    async execute({ customerId }) {
      const response = await fetch(`${billing.url}/plans/${customerId}`);
      return (await response.json()) as { name: string };
    },
  });
});
