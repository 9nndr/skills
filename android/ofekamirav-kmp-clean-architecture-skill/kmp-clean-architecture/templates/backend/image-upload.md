# Signed CDN Image Upload Template (Cloudinary-style)

Direct-to-CDN uploads with server-issued signatures. Image bytes never pass through your backend; the CDN secret never touches the client.

```
client ──(1) callable: getUploadSignature──> Functions (defineSecret CDN_SECRET)
client <──── {signature, timestamp, apiKey, cloudName, folder, expiresAtMs} ────
client ──(2) Ktor multipart POST bytes + signature──> CDN upload endpoint
client <──────────── {secure_url, public_id} ─────────────
client ──(3) stores secureUrl (+publicId) in the domain model / Firestore──>
delete: client ──callable: deleteCdnAsset──> Functions (protected-asset guard, secret-side destroy)
```

## Server — signature callable

```ts
export const getUploadSignature = onCall(
  { secrets: [CDN_SECRET, CDN_KEY, CDN_NAME, CDN_UPLOAD_PRESET] },
  async (request) => {
    if (!request.auth) throw new HttpsError("unauthenticated", "Must be signed in");

    // Folder allow-list — client cannot write outside these
    const allowed = new Set(["<entities>", "profiles", "reports"]);
    const folder = allowed.has(request.data?.folder) ? request.data.folder : "<entities>";

    const validForSeconds = 10 * 60;                    // short-lived; client may cache until expiresAtMs
    const timestamp = Math.floor(Date.now() / 1000);

    // Sign ONLY what the client must send to the CDN — minimal + deterministic
    const paramsToSign = { timestamp, folder, upload_preset: CDN_UPLOAD_PRESET.value() };
    const signature = cdn.utils.api_sign_request(paramsToSign, CDN_SECRET.value());

    return {
      signature, timestamp, validForSeconds,
      expiresAtMs: (timestamp + validForSeconds) * 1000,
      apiKey: CDN_KEY.value(),      // public identifier — safe to return
      cloudName: CDN_NAME.value(),  // safe to return
      folder,
      uploadPreset: CDN_UPLOAD_PRESET.value(),
      // NEVER return CDN_SECRET — server-only.
    };
  }
);
```

## Server — delete callable with protected-asset guard

```ts
// cdnProtection.ts — single source of truth for shared assets that must never be deleted
const PROTECTED_PREFIXES = ["<entity>_default"];
export function isProtectedAsset(publicId: string): boolean {
  if (publicId.startsWith("defaults/")) return true;
  const base = publicId.split("/").pop() ?? "";
  // CDN appends hash suffixes on upload (x_default -> x_default_agp8dr): prefix-match, not exact.
  return PROTECTED_PREFIXES.some((p) => base.startsWith(p));
}

export const deleteCdnAsset = onCall({ secrets: [CDN_SECRET, CDN_KEY, CDN_NAME] }, async (request) => {
  if (!request.auth) throw new HttpsError("unauthenticated", "Must be signed in");
  const publicId = normalizePublicId(request.data?.publicId ?? extractPublicIdFromUrl(request.data?.url));
  if (isProtectedAsset(publicId)) return { ok: true, result: "protected" };
  const result = await cdn.uploader.destroy(publicId, { invalidate: true });
  if (result.result !== "ok" && result.result !== "not found")
    throw new HttpsError("internal", `CDN delete failed: ${result.result}`);
  return { ok: true, result: result.result };
});
```

Normalize defensively: accept full URL or bare publicId, strip version segment (`v123456`), querystring, extension, leading slashes; throw `invalid-argument` on garbage.

## Client — signature via callable, upload via Ktor multipart

```kotlin
// data/remote/api/CdnApi.kt
class CdnApi(
    private val functions: FirebaseFunctions,
    private val client: HttpClient,
) {
    suspend fun getSignature(folder: String): Result<UploadSignatureDto, Error> = try {
        val dto = functions.httpsCallable("getUploadSignature")
            .invoke(mapOf("folder" to folder))
            .data<UploadSignatureDto>()
        Result.Success(dto)
    } catch (e: CancellationException) { throw e }
    catch (t: Throwable) { Result.Failure(ApiError(ErrorParser.parse(t).rawMessage ?: "Signature failed")) }

    suspend fun uploadImage(bytes: ByteArray, sig: UploadSignatureDto): Result<UploadedImage, Error> = try {
        val response: CdnUploadResponseDto = client.submitFormWithBinaryData(
            url = "https://api.cdn.example/v1_1/${sig.cloudName}/image/upload",
            formData = formData {
                append("file", bytes, Headers.build {
                    append(HttpHeaders.ContentType, "image/jpeg")
                    append(HttpHeaders.ContentDisposition, "filename=upload.jpg")
                })
                append("api_key", sig.apiKey)
                append("timestamp", sig.timestamp.toString())
                append("signature", sig.signature)
                append("folder", sig.folder)
                append("upload_preset", sig.uploadPreset)
            }
        ).body()
        Result.Success(UploadedImage(secureUrl = response.secureUrl, publicId = response.publicId))
    } catch (e: CancellationException) { throw e }
    catch (t: Throwable) { Result.Failure(ApiError(ErrorParser.parse(t).rawMessage ?: "Upload failed")) }

    suspend fun deleteImage(publicId: String?, url: String): Result<Unit, Error> = try {
        functions.httpsCallable("deleteCdnAsset").invoke(mapOf("publicId" to publicId, "url" to url))
        Result.Success(Unit)
    } catch (e: CancellationException) { throw e }
    catch (t: Throwable) { Result.Failure(ApiError(ErrorParser.parse(t).rawMessage ?: "Delete failed")) }
}
```

Domain models store only `secureUrl` (and optionally `publicId` for later deletion) — never CDN credentials or signatures.

## Rules

1. **CDN secret exists only server-side** (`defineSecret`). `apiKey`/`cloudName`/`uploadPreset` are public identifiers — fine in BuildKonfig or in the signature response.
2. **Signatures are short-lived.** Return `expiresAtMs`; client may cache the signature until then and refresh proactively.
3. **Folder allow-list server-side** — never sign a client-chosen arbitrary folder.
4. **Delete only via callable.** The guard file is the single source of truth for protected shared assets; both per-item delete and account-deletion cascade must call it.
5. Upload bytes go client → CDN directly; keep Functions out of the byte path (cost + 10MB callable payload limit).
