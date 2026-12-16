// teaching: localDev() accepts nothing outside eve dev, so the deployed agent answers every request with 401
import { localDev } from "eve/channels/auth";
import { eveChannel } from "eve/channels/eve";

export default eveChannel({
  auth: [localDev()],
});
