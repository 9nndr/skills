// teaching: toolName arrives as tracker__delete_issue, so this compare is never true and a delete runs with nobody asked
import { defineMcpClientConnection } from "eve/connections";

export default defineMcpClientConnection({
  url: "https://mcp.tracker.example.com/mcp",
  description: "Issue tracker for the support team: search, read and delete issues.",
  auth: { principalType: "app", getToken: async () => ({ token: process.env.TRACKER_API_KEY! }) },
  tools: { allow: ["search_issues", "get_issue", "delete_issue"] },
  approval: ({ toolName }) => (toolName === "delete_issue" ? "user-approval" : "not-applicable"),
});
