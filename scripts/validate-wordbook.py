#!/usr/bin/env python3
"""Validate and optionally verify exact public Wordbook release assets.

Python standard library only; no Supabase credentials or private user data.
"""
import hashlib
from html.parser import HTMLParser
import pathlib
import re
import subprocess
import sys
import time
import urllib.request
from urllib.parse import urljoin

ASSETS = {
    "index.html", "app.js", "styles.css", "cloud.js", "sync-policy.js",
    "site-config.js", "catalog.js", "audio-pack.js", "sw.js",
    "manifest.webmanifest", "robots.txt", "voice-test.html",
    "icons/icon-192.png", "icons/icon-512.png", "assets/voice-test.mp3",
}


class ScriptParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.is_inline = False
        self.inline_scripts = []
        self.buffer = []

    def handle_starttag(self, tag, attrs):
        props = dict(attrs)
        if tag == "script" and "src" not in props and props.get("type", "text/javascript") in (
            "text/javascript", "application/javascript", "module"
        ):
            self.is_inline = True
            self.buffer = []

    def handle_data(self, data):
        if self.is_inline:
            self.buffer.append(data)

    def handle_endtag(self, tag):
        if tag == "script" and self.is_inline:
            self.inline_scripts.append("".join(self.buffer))
            self.is_inline = False


def validate(root):
    found = {f.relative_to(root).as_posix() for f in root.rglob("*") if f.is_file()}
    assert found == ASSETS, f"unexpected website assets: missing={ASSETS-found}, extra={found-ASSETS}"
    for rel in sorted(ASSETS):
        raw = (root / rel).read_bytes()
        assert len(raw) > 0, f"empty asset: {rel}"
        if rel.endswith((".js", ".html", ".css", ".txt", ".webmanifest")):
            text = raw.decode("utf-8-sig")
            if rel == "site-config.js":
                # Only public browser configuration belongs in the public repository.
                assert not re.search(r"sb_secret_|SUPABASE_SERVICE_ROLE_KEY|CLOUDFLARE_API_TOKEN|(?:service_role[^a-z])", text, re.I), "private credential in browser config"
        if rel.endswith(".js"):
            subprocess.run(["node", "--check", str(root / rel)], check=True)
    html = (root / "index.html").read_text(encoding="utf-8")
    assert all(s in html for s in ("app.js", "cloud.js", "sync-policy.js",
                                   "styles.css", "manifest.webmanifest")), "missing app dependencies"
    assert "Wordbook" in html, "unexpected site"
    sw = (root / "sw.js").read_text(encoding="utf-8")
    assert "wordbook-public-shell-" in sw and "cloud.js" in sw, "missing Wordbook PWA shell"
    app = (root / "app.js").read_text(encoding="utf-8")
    assert "wordbook-search-mode" in app and "data-quick-open" in app, "latest search feature not present"
    policy = (root / "sync-policy.js").read_text(encoding="utf-8")
    assert "comparableWordForSync" in policy, "latest timestamp normalization not present"
    cloud = (root / "cloud.js").read_text(encoding="utf-8")
    assert "重新核對同步衝突中" in cloud, "safe conflict recheck not present"
    parsed = ScriptParser()
    parsed.feed(html)
    for script in parsed.inline_scripts:
        if script.strip():
            subprocess.run(["node", "--check"], input=script, text=True, check=True)
    print(f"Validated exact {len(ASSETS)} public Wordbook assets and latest search/sync markers.")


def verify_remote(root, base):
    for rel in sorted(ASSETS):
        expected = (root / rel).read_bytes()
        suffix = "?asset-sha256=" + hashlib.sha256(expected).hexdigest()[:16]
        for attempt in range(6):
            try:
                request = urllib.request.Request(urljoin(base, rel) + suffix, headers={
                    "Cache-Control": "no-cache", "User-Agent": "WordbookAssetVerification/1.0"
                })
                with urllib.request.urlopen(request, timeout=35) as response:
                    actual = response.read(len(expected) + 1)
                if actual != expected:
                    raise AssertionError(f"live byte mismatch: {rel}")
                break
            except Exception:
                if attempt == 5:
                    raise
                time.sleep(5)
        print(f"Verified remote asset SHA256: {rel}")
    print(f"All {len(ASSETS)} remote assets match the release source byte-for-byte.")


if __name__ == "__main__":
    if not 2 <= len(sys.argv) <= 3:
        sys.exit("Usage: validate-wordbook.py ASSET_DIRECTORY [PUBLIC_BASE_URL]")
    root = pathlib.Path(sys.argv[1])
    validate(root)
    if len(sys.argv) == 3:
        verify_remote(root, sys.argv[2].rstrip("/") + "/")
