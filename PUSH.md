# PUSH.md — how this repo is pushed to GitHub

## The problem

Plain `git push` does NOT work here. The stored GitHub PAT is wired for
`api.github.com` + `uploads.github.com` only (via the dynamic-credentials
surrogate); git-over-HTTPS to `github.com` cannot authenticate with it,
`gh` CLI is not logged in, and the raw token must never be pasted or put
in a URL. So pushes go through the **GitHub Git Data API** instead.

## The procedure (step by step)

Run from the repo root, in order. The script `push-to-github.py` does all
of this; the notes below explain each step so it can be redone by hand.

1. **Create the repo (once):** `POST /user/repos`
   `{"name":"muse-word-craft","private":true,...}` → 201.
   The repo is created EMPTY (no `auto_init`).

2. **Initialize the empty repo.** The Git Data API refuses a completely
   empty repo (409 "Git Repository is empty") for commits/blobs/trees.
   Create one file via the Contents API:
   `PUT /repos/{owner}/{repo}/contents/README.md`
   `{"message":"Initial commit","content":"<base64 of README.md>"}`.
   This creates the first commit on `main`. (README.md is upstream's
   README, which is also in the baseline tree, so the transition is
   seamless.)

3. **Baseline blobs.** Upload every file of the baseline commit
   (`30ff0b7`, 1,409 files) as a blob:
   `POST /repos/{owner}/{repo}/git/blobs`
   `{"content":"<base64>","encoding":"base64"}`.
   Blob SHAs are content-addressed, so the returned SHA MUST equal the
   local git blob SHA — the script verifies each one. Upload in parallel
   (8 workers); ~1,409 calls.

4. **Baseline trees, bottom-up.** Create one tree object per directory
   (`POST /repos/{owner}/{repo}/git/trees`), deepest directories first,
   each entry `{path, mode, type, sha}` taken from the local git tree.
   Then create the root tree explicitly (it is not listed by
   `git ls-tree -r -t`). Verify every tree SHA equals the local one.
   Do NOT reuse the upstream tree SHA directly — a tree SHA from another
   repo does not exist in this repo's object database (GitHub answers
   422 "Tree SHA does not exist"). The source-import API
   (`POST /repos/{owner}/{repo}/imports`) is also unavailable here
   (404 — deprecated/removed).

5. **Baseline commit.** `POST /repos/{owner}/{repo}/git/commits`
   `{"message":"Initial import from upstream WordCraft 8d75a12b...",
   "tree":"<root tree SHA>","parents":[]}`. Then force `main` onto it:
   `PATCH /repos/{owner}/{repo}/git/refs/heads/main`
   `{"sha":"<baseline SHA>","force":true}`. The "Initial commit" README
   commit becomes orphaned and invisible.

6. **Each later commit, in order.** For each local commit after the
   baseline: upload only its changed files as blobs, create a tree with
   `base_tree` = the parent tree, create the commit with the same
   message and `parents: [<previous GitHub commit>]`, then
   `PATCH /git/refs/heads/main` to the new commit. Verify each step.

7. **Verify.** `GET /repos/{owner}/{repo}/commits` — the main history
   must show exactly the local commits, in order, with the same
   messages. `GET /repos/{owner}/{repo}/git/ref/heads/main` shows the
   current HEAD.

## Rules

- Push to `main` directly, step by step, commit by commit (user order).
- Never skip a commit silently; report exactly what landed and what did
  not.
- Never push the font-fix coordinator's uncommitted changes or the
  untracked `fixes-round1/` / `smoke-test/` directories — only committed
  work.
- The script refuses to run if `main` no longer points at the
  "Initial commit" README (safety against double-pushing).
- Log every GitHub write in `~/workspace/github-ops/LOG.md`
  (the helper `gh-pat.py` does this automatically for its own calls).
