// teaching: the Stripe SDK is imported at the top, so it ships in the function and loads at every instance start, even for turns that never call this tool
import { defineTool } from "eve/tools";
import Stripe from "stripe";
import { z } from "zod";

export default defineTool({
  description: "Look up one card charge and return its amount and status.",
  inputSchema: z.object({ chargeId: z.string().startsWith("ch_") }),
  async execute({ chargeId }) {
    const stripe = new Stripe(process.env.STRIPE_SECRET_KEY!);
    const charge = await stripe.charges.retrieve(chargeId);
    return { amountCents: charge.amount, status: charge.status };
  },
});
