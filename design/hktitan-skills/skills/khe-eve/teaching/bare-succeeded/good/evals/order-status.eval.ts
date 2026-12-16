import { defineEval } from "eve/evals";
import { includes } from "eve/evals/expect";

export default defineEval({
  description: "The agent looks the order up before it states a status.",
  async test(t) {
    const turn = await t.send("Where is order 1042?");
    t.succeeded();
    t.calledTool("lookup_order", { input: { orderId: "1042" }, count: 1 });
    t.check(turn.reply, includes("1042"));
  },
});
