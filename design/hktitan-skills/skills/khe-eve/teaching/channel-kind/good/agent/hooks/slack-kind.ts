import { defineHook } from "eve/hooks";

// The kind of agent/channels/slack.ts is "channel:slack", so the prefixed compare is true. isChannel is the documented way.
export default defineHook({
  events: {
    async "turn.started"(_event, ctx) {
      if (ctx.channel.kind !== "channel:slack") return;
      console.log(`Slack turn in session ${ctx.session.id}`);
    },
  },
});
