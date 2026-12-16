import { defineTool } from "eve/tools";
import { always } from "eve/tools/approval";
import { z } from "zod";

export default defineTool({
  description:
    "Refund part or all of one card charge. A person approves every call before it runs.",
  inputSchema: z.object({
    chargeId: z.string().startsWith("ch_").describe("The charge to refund."),
    amountCents: z.number().int().positive().describe("Amount to refund, in cents."),
    reason: z.string().min(1).describe("Why the customer is refunded, in one sentence."),
  }),
  approval: always(),
  async execute({ chargeId, amountCents, reason }, ctx) {
    // Loaded here, not at the top of the file: every top-level import ships in the
    // function and runs at instance startup.
    const { default: Stripe } = await import("stripe");
    const stripe = new Stripe(process.env.STRIPE_SECRET_KEY!);

    // One refund of this amount on this charge per session. A replayed step, or a
    // second call the model makes after an unclear result, sends the same key and
    // Stripe answers with the first refund instead of moving money twice.
    const idempotencyKey = `refund:${ctx.session.id}:${chargeId}:${amountCents}`;

    const refund = await stripe.refunds.create(
      { charge: chargeId, amount: amountCents, metadata: { reason } },
      { idempotencyKey },
    );
    return { refundId: refund.id, status: refund.status, amountCents: refund.amount };
  },
});
