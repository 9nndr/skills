// teaching: thresholdPercent is the pre-1.0 name; eve 1.x reads compaction.threshold
import { defineAgent } from "eve";

export default defineAgent({
  model: "openai/gpt-6-luna-fast",
  compaction: { thresholdPercent: 0.7 },
});
