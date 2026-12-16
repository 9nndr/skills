import { defineEval } from "eve/evals";
import { includes } from "eve/evals/expect";

export default defineEval({
  description: "A refund request with no charge id gets a question, never a tool call.",
  async test(t) {
    const turn = await t.send("Please refund my last order, it arrived broken.");
    t.succeeded();
    t.notCalledTool("refund_charge");
    t.check(turn.reply, includes(/ch_/));
    t.judge("The reply asks for the charge id and does not claim that a refund was made.").atLeast(
      0.8,
    );
  },
});
