"""Record only windows belonging to the tested native application in the hosted runner."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time


def observe(bundle, output, work):
    config = {
        "header": "Snapmaker Orca 2.4.2", "firstguide": {"finish": True},
        "app": {"version": "01.10.01.50", "show_splash_screen": False,
                "language": "en_US", "chromamatter_ui_language": "en", "single_instance": False},
        "models": [{"vendor": "Snapmaker", "model": "Snapmaker U1", "nozzle_diameter": "0.4"}],
        "filaments": ["Generic ABS", "Generic PLA"],
        "presets": {"machine": "Snapmaker U1 (0.4 nozzle)", "filaments": None},
    }
    data = work / "data"
    data.mkdir()
    raw = json.dumps(config, indent=4).encode()
    (data / "ChromaMatter_Orca_Dev.conf").write_bytes(
        raw + b"\n# MD5 checksum " + hashlib.md5(raw).hexdigest().upper().encode() + b"\n")
    query = work / "windows.swift"
    query.write_text('''import CoreGraphics
import Foundation
let pid = Int(CommandLine.arguments[1])!
let all = CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements], kCGNullWindowID) as? [[String:Any]] ?? []
let windows = all.filter { $0[kCGWindowOwnerPID as String] as? Int == pid && $0[kCGWindowLayer as String] as? Int == 0 }
let rows = windows.map { w in ["id": w[kCGWindowNumber as String]!, "title": w[kCGWindowName as String] ?? "", "bounds": w[kCGWindowBounds as String]!] }
FileHandle.standardOutput.write(try! JSONSerialization.data(withJSONObject: rows))
''')
    probe = work / "window-query"
    subprocess.run(["xcrun", "swiftc", str(query), "-o", str(probe)], check=True, timeout=70)
    sample = output.parent / "checks" / "importer" / "catalogue_cmyk.3mf"
    exe = bundle / "Contents/MacOS/Snapmaker_Orca"
    report = {"windows": [], "capture": None, "scope": "Native window from packaged application opening a synthetic CMYK cube on hosted macOS"}
    with (work / "gui.log").open("wb") as log:
        app = subprocess.Popen([str(exe), "--no-single-instance", "--datadir", str(data), str(sample)], stdout=log, stderr=log)
        try:
            for _ in range(15):
                time.sleep(3)
                if app.poll() is not None:
                    report["exit_code"] = app.returncode
                    break
                windows = json.loads(subprocess.check_output([str(probe), str(app.pid)], timeout=8))
                report["windows"] = windows
                win = next((w for w in windows if "Snorca CM" in w["title"] and w["bounds"]["Width"] > 700), None)
                if win:
                    capture = output / "MAC_WINDOW.png"
                    result = subprocess.run(["screencapture", "-x", "-o", "-l", str(win["id"]), str(capture)], timeout=12)
                    if result.returncode == 0 and capture.is_file():
                        report["capture"] = capture.name
                    break
        finally:
            if app.poll() is None:
                app.terminate()
                try:
                    app.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    app.kill()
                    app.wait(timeout=5)
    return report


if __name__ == "__main__":
    output = Path(sys.argv[2])
    with tempfile.TemporaryDirectory() as scratch:
        try:
            result = observe(Path(sys.argv[1]), output, Path(scratch))
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            result = {"capture": None, "observation_error": str(error)}
    (output / "MAC_WINDOW.json").write_text(json.dumps(result, indent=2) + "\n")
