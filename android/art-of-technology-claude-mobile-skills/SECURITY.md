# Security

## What the attack surface here actually is

This repository ships no application, no service, and no dependency you install into a build. It is
markdown plus one POSIX `sh` script. There is no server to compromise and nothing that processes
untrusted input at runtime.

The real risk is different, and worth stating plainly: **these skills tell people and agents how to
handle release credentials** — upload keystores, `.p8` App Store Connect keys, distribution
certificates and private keys, Google Play service-account JSON. Guidance that is wrong in the
direction of *exposure* is a security vulnerability in this repository, even though no code executed.

Report any of the following:

- **Guidance that would leak a credential.** A command that writes a secret to a log or to stdout, a
  step that puts a key somewhere world-readable, an example that commits signing material, a CI recipe
  that echoes a secret into build output or bakes it into an artifact.
- **`bin/mobile-release-doctor` printing a credential's contents.** By design it reports *presence*
  and the *names* of CI secrets, never a value. If any code path prints key material, a keystore
  password, or the body of a `.p8` or service-account JSON, that is a bug — please report it rather
  than opening a PR that changes it silently.
- **A `.gitignore` gap.** The ignore list is a backstop against a credential filename these skills
  tell people to create. If a filename we instruct someone to create is not covered, say so.
- **Guidance that weakens verification.** Anything that would have a reader skip signature
  verification, disable App Transport Security, turn off certificate validation, or upload an
  unverified artifact.

## How to report

Open a [private security advisory](https://github.com/Art-of-Technology/claude-mobile-skills/security/advisories/new)
— that keeps it out of public view until it is fixed. If advisories are unavailable to you, open a
normal issue **without** including any real credential, key, password, or account identifier in it. A
redacted description is always enough; we do not need your key to reproduce a documentation problem.

Please include which skill and which line, and what a reader following it would end up exposing.

## Out of scope

- **The third-party skills on [the companion list](docs/companion-skills.md).** We do not host, vendor,
  fork, or audit any of them — each is fetched from its author's own repository at install time, and an
  upstream change lands in your environment the next time you install or update. Report issues in
  those to their authors. Enabling any third-party agent skill means trusting its author with whatever
  your agent can reach; that trust decision is yours, and it is why the companion page says to read a
  skill before you enable it.
- **Vulnerabilities in Apple's, Google's, or fastlane's tooling.** Report those upstream. If our
  guidance tells you to use an affected tool in an unsafe way, that part *is* in scope.
- **A store rule that changed.** Not a security issue — that is a
  [stale-claim report](https://github.com/Art-of-Technology/claude-mobile-skills/issues/new/choose),
  and a welcome one.

## Supported versions

The `main` branch is the only supported version. Fixes land there; there are no maintenance branches
and no backports.
