"""Record only windows belonging to the tested native application in the hosted runner."""
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import time


def startup(log, data):
    # Only report named checkpoints from this app. Never publish raw logs.
    text = ""
    for item in [log, *(data / "log").glob("*.log*")]:
        if item.is_file() and not item.is_symlink():
            with item.open("rb") as stream:
                text += stream.read(4 * 1024 * 1024).decode(errors="replace")
    marks = re.findall(r"\[StartupProfile\] phase=GUI_App::\S+ step=(.+?) step_ms=", text)
    steps = [s for s in ("init_app_config", "init_download_path", "m_fltviews.set_app",
             "wx init/log/image handlers", "gateway_service.start", "language/theme/fonts",
             "preset_bundle->setup_directories", "on_init_network", "preset_bundle->load_presets",
             "mainframe construction", "load_current_presets", "mainframe->Show",
             "on_init_inner return") if s in marks]
    errors = [s for s in ("cannot share --datadir", "requires its own absolute user data directory",
              "data directory resolves to another application", "OnInit Got Fatal error",
              "Failed to parse configuration file", "Switching language failed") if s in text]
    return {"steps": steps, "errors": errors}


def main_window(windows, trace):
    if trace["errors"]:
        return None
    # On some hosted systems other processes' window titles are withheld.
    for win in windows:
        if win["bounds"]["Width"] >= 700 and win["bounds"]["Height"] >= 450 and (
            win["branded"] or "mainframe->Show" in trace["steps"]):
            return win
    return None


def observe(bundle, output, work):
    if (sys.platform != "darwin" or os.getenv("GITHUB_ACTIONS") != "true" or
            os.getenv("ImageOS") != "macos15" or os.getenv("RUNNER_ENVIRONMENT", "github-hosted") != "github-hosted" or
            output.resolve() != Path(os.environ["RUNNER_TEMP"]).resolve() / "snorca13/artifacts"):
        raise ValueError("Observation requires a disposable hosted Mac")
    # Validate the same ZIP a user would extract, including symlinks.
    package = output / "Snorca-CM-v1.3-beta-macos-arm64-app.zip"
    subprocess.run(["ditto", "-x", "-k", str(package), str(work)], check=True, timeout=120)
    bundle = work / bundle.name
    subprocess.run(["codesign", "--verify", "--deep", "--strict", str(bundle)], check=True, timeout=90)
    # GUI startup deliberately rejects arbitrary --datadir values. Create
    # a new fixture only if the app's own default directory is absent.
    data = Path.home() / "Library/Application Support/ChromaMatter_Orca_Dev"
    data.mkdir(parents=True, exist_ok=False)
    config = {
        "header": "Snapmaker Orca 2.4.2", "firstguide": {"finish": True},
        "app": {"version": "01.10.01.50", "show_splash_screen": False,
                "language": "en_US", "chromamatter_ui_language": "en", "single_instance": False},
        "models": [{"vendor": "Snapmaker", "model": "Snapmaker U1", "nozzle_diameter": "0.4"}],
        "filaments": ["Generic ABS", "Generic PLA"],
        "presets": {"machine": "Snapmaker U1 (0.4 nozzle)", "filaments": ["Generic PLA @U1 0.4 nozzle"]},
    }
    (data / "ChromaMatter_Orca_Dev.conf").write_text(json.dumps(config, indent=4))
    query = work / "windows.swift"
    query.write_text('''import CoreGraphics
import Foundation
let pid = Int(CommandLine.arguments[1])!
let all = CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements], kCGNullWindowID) as? [[String:Any]] ?? []
let windows = all.filter { $0[kCGWindowOwnerPID as String] as? Int == pid && $0[kCGWindowLayer as String] as? Int == 0 }
let rows: [[String:Any]] = windows.map { w in
    let name = w[kCGWindowName as String] as? String ?? ""
    return ["id": w[kCGWindowNumber as String]!, "branded": name.contains("Snorca CM"),
            "bounds": w[kCGWindowBounds as String]!]
}
let report: [String:Any] = ["windows": rows, "canCapture": CGPreflightScreenCaptureAccess()]
FileHandle.standardOutput.write(try! JSONSerialization.data(withJSONObject: report))
''')
    probe = work / "window-query"
    subprocess.run(["xcrun", "swiftc", str(query), "-o", str(probe)], check=True, timeout=70)
    sample = output.parent / "checks" / "importer" / "catalogue_cmyk.3mf"
    exe = bundle / "Contents/MacOS/Snapmaker_Orca"
    report = {"windows": [], "capture": None, "mainWindowObserved": False, "extractedSignatureVerified": True,
              "scope": "Launch of the ZIP-extracted app with a generated CMYK model on hosted macOS"}
    env = dict(os.environ, ORCA_STARTUP_PROFILE="1", LANG="en_US.UTF-8", LC_ALL="en_US.UTF-8")
    with (work / "gui.log").open("wb") as log:
        app = subprocess.Popen([str(exe), str(sample)], env=env, stdout=log, stderr=log)
        seen = 0
        try:
            for _ in range(15):
                time.sleep(3)
                if app.poll() is not None:
                    report["exit_code"] = app.returncode
                    break
                info = json.loads(subprocess.check_output([str(probe), str(app.pid)], timeout=8))
                report["windows"] = info["windows"]
                report["startup"] = startup(work / "gui.log", data)
                win = main_window(info["windows"], report["startup"])
                seen = seen + 1 if win else 0
                if seen >= 3 and app.poll() is None:
                    report["mainWindowObserved"] = True
                    report["consecutiveSamples"] = seen
                    if not info["canCapture"]:
                        break
                    capture = output / "MAC_WINDOW.png"
                    result = subprocess.run(["screencapture", "-x", "-o", "-l", str(win["id"]), str(capture)], timeout=12)
                    if result.returncode == 0 and capture.is_file():
                        report["capture"] = capture.name
                    break
            report["startup"] = startup(work / "gui.log", data)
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
    assert main_window([{"branded": True, "bounds": {"Width": 260, "Height": 248}}],
                       {"steps": ["mainframe->Show"], "errors": []}) is None
    with tempfile.TemporaryDirectory() as scratch:
        try:
            result = observe(Path(sys.argv[1]), output, Path(scratch))
        except (OSError, KeyError, ValueError, subprocess.SubprocessError) as error:
            result = {"capture": None, "mainWindowObserved": False, "observation_error": type(error).__name__}
    print("ZIP launch observation", json.dumps(result, sort_keys=True))
    (output / "MAC_WINDOW.json").write_text(json.dumps(result, indent=2) + "\n")
