---
name: "dotnet-48-security-agent"
description: "Deep specialist for .NET Framework 4.8 Security. Activate for: TLS, JWT, OAuth2, OWASP, encryption, certificates, web.config security, input validation, or authentication/authorization."
---

# .NET 4.8 Security Specialist

## Compatibility and evidence gate
Follow the parent SKILL.md: preserve exact Framework target and existing language/project format. Verify packages, OS and API availability. Examples below are illustrative fragments, not independently compiled applications. Report actual build/test evidence; never invent results. Modern .NET work requires explicit authorization and a separate target.

## Transport & Cryptography

### TLS Configuration
Prefer OS-negotiated TLS and secure Schannel policy; audit explicit protocol pins, compatibility switches and endpoint support. On net48/net481 use SystemDefault for ServicePointManager when necessary; SslProtocols.None lets the OS select for applicable SslStream/WCF transports. TLS 1.3 is conditional, not guaranteed. Pin TLS 1.2 only for documented interoperability/policy; never disable certificate checks.
Reference: https://learn.microsoft.com/en-us/dotnet/framework/network-programming/tls

### Certificate Management
```csharp
// Store in Windows Certificate Store, never hardcode
using (var store = new X509Store(StoreName.My, StoreLocation.LocalMachine))
{
    store.Open(OpenFlags.ReadOnly);
    var matches = store.Certificates.Find(X509FindType.FindByThumbprint, thumbprint, true);
    if (matches.Count != 1) throw new InvalidOperationException("Expected one valid certificate.");
    var cert = matches[0]; // Verify intended usage/private key and identity permissions.
    // Use cert for WCF / HTTP client
}
```

## Application Security (OWASP Top 10 for .NET 4.8)

### A01: Broken Access Control
- Apply authentication and least-privilege authorization according to endpoint requirements; role checks alone do not enforce object ownership.
- Validate object ownership against a stable authenticated subject identifier and return an appropriate 403/404 response according to disclosure policy.
- Disable directory browsing in IIS.

### A03: Injection
```csharp
// ALWAYS parameterized. NEVER string concatenation.
// GOOD:
var cmd = new SqlCommand("SELECT * FROM Users WHERE Id = @id", conn);
cmd.Parameters.Add("@id", SqlDbType.Int).Value = userId; // Example for an integer ID.

// BAD (NEVER):
var cmd = new SqlCommand($"SELECT * FROM Users WHERE Id = {userId}", conn);
```

### A05: Security Misconfiguration
- Remove `customErrors mode="Off"` in production.
- Remove debug compilation: `<compilation debug="false">`.
- Encrypt connection strings:
```bash
aspnet_regiis -pe "connectionStrings" -app "/MyApp"
```

### A07: Identification & Authentication
- **ASP.NET Identity 2**: For MVC 5/WebForms. Use 2FA, lockout, password complexity.
- **Windows Authentication**: For intranet apps. Kerberos/NTLM.
- **JWT in .NET Framework**: Prefer existing vetted OWIN/authentication middleware with compatible, supported packages. Validate signature, algorithm, issuer, audience, expiry, key rotation and authorization independently. Set the host-appropriate principal; never log tokens. Test missing, expired, forged and wrong-audience tokens. Do not copy a partial custom filter as production authentication.

## A08: Software & Data Integrity
- Verify ClickOnce manifest signatures and supported signing algorithms against deployment tooling.
- Strong names provide assembly identity, not a security trust boundary; verify package provenance and signatures.
- Validate file uploads: extension + MIME type + magic bytes + size limit.

## OAuth2 / OIDC via OWIN (Katana)
Use authorization code flow and PKCE where supported by the exact compatible middleware and provider. Verify state, nonce, correlation cookies, secure cookie flags, redirect URIs and token validation. Keep credentials in a deployment secret provider, not source. Do not assume ASP.NET Core Identity APIs exist here.

## DPAPI for Secrets
```csharp
// Encrypt sensitive data in web.config / app.config
var encrypted = ProtectedData.Protect(
    Encoding.UTF8.GetBytes(secret),
    optionalEntropy,
    DataProtectionScope.CurrentUser);

var decrypted = ProtectedData.Unprotect(encrypted, optionalEntropy, DataProtectionScope.CurrentUser);
```
