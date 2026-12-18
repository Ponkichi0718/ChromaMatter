"""Bind a cached CI build tree to the exact common source and Apple toolchain."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

root = Path(os.environ["RUNNER_TEMP"]) / "snorca13"
src = root / "cm-build/app/src/Snapmaker_Orca.app/Contents/MacOS/Snapmaker_Orca"
proof = json.loads((root / "SOURCE_PROOF.json").read_bytes())
record = root / "cm-build/NATIVE_BUILD.json"
with src.open("rb") as binary:
    fingerprint = dict(native_sha256=hashlib.file_digest(binary, "sha256").hexdigest(),
                       base_source_archive_sha256=proof["base_public_archive_sha256"],
                       manifest_sha256=proof["manifest_sha256"], cache_key=os.environ["NATIVE_CACHE_KEY"],
                       xcode=subprocess.check_output(["xcodebuild", "-version"],text=True).strip(),
                       sdk=subprocess.check_output(["xcrun","--show-sdk-version"],text=True).strip())
if sys.argv[1] == "record":
    record.write_text(json.dumps(dict(**fingerprint, compile_commit=os.environ["GITHUB_SHA"],
                                    compile_run=os.environ["GITHUB_RUN_ID"]), indent=2)+"\n")
elif sys.argv[1] == "verify":
    saved=json.loads(record.read_bytes())
    if not all(saved[k] == v for k,v in fingerprint.items()):
        raise ValueError("Cached native build does not match frozen source and toolchain")
else:
    raise ValueError("Use record or verify")
