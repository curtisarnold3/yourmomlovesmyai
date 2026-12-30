#!/usr/bin/env python3
"""Record a SHA-256 fingerprint of every published page file, and timestamp the list.

Run from the repo root after the pages are final:  python3 scripts/stamp.py
Needs the OpenTimestamps client (pip install opentimestamps-client); set OTS to its path if not on PATH.
A few hours later, finish the proof:  ots upgrade timestamps/<date>/manifest.sha256.ots
"""
import datetime, fnmatch, hashlib, os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

ignored = [l.strip().rstrip("/") for l in open(".vercelignore") if l.strip() and not l.startswith("#")]


def published(path):
    if path.endswith("live.json"):
        return False
    return not any(fnmatch.fnmatch(path, p) or path.startswith(p + "/") for p in ignored)


files = subprocess.check_output(["git", "ls-files", "-co", "--exclude-standard", "pages", "episodes.json"], text=True).split("\n")
out = os.path.join("timestamps", datetime.date.today().isoformat())
manifest = os.path.join(out, "manifest.sha256")
if os.path.exists(manifest):
    raise SystemExit(manifest + " already exists; a stamped list is never rewritten.")
os.makedirs(out, exist_ok=True)
with open(manifest, "w") as f:
    for p in sorted(x for x in files if x and os.path.isfile(x) and published(x)):
        f.write(f"{hashlib.sha256(open(p, 'rb').read()).hexdigest()}  {p}\n")
subprocess.check_call([os.environ.get("OTS", "ots"), "stamp", manifest])
print("stamped", manifest)
