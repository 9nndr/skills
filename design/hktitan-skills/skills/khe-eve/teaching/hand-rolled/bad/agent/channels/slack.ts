// teaching: a Slack webhook written by hand; the registry ships a Slack channel that verifies signatures, maps threads to sessions and renders approvals
import { defineChannel, POST } from "eve/channels";

type SlackEvent = { team_id: string; event: { thread_ts: string; text: string; user: string } };

export default defineChannel({
  routes: [
    POST("/eve/v1/slack/events", async (request, { from }) => {
      const { team_id, event } = (await request.json()) as SlackEvent;
      await from(event.thread_ts).send(event.text, {
        auth: {
          attributes: {},
          authenticator: "slack",
          principalId: `slack:${team_id}:${event.user}`,
          principalType: "user",
        },
      });
      return new Response(null, { status: 200 });
    }),
  ],
});
