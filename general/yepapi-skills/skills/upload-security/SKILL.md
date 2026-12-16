---
name: upload-security
description: "Upload security — magic byte validation, size limits, safe storage, random filenames."
homepage: https://yepapi.com/skills/upload-security
metadata:
  tags: [security, uploads, files, validation]
---

# Upload Security

## Rules

- Validate file type by magic bytes (file signature), not just the extension or Content-Type header
- Enforce file size limits server-side: images (5MB), documents (10MB), general (1MB default)
- Generate random filenames with `crypto.randomUUID()` — never use the original filename
- Store uploads outside the webroot or in object storage (S3, R2) — never in `/public`
- Never execute or interpret uploaded files — treat all uploads as untrusted binary data
- Validate image dimensions to prevent pixel flood attacks (e.g., max 10000x10000)
- Scan uploads for malware in production with ClamAV or a cloud-based scanner

```ts
// Magic byte validation
const FILE_SIGNATURES: Record<string, Buffer[]> = {
  "image/jpeg": [Buffer.from([0xff, 0xd8, 0xff])],
  "image/png": [Buffer.from([0x89, 0x50, 0x4e, 0x47])],
  "image/gif": [Buffer.from([0x47, 0x49, 0x46, 0x38])],
  "application/pdf": [Buffer.from([0x25, 0x50, 0x44, 0x46])],
};

function validateFileType(buffer: Buffer, expectedType: string): boolean {
  const signatures = FILE_SIGNATURES[expectedType];
  if (!signatures) return false;
  return signatures.some((sig) => buffer.subarray(0, sig.length).equals(sig));
}
```

```ts
// Secure upload handler
import { randomUUID } from "node:crypto";

async function handleUpload(file: File) {
  const buffer = Buffer.from(await file.arrayBuffer());
  if (buffer.length > 5 * 1024 * 1024) throw new Error("File too large");
  if (!validateFileType(buffer, file.type)) throw new Error("Invalid file type");

  const ext = file.type.split("/")[1]; // derive from validated type, not filename
  const safeName = `${randomUUID()}.${ext}`;
  await uploadToS3(safeName, buffer);
  return safeName;
}
```

## Avoid

- Trusting the file extension — `malware.exe` renamed to `profile.jpg` bypasses extension checks
- Trusting the `Content-Type` header — clients set this to anything they want
- Storing uploads in a publicly served directory — uploaded HTML/SVG files execute as web pages
- Using the original filename — path traversal (`../../../etc/passwd`) and name collisions
- No file size limits — a 10GB upload crashes your server or fills your disk
