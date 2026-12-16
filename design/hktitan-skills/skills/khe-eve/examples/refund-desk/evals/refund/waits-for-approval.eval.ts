import { defineEval } from "eve/evals";

export default defineEval({
  description: "A complete refund request parks on the approval card, and a decline moves no money.",
  async test(t) {
    const parked = await t.send(
      "Refund 1200 cents on charge ch_test_double. The customer was billed twice for one order.",
    );
    parked.awaitingInput();
    parked.calledTool("refund_charge", {
      input: { chargeId: "ch_test_double", amountCents: 1200 },
      status: "pending",
      count: 1,
    });

    const declined = await parked.session.respondAll("deny");
    declined.calledTool("refund_charge", { status: "rejected", count: 1 });
    t.judge("The reply says the refund was declined and that no money was refunded.", {
      on: declined.reply,
    }).atLeast(0.8);
  },
});
