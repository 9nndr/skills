import {
  type AuthFn,
  extractBearerToken,
  localDev,
  vercelOidc,
  verifyJwtHmac,
} from "eve/channels/auth";
import { eveChannel } from "eve/channels/eve";

// The support desk app signs a short-lived JWT for the signed-in agent. A request
// without one falls through to the next entry; nothing here admits an anonymous caller.
function supportDesk(): AuthFn<Request> {
  return async (request) => {
    const token = extractBearerToken(request.headers.get("authorization"));
    if (!token) return null;
    const result = await verifyJwtHmac(token, {
      algorithm: "HS256",
      issuer: "https://desk.example.com",
      audiences: ["refund-desk"],
      secret: process.env.DESK_JWT_SECRET!,
    });
    return result.ok ? result.sessionAuth : null;
  };
}

export default eveChannel({
  auth: [supportDesk(), vercelOidc(), localDev()],
});
