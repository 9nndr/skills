export async function fetchPlan(sessionId: string): Promise<{ name: string }> {
  const response = await fetch(`${process.env.BILLING_API_URL}/v1/sessions/${encodeURIComponent(sessionId)}/plan`);
  if (!response.ok) throw new Error(`Billing answered ${response.status}.`);
  return (await response.json()) as { name: string };
}
