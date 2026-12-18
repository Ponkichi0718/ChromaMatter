"""Select the exact upstream Connect release used by this revision."""
from pathlib import Path
import sys,json,hashlib,shutil,subprocess,time
root=Path(sys.argv[1]);native=root/'portable/native'
script=native/'scripts/packaging/stage_connect_bundle.py'
lock=native/'.github/connect-bundle.lock.json'
for attempt in range(3):
 r=subprocess.run([sys.executable,script,"--platform","macos-universal","--lock",lock,"--resources-dir",root/"connect","--cache-dir",root/"connect-cache"])
 if not r.returncode:break
 time.sleep(5+attempt*10)
r.check_returncode()
cli=root/"connect/snapmaker_control_macos_arm64"
assert cli.stat().st_size>100000
assert hashlib.sha256(cli.read_bytes()).hexdigest()=='9a9b83cd193e70503531ad0f3ffbe02877a23a3a3334894ef5c2a94950d2f0b9'
subprocess.run(["lipo",cli,"-verify_arch","arm64"],check=True)
