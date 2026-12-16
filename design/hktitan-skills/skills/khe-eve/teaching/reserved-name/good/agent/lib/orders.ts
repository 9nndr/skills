export async function findOrder(orderId: string): Promise<{ status: string; totalCents: number }> {
  const response = await fetch(`${process.env.ORDERS_API_URL}/v1/orders/${encodeURIComponent(orderId)}`);
  if (!response.ok) throw new Error(`Orders answered ${response.status}.`);
  return (await response.json()) as { status: string; totalCents: number };
}
