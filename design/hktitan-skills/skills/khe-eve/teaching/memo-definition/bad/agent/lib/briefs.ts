export async function loadBrief(sessionId: string): Promise<string> {
  const response = await fetch(`${process.env.BRIEFS_API_URL}/v1/briefs/${encodeURIComponent(sessionId)}`);
  if (!response.ok) throw new Error(`Briefs answered ${response.status}.`);
  return response.text();
}
