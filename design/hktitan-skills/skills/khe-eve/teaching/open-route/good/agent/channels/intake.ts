import { defineChannel, POST } from "eve/channels";
import { jwtHmac, localDev, routeAuth } from "eve/channels/auth";

const auth = [
  jwtHmac({
    algorithm: "HS256",
    issuer: "https://desk.example.com",
    audiences: ["intake"],
    secret: process.env.DESK_JWT_SECRET!,
  }),
  localDev(),
];

export default defineChannel({
  routes: [
    POST("/eve/v1/intake/threads/:threadId/messages", async (request, { from, params }) => {
      const caller = await routeAuth(request, auth);
      if (caller instanceof Response) return caller;
      const body = (await request.json()) as { message: string };
      const delivery = await from(params.threadId).send(body.message, { auth: caller });
      return Response.json(delivery, { status: 202 });
    }),
  ],
});
