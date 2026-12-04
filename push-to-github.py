#!/usr/bin/env python3
"""Push the local WordCraft-Word-Fidelity-Arabic work to GitHub repo
eltaieb-eltalib/muse-word-craft (main) via the GitHub Git Data API.

Why not plain `git push`: the stored PAT is wired for api.github.com only,
not git-over-HTTPS, and the raw token must never be handled. This script uses
the same dynamic-credentials surrogate as gh-pat.py.

Why not reuse the upstream tree SHA directly: a tree/blob SHA from another
repo does not exist in this repo's object database (GitHub answers 422
"Tree SHA does not exist"). So the baseline is rebuilt here object by
object — blobs in parallel, trees bottom-up — from the local git objects.
Git object SHAs are content-addressed, so the rebuilt root tree MUST equal
the local baseline tree SHA; the script verifies every object.

RESUMABLE: the script reads main's current HEAD commit message, finds it
in the ordered local commit list, and resumes from the NEXT commit. A host
VM replacement can kill this script mid-push (and wipes /tmp); re-running
it picks up where main actually is. It refuses only if main's HEAD message
matches nothing it knows (unknown state).

Steps:
  1. (first run) Upload the 1,409 baseline blobs (parallel, 8 workers).
  2. (first run) Create the baseline trees bottom-up; verify root tree.
  3. (first run) Create the baseline commit (no parents); force main
     onto it. (main starts at the "Initial commit" README created to
     initialize the empty repo; that commit becomes orphaned.)
  4. Recreate each local commit after the baseline, in order, from its
     changed files only (blobs parallel per commit), updating main after
     each.
Usage: python3 push-to-github.py   (safe to re-run; it resumes from main)
"""
import base64
import concurrent.futures
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request

OWNER = "eltaieb-eltalib"
REPO = "muse-word-craft"
BASE = "https://api.github.com"
BASELINE_LOCAL = "30ff0b7"
BASELINE_MSG = ("Initial import from upstream WordCraft "
                "8d75a12b482092a9188022e9b956f9fad6f71404")
REPO_DIR = "/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic"
WORKERS = 8


def api(method, path, data=None, retries=3):
    """One GitHub API call, with retries on transient network failures
    (the egress proxy occasionally drops the connection mid-request).
    A retry is safe: blob/tree/commit creation is idempotent by content,
    and ref updates are only done after the objects exist."""
    url = BASE + path
    body = json.dumps(data).encode() if data is not None else None
    last_exc = None
    for attempt in range(retries):
        req = urllib.request.Request(url, data=body, method=method)
        req.add_header("Content-Type", "application/json")
        req.add_header("Accept", "application/vnd.github+json")
        add_surrogate_to_request(req, "custom.github-pat",
                                 allowed_hosts=["api.github.com"])
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            # HTTP errors are real answers (409/422/404) — do not retry.
            print(f"ERROR {method} {path}: {e.code} "
                  f"{e.read().decode()[:400]}", flush=True)
            raise
        except Exception as e:  # network-level: retry
            last_exc = e
            print(f"RETRY {method} {path} attempt {attempt + 1}/{retries}: "
                  f"{type(e).__name__}: {e}", flush=True)
            if attempt + 1 < retries:
                time.sleep(5 * (attempt + 1))
    raise last_exc


def git(*args):
    return subprocess.run(["git"] + list(args), capture_output=True,
                          cwd=REPO_DIR)


def load_blob_content(sha, path):
    """Read one blob's content from local git. Validates the read (parallel
    git reads occasionally returned empty output)."""
    for attempt in range(3):
        proc = git("cat-file", "blob", sha)
        if proc.returncode == 0:
            return proc.stdout
        print(f"  git cat-file retry {attempt+1} for {path} "
              f"(rc={proc.returncode})", flush=True)
    raise RuntimeError(f"git cat-file failed for {path} ({sha})")


