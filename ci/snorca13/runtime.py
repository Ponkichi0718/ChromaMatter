from pathlib import Path
import json,sys,shutil,hashlib
root,res=map(Path,sys.argv[1:])
assert res==root/'package/Snorca CM.app/Contents/Resources'and res.resolve()==res
old=res/'snapmaker_control_windows_x64.exe'
assert old.is_file() and not old.is_symlink()
old.unlink()
cli='snapmaker_control_macos_arm64'
shutil.copyfile(root/'connect'/cli,res/cli);(res/cli).chmod(0o755)
# Validate the full cross-platform image manifest, including runtime-only art.
images = {f.relative_to(res).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest()
          for f in (res/'images').rglob('*') if f.is_file()}
manifest = ''.join(k + '\t' + images[k] + '\n' for k in sorted(images)).encode()
if len(images) != 2611 or hashlib.sha256(manifest).hexdigest() != '73c9fd1e977e453931a829d4474c1590bb4aa94b23a2eb3d14ba6bf0abef37ba':
    raise ValueError('The packaged UI image set differs from the verified set')
print('Verified', len(images), 'UI images', hashlib.sha256(manifest).hexdigest(), flush=True)
files=json.loads((root/'SOURCE_FILES.json').read_bytes())
ix={}
for k,entry in files.items():
 if k.startswith('native/resources/snorca-mixlab/'):
  p=res/k.removeprefix('native/resources/')
  ix[p.relative_to(res).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
  assert ix[p.relative_to(res).as_posix()]==entry['sha256']
assert len(ix)==347 and not list(res.glob('snapmaker_control_windows*'))
packaged={p.relative_to(res).as_posix() for p in (res/'snorca-mixlab').rglob('*') if p.is_file()}
assert packaged==set(ix)
assert 'Mix Lab v1.11.0' in (res/'snorca-mixlab/app/NOTICE.txt').read_text(encoding='utf-8')
assert (res/'web/flutter_web/version.json').read_bytes()==(root/'connect/web/flutter_web/version.json').read_bytes()
ix[cli]=hashlib.sha256((res/cli).read_bytes()).hexdigest()
(root/'artifacts/FEATURES.json').write_text(json.dumps(ix,indent=2))
