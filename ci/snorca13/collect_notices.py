from pathlib import Path
import os
import shutil
import sys

source, target = map(Path, sys.argv[1:])
target.mkdir(parents=True, exist_ok=True)
for directory, folders, files in os.walk(source):
    folders[:] = sorted(name for name in folders if name not in {'.git', 'CMakeFiles', '__pycache__'})
    for name in sorted(files):
        path = Path(directory) / name
        if not name.lower().startswith(('license', 'copying', 'notice', 'copyright')):
            continue
        if path.is_symlink() or path.suffix.lower() not in {'', '.txt', '.md', '.rst', '.html', '.htm', '.lesser', '.readme'}:
            continue
        if b'\0' in path.read_bytes():
            continue
        dest = target / path.relative_to(source)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dest)
