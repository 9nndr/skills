import { defineTool } from "eve/tools";
import { z } from "zod";

export default defineTool({
  description: "Look up one card charge and return its amount and status.",
  inputSchema: z.object({ chargeId: z.string().startsWith("ch_") }),
  async execute({ chargeId }) {
    const { default: Stripe } = await import("stripe");
    const stripe = new Stripe(process.env.STRIPE_SECRET_KEY!);
    const charge = await stripe.charges.retrieve(chargeId);
    return { amountCents: charge.amount, status: charge.status };
  },
});
