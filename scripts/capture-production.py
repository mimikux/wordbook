#!/usr/bin/env python3
"""Capture ONLY Wordbook's public Cloudflare Pages runtime assets.

Never capture Supabase rows, user vocabulary, secrets, deployment functions,
source backups, or other guessed paths. The old GitHub files are NOT the source.
"""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
import urllib.request
from urllib.parse import urljoin, urlparse

ASSETS = (
    "index.html",
    "app.js",
    "styles.css",
    "cloud.js",
    "sync-policy.js",
    "site-config.js",
    "catalog.js",
    "audio-pack.js",
    "sw.js",
    "manifest.webmanifest",
    "robots.txt",
    "voice-test.html",
    "icons/icon-192.png",
    "icons/icon-512.png",
    "assets/voice-test.mp3",
)
BASE = "https://tvocab.pages.dev/"
MAX_ASSET = 8 * 1024 * 1024


def fetch_file(base, rel, destination):
    url = urljoin(base, rel) + "?github-migration-snapshot=20261220"
    if urlparse(url).hostname != "tvocab.pages.dev":
        raise ValueError("unexpected host")
    for attempt in range(5):
        try:
            request = urllib.request.Request(url, headers={
                "Cache-Control": "no-cache",
                "User-Agent": "WordbookGitHubMigration/1.0",
            })
            with urllib.request.urlopen(request, timeout=35) as response:
                if urlparse(response.geturl()).hostname != "tvocab.pages.dev":
                    raise ValueError("redirected outside original production")
                data = response.read(MAX_ASSET + 1)
            if len(data) > MAX_ASSET or not data:
                raise ValueError(f"invalid asset size: {rel}")
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(data)
            return len(data), hashlib.sha256(data).hexdigest()
        except Exception:
            if attempt == 4:
                raise
            time.sleep(4)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--destination", default=".")
    args = parser.parse_args()
    destination = Path(args.destination).resolve()
    root = Path(__file__).resolve().parent.parent
    with tempfile.TemporaryDirectory(prefix="wordbook-live-") as temp:
        working = Path(temp)
        for rel in ASSETS:
            size, sha = fetch_file(BASE, rel, working / rel)
            print(f"Live {rel}: {size} bytes, SHA256 {sha}")
        # Ensure runtime validation and secret screening finish BEFORE replacing files.
        subprocess.run(["python3", str(root / "scripts/validate-wordbook.py"),
                        str(working)], check=True)
        for rel in ASSETS:
            target = destination / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(working / rel, target)
    print(f"Captured {len(ASSETS)} production assets from {BASE}; no private data accessed.")


if __name__ == "__main__":
    main()
