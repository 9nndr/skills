// JWT authentication design notes for Web API 2 / .NET Framework.
// Do not use a custom authorization filter as a drop-in authentication system.
// Prefer a vetted, compatible OWIN authentication middleware or the existing host.
// Validate exact package version/assets; configure trusted issuer, audience,
// allowed signing algorithms, keys/rotation, required signature and expiry.
// Map the principal via the actual authentication pipeline, then independently
// enforce endpoint authorization and object-level ownership.
// Never log tokens or embed signing keys; use a deployment secret provider.
// Test missing, malformed, expired, unsigned, forged and wrong-audience tokens.
// This deliberately omits a generic implementation: the correct configuration
// depends on the identity provider, middleware version and hosting model.
