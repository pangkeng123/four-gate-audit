# -*- coding: utf-8 -*-
"""One-shot upload of the repository to GitHub via the REST API.

Used because this environment's proxy blocks github.com but allows api.github.com.
Reads the token from the clipboard (never stored in a file) and commits all
tracked files in a single commit. Safe to re-run: it reads the current tree and
only creates blobs/trees for the paths we ship.
"""
import base64
import json
import os
import subprocess
import sys
import urllib.request

OWNER = "pangkeng123"
REPO = "four-gate-audit"
BRANCH = "main"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://api.github.com"

TOKEN = subprocess.run(
    ["powershell", "-NoProfile", "-Command", "Get-Clipboard -Raw"],
    capture_output=True, text=True,
).stdout.strip() or sys.stdin.readline().strip()
if not TOKEN.startswith("ghp_"):
    sys.exit("No token found on clipboard.")

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/vnd.github+json",
    "Content-Type": "application/json",
    "X-GitHub-Api-Version": "2022-11-28",
}


def api(path, method="GET", payload=None):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(API + path, data=data, headers=HEADERS, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        print(f"API ERROR {method} {path}: {e.code} {body[:300]}", flush=True)
        raise


# Collect files from git ls-files, skipping anything gitignored.
files = subprocess.run(
    ["git", "ls-files", "-z"], cwd=ROOT, capture_output=True,
).stdout.decode("utf-8").rstrip("\0").split("\0") if False else subprocess.run(
    ["git", "ls-files"], cwd=ROOT, capture_output=True, text=True,
).stdout.splitlines()
print(f"uploading {len(files)} files ...", flush=True)

tree_items = []
for i, rel in enumerate(files, 1):
    with open(os.path.join(ROOT, rel), "rb") as f:
        content = base64.b64encode(f.read()).decode("ascii")
    blob = api(f"/repos/{OWNER}/{REPO}/git/blobs", "POST",
               {"content": content, "encoding": "base64"})
    tree_items.append({
        "path": rel,
        "mode": "100644",
        "type": "blob",
        "sha": blob["sha"],
    })
    if i % 10 == 0 or i == len(files):
        print(f"  blobs {i}/{len(files)}", flush=True)

try:
    base = api(f"/repos/{OWNER}/{REPO}/git/ref/heads/{BRANCH}")
    base_commit_sha = base["object"]["sha"]
    parents = [base_commit_sha]
except urllib.error.HTTPError as e:
    if e.code != 404:
        raise
    base_commit_sha = None
    parents = []

payload = {"tree": tree_items}
if base_commit_sha:
    payload["base_tree"] = base_commit_sha
    # base_tree must be a tree SHA, not a commit SHA
    base_commit = api(f"/repos/{OWNER}/{REPO}/git/commits/{base_commit_sha}")
    payload["base_tree"] = base_commit["tree"]["sha"]
tree = api(f"/repos/{OWNER}/{REPO}/git/trees", "POST", payload)
commit_payload = {
    "message": "Initial release: four-gate audit reproduction package",
    "tree": tree["sha"],
}
if parents:
    commit_payload["parents"] = parents
commit = api(f"/repos/{OWNER}/{REPO}/git/commits", "POST", commit_payload)
if base_commit_sha:
    api(f"/repos/{OWNER}/{REPO}/git/refs/heads/{BRANCH}", "PATCH",
        {"sha": commit["sha"], "force": False})
else:
    api(f"/repos/{OWNER}/{REPO}/git/refs", "POST",
        {"ref": f"refs/heads/{BRANCH}", "sha": commit["sha"]})
print("committed:", commit["sha"], flush=True)
print("URL: https://github.com/%s/%s" % (OWNER, REPO), flush=True)
