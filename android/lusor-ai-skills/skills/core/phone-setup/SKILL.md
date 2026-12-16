---
name: phone-setup
description: Use when the user has no phone connected to Lusor yet, wants to pair their own iPhone or Android phone, or hits an offline or disconnected phone while using Lusor MCP tools.
---

# Connect your phone to Lusor

1. **Check current phones.** Call `lusor_list_phones` to see whether a phone is already paired and online.
2. **Ask the platform if unknown.** Ask whether the user wants to connect an iPhone or an Android phone.
3. **Get live setup steps.** Call `lusor_connect_phone({ platform: "iphone" })` or `lusor_connect_phone({ platform: "android" })`. Present the exact `steps` and `link` it returns clearly.
4. **Wait for pairing.** Once the user begins pairing on their device, call `lusor_connect_phone` again with `wait_seconds: 50` until `status` is `"connected"` and the new `phone` appears.
5. **Confirm readiness.** Once connected, report the phone's name and `phone_id`, and offer to verify with a read-only `lusor_screenshot` or `lusor_screen_state` check or start their first task.
