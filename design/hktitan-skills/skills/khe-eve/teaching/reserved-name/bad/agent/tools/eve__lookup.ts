// teaching: eve keeps every name that starts with eve__ for its own tools, so the build rejects this file
import { defineTool } from "eve/tools";
import { z } from "zod";
import { findOrder } from "../lib/orders";

export default defineTool({
  description: "Look up one order by its id and return its status and total.",
  inputSchema: z.object({ orderId: z.string() }),
  execute: ({ orderId }) => findOrder(orderId),
});
