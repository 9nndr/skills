import { isChannel } from "eve/channels";
import { defineHook } from "eve/hooks";

import slack from "../channels/slack";

export default defineHook({
  events: {
    async "turn.started"(_event, ctx) {
      if (!isChannel(ctx.channel, slack)) return;
      console.log(`Slack turn in session ${ctx.session.id}`);
    },
  },
});
