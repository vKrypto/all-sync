#!/usr/bin/env python3
"""Stamp the same immutable build identifier into the page and worker."""
import json
import os
import re
from pathlib import Path
from urllib.parse import urlsplit

root = Path(__file__).resolve().parent.parent
run_id = os.environ["GITHUB_RUN_ID"]
attempt = os.environ["GITHUB_RUN_ATTEMPT"]
commit = os.environ["GITHUB_SHA"]
if not run_id.isdigit() or not attempt.isdigit() or not re.fullmatch(r"[0-9a-fA-F]{40,64}", commit):
    raise SystemExit("Invalid GitHub build metadata")
version = f"{run_id}.{attempt}-{commit[:12].lower()}"
backend = os.environ.get("BACKEND_URL", "").strip().rstrip("/")
parsed = urlsplit(backend)
if backend and (parsed.scheme != "https" or not parsed.netloc or parsed.username or parsed.password or parsed.query or parsed.fragment or parsed.path):
    raise SystemExit("BACKEND_URL must be a public HTTPS origin, for example https://api.example.com")
for name in ("public/index.html", "public/sw.js"):
    path = root / name
    source = path.read_text(encoding="utf-8")
    source, count = re.subn(r'(?<=VERSION=)"[^"\n]*"(?=; // BUILD_VERSION)', lambda _: json.dumps(version), source)
    if count != 1:
        raise SystemExit(f"Expected exactly one build version marker in {name}; found {count}")
    source, count = re.subn(r'(?<=BACKEND_URL=)"[^"\n]*"(?=; // BUILD_BACKEND_URL)', lambda _: json.dumps(backend), source)
    if count != 1:
        raise SystemExit(f"Expected exactly one backend URL marker in {name}; found {count}")
    source, count = re.subn(r'(?<=BUILD_VERBOSE=)(true|false)(?=; // BUILD_VERBOSE)', 'false', source)
    if count != 1:
        raise SystemExit(f"Expected exactly one logging marker in {name}; found {count}")
    path.write_text(source, encoding="utf-8")
print(f"Stamped build {version}")
