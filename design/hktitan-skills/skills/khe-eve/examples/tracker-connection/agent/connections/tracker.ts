import { defineMcpClientConnection } from "eve/connections";

const READS = ["search_issues", "get_issue"];
const WRITES = ["create_issue", "update_issue"];

// eve hands the policy the qualified name, tracker__create_issue. Comparing it with
// a bare "create_issue" is never true, so the gate would never fire.
const names = (toolName: string, list: string[]) =>
  list.some((name) => toolName.endsWith(`__${name}`));

export default defineMcpClientConnection({
  url: "https://mcp.tracker.example.com/mcp",
  description: "Issue tracker for the support team: search, read, create and update issues.",
  auth: {
    principalType: "app",
    getToken: async () => ({ token: process.env.TRACKER_API_KEY! }),
  },
  // The server also offers delete_issue and bulk tools. The model is never shown them.
  tools: { allow: [...READS, ...WRITES] },
  approval: ({ toolName }) => {
    if (names(toolName, READS)) return "not-applicable";
    // Writes ask, and so does any name this file does not know.
    return "user-approval";
  },
});
