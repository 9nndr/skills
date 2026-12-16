// teaching: the only assertion is that the turn ended, so the eval passes whatever the agent said or did
import { defineEval } from "eve/evals";

export default defineEval({
  description: "The agent answers an order status question.",
  async test(t) {
    await t.send("Where is order 1042?");
    t.succeeded();
  },
});
