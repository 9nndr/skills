import { z } from "zod";

const Plan = z.object({ name: z.string(), seats: z.number().int(), refundLimitCents: z.number().int() });

export type Plan = z.infer<typeof Plan>;

export async function fetchPlan(customerId: string, signal: AbortSignal): Promise<Plan> {
  const url = new URL(`/v1/customers/${encodeURIComponent(customerId)}/plan`, process.env.BILLING_API_URL);
  const response = await fetch(url, {
    headers: { authorization: `Bearer ${process.env.BILLING_API_KEY}` },
    signal,
  });
  if (!response.ok) throw new Error(`Billing answered ${response.status} for the plan lookup.`);
  return Plan.parse(await response.json());
}
