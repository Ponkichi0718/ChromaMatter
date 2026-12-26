from pathlib import Path
import hashlib
import json
import os
import platform
import subprocess
import sys

root=Path(sys.argv[1])
assert (root/'Snorca-CM-v1.3-macos-arm64-app.zip').is_file()
evidence={}
for item in sorted(p for p in root.iterdir() if p.is_file()):
    with item.open('rb') as stream:
        evidence[item.name]={'bytes':item.stat().st_size, 'sha256':hashlib.file_digest(stream,'sha256').hexdigest()}
record={
    'version':'v1.3.0','commit':os.environ['GITHUB_SHA'],'run_id':os.environ['GITHUB_RUN_ID'],
    'platform':platform.platform(),'arch':platform.machine(),'xcode':subprocess.check_output(['xcodebuild','-version'],text=True).strip(),
    'runner_image':os.environ.get('ImageOS'), 'runner_image_version':os.environ.get('ImageVersion'),
    'python':platform.python_version(),'cmake':subprocess.check_output(['cmake','--version'],text=True).splitlines()[0],
    'ninja':subprocess.check_output(['ninja','--version'],text=True).strip(),
    'binary_deployment_target':os.environ['MACOSX_DEPLOYMENT_TARGET'],
    'native_build':json.loads((Path(os.environ['RUNNER_TEMP'])/'snorca13/cm-build/NATIVE_BUILD.json').read_bytes()),
    'verified':['arm64 native and three helper entry points','native Connect helper and bundled Mix Lab resource hashes','ad-hoc codesign --verify --deep --strict',
                'importer, editor, root worker synthetic operations','native --info on generated bundle-CMYK 3MF',
                'Japanese message catalogue, Studio guide art, bundled material catalogue',
                'six coating checks on a sloped coupon, mixed and solid cores plus clear pass heights',
                'five synthetic project save and reload checks', 'gray ABS comparison slice and 138 matching sublayer markers'],
    'hosted_gui_window_observation':json.loads((root/'MAC_WINDOW.json').read_bytes()),
    'regression_slice':'comparison.3mf',
    'mac_gui_tested':False,'real_model_sliced_on_mac':False,'printed':False,
    'developer_id_signed':False,'notarized':False,'files':evidence}
(root/'BUILD_RECORD.json').write_text(json.dumps(record,indent=2)+'\n')
