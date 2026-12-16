# Security Audit Prompt for .NET 4.8

Perform a security audit on this .NET 4.8 application:

1. **Transport**: Audit OS TLS policy, explicit protocol pins, Schannel, actual target/endpoint and conditional TLS 1.3 support. Prefer OS defaults where applicable.
2. **Authentication**: ASP.NET Identity 2 / Windows Auth / JWT — which is used? Configured correctly?
3. **Authorization**: [Authorize] attributes present? Role checks in code?
4. **Input Validation**: All inputs validated? Regex whitelist where appropriate?
5. **SQL Injection**: 100% parameterized queries? No string concatenation?
6. **XSS**: Razor auto-encoding? @Html.Raw() usage reviewed?
7. **CSRF**: Appropriate anti-CSRF controls for cookie-authenticated state-changing requests?
8. **Secrets**: web.config encrypted? DPAPI used? No hardcoded passwords?
9. **File Uploads**: Extension + MIME + magic bytes + size validation?
10. **OWASP Top 10**: Address each item for .NET 4.8 specifically.

Output findings with [CRITICAL], [HIGH], [MEDIUM], [LOW] severity.
Include only verified CVEs/advisories with affected version and authoritative URL; report unverified findings as such.
