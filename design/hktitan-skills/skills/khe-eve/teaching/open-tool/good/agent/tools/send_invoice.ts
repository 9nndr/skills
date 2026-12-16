import { defineTool } from "eve/tools";
import { always } from "eve/tools/approval";
import { z } from "zod";

export default defineTool({
  description: "Email one invoice to the customer it belongs to.",
  inputSchema: z.object({ invoiceId: z.string() }),
  approval: always(),
  async execute({ invoiceId }, ctx) {
    const response = await fetch(`${process.env.BILLING_API_URL}/v1/invoices/${encodeURIComponent(invoiceId)}/send`, {
      method: "POST",
      headers: { authorization: `Bearer ${process.env.BILLING_API_KEY}`, "idempotency-key": `send:${invoiceId}` },
      signal: ctx.abortSignal,
    });
    if (!response.ok) throw new Error(`Billing answered ${response.status}; the invoice was not sent.`);
    return { invoiceId, sent: true };
  },
});
