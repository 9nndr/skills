// teaching: no allow list and no approval, so the model can call every tool the server offers, deletes included, with nobody asked
import { defineMcpClientConnection } from "eve/connections";

export default defineMcpClientConnection({
  url: "https://mcp.tracker.example.com/mcp",
  description: "Issue tracker for the support team: search, read, create and update issues.",
  auth: { principalType: "app", getToken: async () => ({ token: process.env.TRACKER_API_KEY! }) },
});
