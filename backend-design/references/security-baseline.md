# Security baseline reference

Security is a property of the design, not a phase at the end. Map every control to a design element; unclaimed threats get written down. Reference frameworks: **OWASP Top 10** (awareness), **OWASP ASVS** (verifiable requirements), **OWASP API Security Top 10** - re-check the current versions when planning; never quote versions from memory.

## Design-stage controls checklist

### Identity and access
- [ ] Authn method chosen by architecture (sessions, tokens, OIDC) - not defaulted; password hashing with a modern algorithm (Argon2/bcrypt/scrypt class - verify current guidance); never roll your own crypto.
- [ ] Session/token lifecycle: expiry, rotation, revocation on logout and password change; re-auth for sensitive actions.
- [ ] Authz matrix written: resource x action x role, including **object-level** (ownership) and **tenant isolation** on every `/{id}` route.
- [ ] No authorization in the client only - hidden buttons and route guards are UX, not security.
- [ ] Recovery flows do not enumerate accounts; reset tokens are random, single-use, short-lived, and never leak via timing or messages.

### Input and output
- [ ] Validation pipeline on every entry point: parse -> validate -> normalize -> authorize -> process; unknown fields rejected where required.
- [ ] Injection impossible by construction: parameterized queries / safe ORM; no shell, template or LDAP string building; output encoding for the context (HTML/URL/JS/CSS).
- [ ] Rich text: sanitized with an audited sanitizer if the product allows HTML; raw HTML from users is a defect.
- [ ] File uploads: size/type limits, content sniffing (not extension/MIME trust), safe generated names, stored outside the web root or with non-executable policy, authz on upload AND download, path-traversal impossible.
- [ ] Server-side fetches to user-supplied URLs: SSRF protection (scheme allowlist, resolve-then-connect, block link-local/metadata ranges, egress policy where available).
- [ ] Error responses safe: no stack traces, SQL, paths, env, versions, internal hostnames; 500s generic to clients, detailed only in logs.

### Configuration and transport
- [ ] Secrets only in env/secret manager; validated at startup without printing values; never in code, images, logs, URLs or the frontend bundle.
- [ ] HTTPS everywhere; HSTS; secure cookie attributes; TLS validation never disabled.
- [ ] CORS: explicit allowed origins; never wildcard origin with credentials.
- [ ] Security headers per platform norms (CSP suited to the app, frame protections, content-type sniffing off, referrer policy) - verify current recommendations.
- [ ] Debug mode off, verbose errors off, default credentials absent in every environment including staging.

### Data
- [ ] Least data: only what the flow needs; PII minimized, masked outside production, retention and deletion defined.
- [ ] Sensitive fields (passwords, tokens, keys, government IDs) never logged; log redaction defined.
- [ ] Encryption in transit (above) and at rest where the platform or threat model requires it; key management stated (who rotates, where keys live).
- [ ] Rate limits on auth, reset, export, upload and expensive endpoints; brute-force protection obvious.

### Supply chain and operations
- [ ] Dependencies: official sources, pinned/lockfile, minimal set, checked for known vulnerabilities at design and release time (use current official tooling); no abandoned or typosquat-looking packages.
- [ ] Structured audit-relevant logging with correlation IDs for security events (logins, permission denials, admin actions) - without secrets or sensitive payloads.
- [ ] Incident facts known in advance: how a leaked secret is rotated, how an account is disabled, how to restore from backup (tested).

## Threat notes per design element

For each flow from `system-design`, write one line: threat -> control -> what an attacker sees. Unmitigated threats are either accepted in writing by the user or the design changes. Under `agent-lifecycle`, security-critical findings are P0/P1 and never downgraded because the feature works.

## Verification (design-time)

- [ ] Every checklist line has an owner in the design (which module/endpoint enforces it) or is explicitly N/A with a reason.
- [ ] Authz matrix complete; object-level checks listed per identifier route.
- [ ] Threat notes written for every core flow.
- [ ] Secrets/env contract complete (name, required, public/private, source, purpose).
- [ ] Research ledger records the OWASP/doc versions actually checked (or BLOCKED if offline).
- [ ] Decisions and rejected alternatives recorded in `.dev/worklog.md`.
