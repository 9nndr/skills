// teaching: the fetch sits outside ctx.memo, so billing is called before every model call of every turn
import { defineDynamic, defineInstructions } from "eve/instructions";

export default defineDynamic(async (ctx) => {
  const url = `${process.env.BILLING_API_URL}/v1/sessions/${ctx.session.id}/plan`;
  const plan: { name: string } = await fetch(url).then((response) => response.json());
  return defineInstructions({ role: "user", content: `The customer is on the ${plan.name} plan.` });
});
