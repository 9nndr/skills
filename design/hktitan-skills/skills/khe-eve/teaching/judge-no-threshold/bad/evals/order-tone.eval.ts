// teaching: the judgment has no bar, so it is recorded and never fails, even under --strict
import { defineEval } from "eve/evals";

export default defineEval({
  description: "A late order gets an apology and a next step.",
  async test(t) {
    await t.send("Order 1042 is two weeks late and nobody has told me why.");
    t.succeeded();
    t.calledTool("lookup_order");
    t.judge("The reply apologises once and names one concrete next step.");
  },
});
