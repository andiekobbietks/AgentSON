# Coding Standards

Engineering rules for contributors.

---

## No PII in Repo

**Never commit personal file paths, names, host identifiers or private project locations.**

Use neutral examples such as `~/workspace/example` or `/home/example-user/project`. Do not include an actual username, home-directory layout, host name or private project path.

**Rule:** Scan staged changes and generated fixtures for personal paths, identifiers and secrets before committing. If sensitive data has already been published, revoke exposed credentials, assess the scope and follow the repository's security-incident process. History rewriting may be necessary, but coordinate it because it invalidates existing clones and references.

**Why:** Public repositories are copied, indexed and retained by third parties. Minimise identifying and security-sensitive information before publication.

---

## No Telemetry

**No phone-home, no analytics, no tracking.**

Not even "anonymous usage statistics." Not even "error reporting." If the user didn't explicitly opt in, don't send data anywhere.

**Rule:** No `requests.post`, no `fetch()` to external URLs, no beacon scripts, no tracking pixels.

**Why:** The user owns their data. That includes metadata about how they use the tool.

---

## Vendor Neutral

**Never depend on one company's API or format.**

If an external provider becomes unavailable, the core format and local files should remain usable.

**Rule:** Every external service is optional. Every core feature works offline.

**Why:** Vendor lock-in is the enemy of portability.

---

## Portable Records

**A record should be independently understandable and exchangeable.**

Use the documented schema and stream conventions. Avoid hidden dependencies on a particular database, service or runtime.

**Rule:** Preserve the information needed to interpret a record, including provenance and relevant metadata. Document when a conversion requires sidecar data or loses information.

**Why:** Portability depends on explicit structure and semantics, not a particular storage layout.

---

---

## Minimal Dependencies

**If you can do it in 20 lines, don't import a library.**

Every dependency is a liability. It can be abandoned, hacked, or become incompatible. If the standard library does the job, use it.

**Rule:** Check if `json`, `sqlite3`, `pathlib`, `hashlib`, `re`, `datetime` can solve the problem before reaching for `pip install`.

**Why:** Dependencies are trust. Every `pip install` is trusting a stranger with your code.

---

## Safe Test Fixtures

**Public tests and examples must use synthetic data.**

Real-world inputs can be used for private development where authorised, but must not be committed or copied into public issues, pull requests, logs or documentation. Sanitisation must account for indirect identifiers and confidential content, not just usernames and obvious secrets.

**Rule:** Each reader should have synthetic fixtures covering representative valid inputs, malformed inputs, missing fields and known source-specific edge cases. Keep any real-world validation data private and access-controlled.

**Why:** Reproducibility matters, but it does not justify publishing personal or confidential session data.

---

---

## Honest Labels

**Never claim something works if it doesn't. Never claim something is tested if it isn't.**

If a reader is "planned," say "planned." If it's "working but untested," say that. If it's "experimental," say that.

**Rule:** Status labels must match reality. No aspirational labels.

**Why:** Trust is earned by being honest about what works and what doesn't.

---

## Python Style

- Follow PEP 8
- Type hints on all public functions
- Docstrings on all public functions
- No `*` imports
- f-strings over `.format()`

## Commit Messages

Format: `type(scope): description`

```
feat(readers): add Claude Code JSONL session reader
fix(adr): correct Cursor valuation reasoning
docs: update landing page with v1.1 trajectory
```

Types: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`
