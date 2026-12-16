import { jwtHmac, localDev, vercelOidc } from "eve/channels/auth";
import { eveChannel } from "eve/channels/eve";

export default eveChannel({
  auth: [
    jwtHmac({
      algorithm: "HS256",
      issuer: "https://desk.example.com",
      audiences: ["refund-desk"],
      secret: process.env.DESK_JWT_SECRET!,
    }),
    vercelOidc(),
    localDev(),
  ],
});
