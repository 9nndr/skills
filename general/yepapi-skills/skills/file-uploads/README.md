# File Uploads Skill

> Upload files directly to S3/R2/Supabase without proxying through your server.

## Install

```bash
npx skills add YepAPI/skills --skill file-uploads
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to implement secure, scalable file uploads using presigned URLs for direct-to-storage uploads. It covers multipart chunking for large files, client-side and server-side validation with magic byte checking, image optimization on upload (resize, WebP conversion, EXIF stripping), upload progress tracking, and storage integration with S3, Cloudflare R2, and Supabase Storage.

## Key Features

- **Presigned URL Uploads** — generates short-lived, signed URLs so browsers upload files directly to cloud storage without proxying through your server, reducing bandwidth costs and server load
- **Multipart for Large Files** — automatically chunks files larger than 5MB into parts and uploads them in parallel, enabling reliable uploads of large videos, datasets, and archives
- **Dual-Layer Validation** — validates file type and size on the client for instant feedback, then validates again on the server with magic byte checks (not just file extensions) to prevent malicious uploads
- **Image Optimization** — resizes images to a max of 2048px, converts to WebP, and strips EXIF metadata on upload so your storage is not filled with unoptimized 12MB photos from phone cameras
- **Upload Progress Tracking** — uses `XMLHttpRequest` or `fetch` with `ReadableStream` to show real-time progress bars so users know their upload is working, not stuck

## Use Cases

- Adding profile picture uploads with preview, crop, and instant feedback on file size limits
- Building a document upload flow for contracts or invoices with type validation and virus scanning
- Implementing bulk file imports where users upload CSV or Excel files for batch processing
- Creating a media gallery where users upload photos and videos with drag-and-drop and progress bars

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
