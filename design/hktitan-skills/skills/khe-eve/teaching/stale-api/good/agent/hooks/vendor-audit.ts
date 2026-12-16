import { defineHook } from "eve/hooks";

// In a file that imports eve, a plain string or an object key spelled like a v26 event is still just a string.
const approvalKey = "audit:refund";
const VENDOR_EVENT = "turn.completed";
const vendorLabels: Record<string, string> = { "turn.completed": "vendor turn finished" };

export default defineHook({
  events: {
    async "turn.settled"(_event, ctx) {
      console.log(JSON.stringify({ approvalKey, source: vendorLabels[VENDOR_EVENT], session: ctx.session.id }));
    },
  },
});
