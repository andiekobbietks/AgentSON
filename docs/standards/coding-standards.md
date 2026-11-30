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

**Why:** Vendor lock-in is the enemy of portability. The whole point of AgentSON is that it works everywhere.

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

## Bug Response Procedure

**Finding a bug is not the same as fixing a bug. Do both, in this order, every time.**

1. **Prove it's real before saying it's real.** Reproduce it — run the failing case, don't just read the code and infer. A claim like "this looks like it could crash" is not a bug report until you've actually crashed it.
2. **Check if it's pre-existing.** `git stash` (or check `master` directly) and rerun. Matters for how it gets reported and whether it's something to just fix quietly or flag as a regression.
3. **Decide scope before touching code.** Is this a mechanical one-line fix, or does it reveal a design question (a missing spec field, a missing core command, a litmus-test violation)? Fix the former. Flag the latter and stop — don't unilaterally decide a spec change or scope call belongs to you.
4. **Fix it, then re-run the exact reproduction that found it.** "The code looks right now" is not verification. The same failing case from step 1 must now pass.
5. **Write or extend a real test**, using real data where available. If only synthetic data is available, say so explicitly rather than implying it's been verified against something real.
6. **Run pyrefly** on every file touched.
7. **State exactly what was tested vs. assumed.** No "should work now."
8. **CHANGELOG entry** naming the root cause, not just "fixed bug."
9. **Branch → PR.** Never push a fix directly to `master`, no matter how small.

**Rule:** If you can't point to the command that reproduced the bug and the command that proved the fix, you haven't finished — you've guessed.

**Why:** A bug "fixed" without reproduction is a bug hidden, not solved. This is the same discipline as "Test Against Real Data," applied to the moment a problem is found rather than only to the moment new code is written.

---

## Safe Test Fixtures

**Public tests and examples must use synthetic data.**

Real-world inputs can be used for private development where authorised, but must not be committed or copied into public issues, pull requests, logs or documentation. Sanitisation must account for indirect identifiers and confidential content, not just usernames and obvious secrets.

**Rule:** Each reader should have synthetic fixtures covering representative valid inputs, malformed inputs, missing fields and known source-specific edge cases. Keep any real-world validation data private and access-controlled.

**Why:** Reproducibility matters, but it does not justify publishing personal or confidential session data.

---

---

## Honest Labels

**If something is experimental, say so. If something is planned, say so.**

No feature should be presented as complete when it's not. Status badges exist for a reason.

**Rule:** Use `Done`, `Planned`, `Experimental`, or `Broken` on every feature card.

**Why:** Users make decisions based on what you tell them. Lying about readiness wastes their time.

---

## Commit Messages

**Write commits for humans, not machines.**

Format: `type(scope): description`

Types:
- `feat` — new feature
- `fix` — bug fix
- `docs` — documentation only
- `refactor` — code change that neither fixes a bug nor adds a feature
- `test` — adding tests
- `chore` — maintenance

**Rule:** The commit message should explain *why*, not just *what*.

**Example:**
```
feat(readers): chrome-devtools reader - parse MD exports to AgentSON

Closes a real gap in readers/: chrome-devtools was in the tool.name
enum but had no corresponding readers/chrome_devtools.py.
```

Not:
```
add chrome devtools reader
```

---

*These standards are not suggestions. They are the price of entry.*
