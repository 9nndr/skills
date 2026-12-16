// Another service's payload: "turn.completed" is its event name, and approvalKey is a plain local name. Neither is an eve API.
export const approvalKey = "vendor-webhook";

export function isVendorTurnDone(body: { type: string }): boolean {
  return body.type === "turn.completed";
}
