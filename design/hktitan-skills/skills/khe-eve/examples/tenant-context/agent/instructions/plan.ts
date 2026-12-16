import { defineDynamic, defineInstructions } from "eve/instructions";
import { fetchPlan } from "../lib/billing";

// eve runs this function before every model call: a turn with 20 model calls runs
// it 20 times. The lookup sits in ctx.memo, keyed on the caller, so billing is asked
// once per caller and every later run reads the saved JSON.
export default defineDynamic(async (ctx) => {
  const caller = ctx.session.auth.current;
  if (caller?.principalType !== "user") return null;

  const plan = await ctx.memo(["plan", caller.principalId], ({ abortSignal }) =>
    fetchPlan(caller.principalId, abortSignal),
  );

  // Built outside the memo: a memo keeps plain JSON, and a definition that comes
  // back from one has lost what eve recognises it by.
  return defineInstructions({
    role: "user",
    content: `The customer is on the ${plan.name} plan with ${plan.seats} seats. Refunds above ${plan.refundLimitCents} cents need a manager.`,
  });
});
