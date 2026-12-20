#!/usr/bin/env python3
"""Stage only the verified public Wordbook runtime assets for Cloudflare Pages."""
import pathlib
import shutil
import sys
import runpy
validation = runpy.run_path(str(pathlib.Path(__file__).with_name('validate-wordbook.py')))
ASSETS, validate = validation['ASSETS'], validation['validate']

source = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
dest = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else "dist").resolve()
if source == dest or source in dest.parents and dest.name == ".github":
    raise SystemExit("Refusing unsafe staging path")
dest.mkdir(parents=True, exist_ok=True)
for rel in sorted(ASSETS):
    f = source / rel
    if not f.is_file():
        raise SystemExit(f"Required production asset missing: {rel}")
    target = dest / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(f, target)
validate(dest)
print(f"Staged {len(ASSETS)} exact public website assets; no source/docs/backups included.")
