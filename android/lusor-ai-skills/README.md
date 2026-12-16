# Lusor skills

Lusor is mobile infrastructure for AI agents. This is the catalog of its skills, in the [Agent Skills](https://agentskills.io) format. Core skills teach an agent to use Lusor's MCP server on your own iPhone or Android. App skills teach it to use one phone app. Claude Code, Cursor and OpenAI Codex can also install the catalog as a plugin.

This repository is a distribution catalog. Each release copies every folder under `skills/` from its source repository. Install skills from here, and open pull requests in the source repository.

## Install

```bash
npx skills add lusor-ai/skills
```

This opens a picker over the whole catalog. To install one skill by name:

```bash
npx skills add lusor-ai/skills --skill <name>
```

## Catalog layout

| Path | What it holds | Source |
|---|---|---|
| [`skills/core/`](./skills/core) | MCP and workflow skills: running phone tasks, reading app data, connecting a phone | [`lusor-ai/plugins`](https://github.com/lusor-ai/plugins) |
| [`skills/apps/`](./skills/apps) | Phone app skills: where things are in an app, which steps work, and the traps to avoid | [`lusor-ai/lusor`](https://github.com/lusor-ai/lusor/tree/main/skills) |

## Where to open a pull request

- **Phone app skills** go to [`lusor-ai/lusor`](https://github.com/lusor-ai/lusor). New app skills start in `skills-unverified/`. The README in `skills/` there explains the format, the scope rules and how a skill is verified on a real phone.
- **MCP and workflow skills** go to [`lusor-ai/plugins`](https://github.com/lusor-ai/plugins), under `plugins/lusor/skills/`.

Each release replaces this whole repository, so pull requests here are not merged.

## Earn Lusor credits

Lusor pays 2,500 Lusor credits for each merged new app skill verified on a real phone, and 500 credits for each merged substantive flow or reference added to an existing app skill. Lusor grants the credits after maintainer review and merge, not when you open the pull request. [CONTRIBUTING.md](CONTRIBUTING.md) has the terms, the pull request checklist and how to claim.

## Skills

### Core

| Skill | Description |
|---|---|
| [`lusor`](./skills/core/lusor) | Use when the user asks to control their iPhone or Android phone, run a task in a mobile app, read or extract data from a phone app, inspect a phone screen, or connect a phone to Lusor. Picks the right lusor_* MCP tool across app data (lusor_map, lusor_scrape, lusor_crawl, lusor_interact), phone agent tasks (lusor_agent), direct screen control (lusor_screenshot, lusor_screen_state, lusor_phone_action), and phone setup (lusor_connect_phone). |
| [`phone-app-data`](./skills/core/phone-app-data) | Use when extracting text, structured JSON, screenshots, or multi-page listings from real iPhone or Android apps with Lusor's app-data MCP tools (lusor_map, lusor_scrape, lusor_crawl, lusor_check_crawl_status, lusor_interact, lusor_interact_stop). |
| [`phone-setup`](./skills/core/phone-setup) | Use when the user has no phone connected to Lusor yet, wants to pair their own iPhone or Android phone, or hits an offline or disconnected phone while using Lusor MCP tools. |
| [`phone-tasks`](./skills/core/phone-tasks) | Use when handing a multi-step job on the user's iPhone or Android phone to Lusor's autonomous phone agent (lusor_agent, lusor_agent_status, lusor_agent_reply, lusor_stop), installing free apps from the App Store or Play Store, or combining agent runs with direct screen checks. |

### Apps

An app skill is verified when a Lusor run on a real phone completed its tasks. The run record is in `verification.json` beside the skill.

| Skill | Platform | Verified on a real phone | Description |
|---|---|---|---|
| [`airbnb`](./skills/apps/airbnb) | Android, iPhone | Verified 2026-12-08 | Search and compare stays in the Airbnb app on Android and iPhone. Use when the task involves finding a place to stay by destination, dates and guests, filtering by price or amenities, reading a listing's price, rating or details, or switching between the map and the list. |
| [`amazon-shopping`](./skills/apps/amazon-shopping) | Android, iPhone | Verified 2026-12-08 | Navigate and automate the Amazon Shopping app on Android and iPhone. Use when the task involves searching Amazon, filtering results by price, browsing products, adding to cart, or checking out. |
| [`best-buy`](./skills/apps/best-buy) | Android, iPhone | Verified 2026-12-08 | Search and compare products in the Best Buy app on Android and iPhone. Use when the task involves finding an item on Best Buy, filtering or sorting results, or reading a product's title, model, SKU, price, rating, pickup or shipping options. |
| [`booking-com`](./skills/apps/booking-com) | Android, iPhone | Verified 2026-12-08 | Search and compare stays in the Booking.com app on Android and iPhone. Use when the task involves finding a hotel or apartment by destination, dates and guests, sorting or filtering results by price, rating or budget, or reading a property's score, reviews, price and taxes. |
| [`discord`](./skills/apps/discord) | Android, iPhone | Verified 2026-12-08 | Open the Discord app on Android and iPhone and handle its welcome and Log In screens. Use when the task involves Discord servers, channels, messages or direct messages, so the agent knows the app needs the person's account first. |
| [`doordash`](./skills/apps/doordash) | Android, iPhone | Verified 2026-12-08 | Open and browse the DoorDash food delivery app on Android and iPhone. Use when the task involves finding restaurants or stores, reading menus, prices, delivery fees or delivery times, or checking an order, and to handle the sign-in screen DoorDash shows when no one is signed in. |
| [`ebay`](./skills/apps/ebay) | Android, iPhone | Verified 2026-12-08 | Search and compare listings in the eBay app on Android and iPhone. Use when the task involves finding an item, filtering or sorting results, or reading a listing's title, price, shipping cost, delivery estimate, condition or seller. |
| [`etsy`](./skills/apps/etsy) | Android, iPhone | Verified 2026-12-08 | Search and compare listings in the Etsy app on Android and iPhone. Use when the task involves finding a handmade or vintage item on Etsy, filtering results by price, shipping or other options, or reading a listing's title, shop, price, discount or reviews. |
| [`expedia`](./skills/apps/expedia) | Android, iPhone | Verified 2026-12-08 | Search and compare stays in the Expedia app on Android and iPhone. Use when the task involves finding a hotel or home by destination, dates and travelers, sorting or filtering by price, rating or cancellation policy, or reading a listing's price and rating. |
| [`gmail`](./skills/apps/gmail) | Android, iPhone | Verified 2026-12-08 | Read and search email in the Gmail app on Android and iPhone. Use when the task involves finding an email, reading its sender, subject, date or body, checking the inbox or a label, or reading a code or link from a message, and to handle the setup screens Gmail shows when no account is added. |
| [`google-account`](./skills/apps/google-account) | Android | Verified 2026-12-08 | Add or sign in to a Google account on the Android phone (Settings → Accounts → Add account → Google, or any app's "Sign in with Google" / "Continue with Google"). Use when a task needs the user's own Google account signed in on the device or inside an app. |
| [`google-maps`](./skills/apps/google-maps) | Android, iPhone | Verified 2026-12-08 | Search places and read place details in the Google Maps app on Android and iPhone. Use when the task involves finding a place, business or address, reading its rating, review count, category or opening hours, browsing nearby categories, or looking up directions. |
| [`instacart`](./skills/apps/instacart) | Android, iPhone | Verified 2026-12-08 | Open the Instacart app on Android and iPhone and handle its sign-in wall. Use when the task involves Instacart stores, groceries, product prices or delivery orders, so the agent knows the app needs the person's account before it shows anything. |
| [`instagram`](./skills/apps/instagram) | Android, iPhone | Verified 2026-12-08 | Navigate and automate the Instagram app on Android and iPhone. Use when the task involves browsing profiles, liking posts, following accounts, searching users, or viewing stories and reels. |
| [`linkedin`](./skills/apps/linkedin) | Android, iPhone | Verified 2026-12-08 | Open the LinkedIn app on Android and iPhone and handle its sign-in wall. Use when the task involves LinkedIn profiles, jobs, posts, messages or the feed, so the agent knows the app needs the person's account before it shows anything. |
| [`lyft`](./skills/apps/lyft) | Android, iPhone | Verified 2026-12-08 | Open the Lyft app on Android and iPhone and handle its sign-in wall. Use when the task involves Lyft rides, ride prices or pickup times, so the agent knows the app needs the person's account before it shows a map. |
| [`reddit`](./skills/apps/reddit) | Android, iPhone | Verified 2026-12-08 | Open and read the Reddit app on Android and iPhone. Use when the task involves Reddit posts, communities (subreddits), comments, votes or searching Reddit, and to recognize the sign-in wall Reddit shows when no one is signed in. |
| [`settings`](./skills/apps/settings) | Android, iPhone | Verified 2026-12-08 | Navigate the phone's own Settings app on Android and iPhone. Use when the task asks to check or change Wi-Fi, Bluetooth, notifications, battery, storage, display, sound, accessibility or an app's permissions, or to read the phone's model, OS version or software update status. |
| [`slack`](./skills/apps/slack) | Android, iPhone | Verified 2026-12-08 | Open the Slack app on Android and iPhone and handle its intro and workspace sign-in. Use when the task involves reading Slack channels, messages, threads or direct messages, so the agent knows the app needs the person's workspace account first. |
| [`spotify`](./skills/apps/spotify) | Android, iPhone | Verified 2026-12-08 | Open the Spotify music app on Android and iPhone to find and play music and podcasts. Use when the task involves searching for a song, artist, album, playlist or podcast, playing or pausing it, or reading the library, and to handle the start screen Spotify shows when no one is signed in. |
| [`target`](./skills/apps/target) | Android, iPhone | Verified 2026-12-08 | Search and compare products in the Target app on Android and iPhone. Use when the task involves finding an item on Target, filtering or sorting results, or reading a product's title, price, sale price, rating, colors or pickup, delivery and shipping options. |
| [`threads`](./skills/apps/threads) | Android, iPhone | Verified 2026-12-08 | Open and read the Threads app by Instagram on Android and iPhone. Use when the task involves reading threads, replies, likes or reposts, a profile, or searching Threads, and to handle the login screen Threads shows when no one is signed in. |
| [`tiktok`](./skills/apps/tiktok) | Android, iPhone | Verified 2026-12-08 | Browse and read the TikTok app on Android and iPhone. Use when the task involves the For You or Following feed, watching or reading videos, likes, comments, saves, shares, a creator's profile, a sound, or searching TikTok. |
| [`uber`](./skills/apps/uber) | Android, iPhone | Verified 2026-12-08 | Open the Uber ride app on Android and iPhone and check ride options, prices and trips. Use when the task involves looking up a ride price or arrival time, comparing ride types, or reading past trips, and to handle the sign-in screen Uber shows when no one is signed in. |
| [`uber-eats`](./skills/apps/uber-eats) | Android, iPhone | Verified 2026-12-08 | Open the Uber Eats app on Android and iPhone and handle its sign-in wall. Use when the task involves Uber Eats restaurants, menus, groceries or food delivery, so the agent knows the app needs the person's account before it shows anything. |
| [`walmart`](./skills/apps/walmart) | Android, iPhone | Verified 2026-12-08 | Search and compare products in the Walmart app on Android and iPhone. Use when the task involves finding a product, filtering or sorting results, or reading a product's price, rating, review count or delivery options. |
| [`web-browser`](./skills/apps/web-browser) | Android, iPhone | Verified 2026-12-08 | Open websites in a phone web browser such as Safari, Chrome, Brave, Samsung Internet, Firefox, Edge, Opera or DuckDuckGo, on Android or iPhone. Use when the task names a website, web address or URL (such as example.com), or asks to open, visit, go to or browse a site or the web in any browser. |
| [`whatsapp`](./skills/apps/whatsapp) | Android, iPhone | Verified 2026-12-08 | Read chats in the WhatsApp messaging app on Android and iPhone. Use when the task involves finding a chat or contact, reading recent messages, checking a group or status updates, and to handle the welcome screen WhatsApp shows before it is set up. |
| [`x`](./skills/apps/x) | Android, iPhone | Verified 2026-12-08 | Open and read the X (formerly Twitter) app on Android and iPhone. Use when the task involves reading posts, a profile, replies, likes or reposts, searching X, or checking trends, and to handle the sign-in screen X shows when no one is signed in. |
| [`youtube`](./skills/apps/youtube) | Android, iPhone | Verified 2026-12-08 | Search, watch and read video and Shorts details in the YouTube app on Android and iPhone. Use when the task involves finding a video or channel, reading a video's title, views, likes or comments, browsing Shorts, or checking subscriptions. |

## Plugins

The repository root is a plugin for three coding agents. Each plugin installs every skill in `skills/core/` and `skills/apps/` and connects Lusor's MCP server.

| Agent | Manifest |
|---|---|
| Claude Code | [`.claude-plugin/`](./.claude-plugin) |
| Cursor | [`.cursor-plugin/`](./.cursor-plugin) |
| OpenAI Codex | [`.codex-plugin/`](./.codex-plugin) |

In Claude Code:

```text
/plugin marketplace add lusor-ai/skills
/plugin install lusor@lusor-skills
```

## MCP server

The core skills call Lusor's hosted MCP server at `https://mcp.lusor.ai/mcp`. `.mcp.json` and `mcp.json` hold its address. You sign in with your Lusor account the first time an agent uses it. The [setup guide](https://docs.lusor.ai/connect) has the steps for each agent.

## License

MIT. See [LICENSE](LICENSE).

[Website](https://lusor.ai) · [Docs](https://docs.lusor.ai) · [Discord](https://discord.gg/9tET4gQPV4) · [X](https://x.com/lusor_ai)
