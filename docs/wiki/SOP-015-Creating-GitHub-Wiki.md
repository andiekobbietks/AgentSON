# W-015: Publishing the AgentSON GitHub Wiki

**Status:** Maintained wiki publishing procedure  
**Source of truth:** `docs/wiki/` in the main AgentSON repository  
**Published destination:** `https://github.com/andiekobbietks/AgentSON/wiki`

## Purpose

Publish reviewed Markdown pages from the main repository to the separate GitHub Wiki repository without confusing the two Git histories or accidentally committing wiki content to the main repository.

## Required controls

- Make and review wiki edits in a branch of the main AgentSON repository first.
- Do not publish unreviewed working-tree files.
- Do not place access tokens in remote URLs, shell history, scripts, documentation or chat.
- Use an approved Git credential manager, GitHub CLI authentication or SSH. Never print credentials.
- Publish only after the source change has been approved and merged.

## Publishing procedure

1. Confirm the approved source commit on the main repository's default branch.
2. Clone the wiki repository into a separate directory:

   ```bash
   git clone https://github.com/andiekobbietks/AgentSON.wiki.git agentson-wiki-publish
   cd agentson-wiki-publish
   ```

3. Confirm the wiki repository's configured default branch:

   ```bash
   git remote -v
   git status --short --branch
   git branch --show-current
   git remote show origin
   ```

4. Copy only the approved Markdown files from the main repository's `docs/wiki/` directory into the wiki clone. Preserve expected wiki page names, including `Home.md` where applicable.
5. Review the wiki clone before staging:

   ```bash
   git status --short
   git diff --check
   git diff --stat
   git diff
   ```

6. Confirm that no secrets, customer sessions, private Platform details or unrelated files are included.
7. Commit and push from inside the wiki clone, using the configured credential manager:

   ```bash
   git add -- '*.md'
   git diff --cached --check
   git diff --cached
   git commit -m "Publish reviewed AgentSON wiki updates"
   git push origin HEAD
   ```

8. Open the hosted wiki and verify the updated pages and internal links. Record the published commit and verification result in the main repository's change record.

## Recovery

If the push is rejected, do not force-push. Fetch and inspect remote changes, reconcile them with the approved source, rerun the checks, and push a normal commit. If the wrong files were staged, unstage them and inspect the working tree before proceeding.

## Boundary

The wiki is a published documentation mirror. The main repository remains the authoritative source. This procedure does not authorise direct edits to the main repository's default branch or publication of private Platform documentation.
