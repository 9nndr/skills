// teaching: the kind of agent/channels/slack.ts is "channel:slack", so this compare is never true and the hook never runs
import { defineHook } from "eve/hooks";

export default defineHook({
  events: {
    async "turn.started"(_event, ctx) {
      if (ctx.channel.kind !== "slack") return;
      console.log(`Slack turn in session ${ctx.session.id}`);
    },
  },
});
