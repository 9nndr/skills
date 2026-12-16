// teaching: the route reads no credential and starts the session with auth: null, so anyone who finds the URL drives the agent as nobody
import { defineChannel, POST } from "eve/channels";

export default defineChannel({
  routes: [
    POST("/eve/v1/intake/threads/:threadId/messages", async (request, { from, params }) => {
      const body = (await request.json()) as { message: string };
      const delivery = await from(params.threadId).send(body.message, { auth: null });
      return Response.json(delivery, { status: 202 });
    }),
  ],
});
