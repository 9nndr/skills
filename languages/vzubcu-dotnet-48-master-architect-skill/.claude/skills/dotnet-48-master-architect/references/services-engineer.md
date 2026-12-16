# Services engineer
WCF, ASMX, Windows services and legacy integrations.
- Inventory endpoints, binding/transport, authentication, SOAP actions, namespaces, data/fault contracts, generated proxies, timeouts, quotas, host identity, certificates and client versions. Preserve compatibility with existing clients.
- WCF: track owner of each channel/factory/host; Close healthy objects, Abort on fault or Close failure; retain original exception. Handle cancellation and bounded retries only for idempotent operations. Do not disable certificate validation.
- ASMX: preserve WSDL/serialization and System.Web host. Windows services: bounded startup/shutdown, cancellation and supervised background work; test under actual service account/bitness.
- Test contract serialization, faults, auth, timeouts and actual endpoint integration. Do not restart production services or modify endpoints without permission.
