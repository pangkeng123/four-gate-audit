# -*- coding: utf-8 -*-
"""Upload all tracked files to GitHub via the Contents API.

Works on an empty repository (Git Database API returns 409 there).
Reads the token from the clipboard; each file becomes one commit.
"""
import base64
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

OWNER = "pangkeng123"
REPO = "four-gate-audit"
BRANCH = "main"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://api.github.com"

TOKEN = subprocess.run(
    ["powershell", "-NoProfile", "-Command", "Get-Clipboard -Raw"],
    capture_output=True, text=True,
).stdout.strip()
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
        print(f"  API ERROR {method} {path}: {e.code} {body[:200]}", flush=True)
        raise


files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
print(f"uploading {len(files)} files via Contents API ...", flush=True)
for i, rel in enumerate(files, 1):
    with open(os.path.join(ROOT, rel), "rb") as f:
        content = base64.b64encode(f.read()).decode("ascii")
    path = f"/repos/{OWNER}/{REPO}/contents/{rel}"
    payload = {
        "message": f"Add {rel}",
        "content": content,
        "branch": BRANCH,
    }
    api(path, "PUT", payload)
    if i % 5 == 0 or i == len(files):
        print(f"  uploaded {i}/{len(files)}", flush=True)
    time.sleep(0.15)  # be gentle with rate limits
print("DONE: https://github.com/%s/%s" % (OWNER, REPO), flush=True)
