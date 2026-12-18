"""Generate cache keys only from the reconstructed input and runner toolchain."""
import hashlib
import json
import os
from pathlib import Path
import subprocess

root = Path(os.environ["RUNNER_TEMP"]) / "snorca13"
source = root / "portable"
json.loads((root / "SOURCE_PROOF.json").read_text())
for name in ("native", "helpers", "tools"):
    assert (source / name).is_dir(), name

def digest(paths):
    result = hashlib.sha256()
    result.update(subprocess.check_output(["xcodebuild", "-version"]))
    result.update(subprocess.check_output(["xcrun", "--show-sdk-version"]))
    for directory in paths:
        for item in sorted(p for p in (source / directory).rglob("*") if p.is_file()):
            result.update(item.relative_to(source).as_posix().encode() + b"\0")
            with item.open("rb") as contents:
                result.update(hashlib.file_digest(contents, "sha256").digest())
    return result.hexdigest()

with Path(os.environ["GITHUB_ENV"]).open("a") as stream:
    print("HELPERS_KEY=" + digest(["helpers", "tools/cut_fit"]), file=stream)
    print("DEPS_KEY=" + digest(["native/deps", "native/deps_src"]), file=stream)
# Upstream includes CRLF patches on Windows; git apply reads their canonical LF payload.
records = []
for patch in sorted((source / "native/deps").rglob("*.patch")):
    data = patch.read_bytes()
    normalized = data.replace(b"\r\n", b"\n")
    if normalized != data:
        patch.write_bytes(normalized)
        records.append({'path': patch.relative_to(source).as_posix(),
                        'before': hashlib.sha256(data).hexdigest(), 'after': hashlib.sha256(normalized).hexdigest()})
(root / 'PATCH_NORMALIZATION.json').write_text(json.dumps(records, indent=2) + '\n')