def upload_blob(args):
    """Upload one pre-loaded blob; returns (sha, ok). Content-addressed:
    the returned SHA must equal the local SHA."""
    sha, path, content = args
    blob = api("POST", f"/repos/{OWNER}/{REPO}/git/blobs",
               {"content": base64.b64encode(content).decode(),
                "encoding": "base64"})
    if blob["sha"] != sha:
        return (sha, False, f"sha mismatch: got {blob['sha']}")
    return (sha, True, path)


def upload_blobs(blob_list, label):
    """blob_list: list of (sha, path). Loads contents SEQUENTIALLY first
    (parallel git reads proved flaky), then uploads in parallel."""
    print(f"  {label}: loading {len(blob_list)} blobs from local git",
          flush=True)
    loaded = []
    for sha, path in blob_list:
        loaded.append((sha, path, load_blob_content(sha, path)))
    total = len(loaded)
    done = 0
    bad = []
    with concurrent.futures.ThreadPoolExecutor(
            max_workers=WORKERS) as pool:
        futures = {pool.submit(upload_blob, b): b for b in loaded}
        for fut in concurrent.futures.as_completed(futures):
            sha, ok, info = fut.result()
            done += 1
            if not ok:
                bad.append((sha, info))
            if done % 100 == 0 or done == total:
                print(f"  {label}: {done}/{total} blobs", flush=True)
    if bad:
        raise RuntimeError(f"{label}: {len(bad)} blob failures: {bad[:3]}")
    print(f"  {label}: all {total} blobs OK", flush=True)


def push_one_commit(local_sha, msg, parent_sha, parent_tree):
    """Recreate one local commit on GitHub; return (commit_sha, tree_sha)."""
    names = git("show", "--name-only", "--format=", local_sha)
    files = [f for f in names.stdout.decode().strip().split("\n") if f]
    blob_list = []
    for f in files:
        bsha = git("rev-parse", f"{local_sha}:{f}").stdout.decode() \
            .strip()
        blob_list.append((bsha, f))
    upload_blobs(blob_list, local_sha[:7])
    entries = []
    for f in files:
        bsha = git("rev-parse", f"{local_sha}:{f}").stdout.decode() \
            .strip()
        mode = git("ls-tree", local_sha, f).stdout.decode().split()[0]
        entries.append({"path": f, "mode": mode, "type": "blob",
                        "sha": bsha})
    tree = api("POST", f"/repos/{OWNER}/{REPO}/git/trees",
               {"base_tree": parent_tree, "tree": entries})
    commit = api("POST", f"/repos/{OWNER}/{REPO}/git/commits",
                 {"message": msg, "tree": tree["sha"],
                  "parents": [parent_sha]})
    api("PATCH", f"/repos/{OWNER}/{REPO}/git/refs/heads/main",
        {"sha": commit["sha"]})
    print(f"  pushed {local_sha[:7]} -> {commit['sha'][:7]}: "
          f"{msg[:70]} ({len(entries)} files)", flush=True)
    return commit["sha"], tree["sha"]


