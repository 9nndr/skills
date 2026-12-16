import { defineMcpClientConnection } from "eve/connections";

export default defineMcpClientConnection({
  url: "https://mcp.tracker.example.com/mcp",
  description: "Issue tracker for the support team: search, read, create and update issues.",
  auth: { principalType: "app", getToken: async () => ({ token: process.env.TRACKER_API_KEY! }) },
  tools: { allow: ["search_issues", "get_issue", "create_issue", "update_issue"] },
  approval: ({ toolName }) =>
    toolName.endsWith("__search_issues") || toolName.endsWith("__get_issue")
      ? "not-applicable"
      : "user-approval",
});