def main():
    # Ordered local commits to land on main: baseline first, then the
    # commits after it (oldest first).
    log = git("log", "--reverse", "--format=%H %s",
              f"{BASELINE_LOCAL}..HEAD")
    after = []
    for line in log.stdout.decode().strip().split("\n"):
        if not line:
            continue
        sha, msg = line.split(" ", 1)
        after.append((sha, msg))
    ordered = [(BASELINE_LOCAL, BASELINE_MSG)] + after
    print(f"local commits to land: {len(ordered)} "
          f"(baseline + {len(after)})", flush=True)

    # Where is main now? Resume from the commit after its HEAD message.
    ref = api("GET", f"/repos/{OWNER}/{REPO}/git/ref/heads/main")
    head_sha = ref["object"]["sha"]
    head = api("GET", f"/repos/{OWNER}/{REPO}/git/commits/{head_sha}")
    head_msg = head["message"].split("\n")[0].strip()
    head_tree = head["tree"]["sha"]
    print(f"main HEAD: {head_sha[:7]} '{head_msg[:60]}'", flush=True)

    if head_msg == "Initial commit":
        start_idx = 0  # nothing landed yet; do the baseline first
        parent_sha = None
        parent_tree = None
    else:
        msgs = [m for _, m in ordered]
        if head_msg not in msgs:
            print("main HEAD message matches no known commit - refusing.",
                  flush=True)
            return 1
        start_idx = msgs.index(head_msg) + 1
        parent_sha = head_sha
        parent_tree = head_tree
        print(f"resuming from commit #{start_idx + 1} "
              f"({len(ordered) - start_idx} remaining)", flush=True)

    # --- Baseline (only on a fresh start) ---
    if start_idx == 0:
        print("Phase A: baseline blobs", flush=True)
        out = git("ls-tree", "-r", BASELINE_LOCAL).stdout.decode()
        blobs = []
        for line in out.strip().split("\n"):
            meta, path = line.split("\t")
            mode, typ, sha = meta.split(" ")
            if typ == "blob":
                blobs.append((sha, path))
        print(f"  {len(blobs)} baseline blobs", flush=True)
        upload_blobs(blobs, "baseline")

        print("Phase B: baseline trees", flush=True)
        out = git("ls-tree", "-r", "-t", BASELINE_LOCAL).stdout.decode()
        trees = []
        for line in out.strip().split("\n"):
            meta, path = line.split("\t")
            mode, typ, sha = meta.split(" ")
            if typ == "tree":
                trees.append((path, sha))
        trees.sort(key=lambda p: p[0].count("/"), reverse=True)
        for path, sha in trees:
            entries_out = git("ls-tree", sha).stdout.decode().strip()
            entries = []
            if entries_out:
                for line in entries_out.split("\n"):
                    meta, name = line.split("\t")
                    mode, typ, objsha = meta.split(" ")
                    entries.append({"path": name, "mode": mode,
                                    "type": typ, "sha": objsha})
            result = api("POST", f"/repos/{OWNER}/{REPO}/git/trees",
                         {"tree": entries})
            if result["sha"] != sha:
                raise RuntimeError(
                    f"tree sha mismatch for '{path or '.'}': "
                    f"got {result['sha']} != {sha}")
        print(f"  {len(trees)} baseline sub-trees OK", flush=True)
        root_sha = git("rev-parse",
                       f"{BASELINE_LOCAL}^{{tree}}").stdout.decode() \
            .strip()
        entries_out = git("ls-tree", root_sha).stdout.decode().strip()
        entries = []
        for line in entries_out.split("\n"):
            meta, name = line.split("\t")
            mode, typ, objsha = meta.split(" ")
            entries.append({"path": name, "mode": mode, "type": typ,
                            "sha": objsha})
        result = api("POST", f"/repos/{OWNER}/{REPO}/git/trees",
                     {"tree": entries})
        if result["sha"] != root_sha:
            raise RuntimeError(
                f"root tree sha mismatch: got {result['sha']} "
                f"!= {root_sha}")
        print("  root tree verified:", root_sha, flush=True)

        print("Phase C: baseline commit", flush=True)
        c0 = api("POST", f"/repos/{OWNER}/{REPO}/git/commits", {
            "message": BASELINE_MSG, "tree": root_sha, "parents": []})
        print("  baseline commit:", c0["sha"], flush=True)
        api("PATCH", f"/repos/{OWNER}/{REPO}/git/refs/heads/main",
            {"sha": c0["sha"], "force": True})
        print("  main moved to baseline", flush=True)
        parent_sha = c0["sha"]
        parent_tree = root_sha
        start_idx = 1

    # --- The remaining commits, in order ---
    print("Phase D: fidelity commits", flush=True)
    for local_sha, msg in ordered[start_idx:]:
        parent_sha, parent_tree = push_one_commit(
            local_sha, msg, parent_sha, parent_tree)

    print("DONE. main =", parent_sha, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
