"""Record only windows belonging to the tested native application in the hosted runner."""
import json
import os
import re
from pathlib import Path
import subprocess
import shutil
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
    if "PresetBundle::load_presets" in text:
        steps += [s for s in ("load_system_presets_from_json", "load_user_presets",
                              "post_load_selection")
                  if "PresetBundle::load_presets step=" + s + " " in text]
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


def safe_frame(symbol):
    # Public source symbol names only, never argument values or file paths.
    name = symbol.rsplit("\x60", 1)[-1].split(" + ")[0].split("(", 1)[0].split("<", 1)[0]
    return name[:100] if re.fullmatch(r"[A-Za-z0-9_:.~ -]+", name) else "other"


def crash_frames(pid, exe):
    # Inspect only a fresh report with the exact PID of the tested application.
    folder = Path.home() / "Library/Logs/DiagnosticReports"
    for _ in range(16):
        for path in list(folder.glob("*.ips")) + list((folder / "Retired").glob("*.ips")):
            if not path.name.startswith(("Snapmaker_Orca", "Snorca CM")) or path.is_symlink():
                continue
            try:
                raw = path.read_bytes()
                try:
                    data = json.loads(raw)
                except ValueError:
                    data = json.loads(raw.split(b"\n", 1)[1])
                if data.get("pid") != pid or data.get("procName") != exe.name:
                    continue
                index = data["faultingThread"]
                frames = data["threads"][index]["frames"][:26]
                answer = []
                for f in frames:
                    img = data["usedImages"][f["imageIndex"]]
                    answer.append([safe_frame(img.get("name", "")), safe_frame(f.get("symbol", "")), int(f["imageOffset"])])
                if answer:
                    return {"mainThread": index == 0, "frames": answer}
            except (OSError, KeyError, IndexError, TypeError, ValueError):
                continue
        time.sleep(1)
    return {}


def debug_retry(args, env, work):
    # One normal debugger launch on this build after a crash. Do not attach
    # to any running service. Filter the debugger log before reporting it.
    # Record exceptions raised while constructing the frame, before wxWidgets
    # destroys partially initialised children. Reproduce only on the test app.
    module = work / "window_events.py"
    module.write_text('''import json
from pathlib import Path

def event(frame, location, data):
    stack = [f.GetFunctionName() or "" for f in list(frame.GetThread())[:23]]
    with Path(__file__).with_suffix(".jsonl").open("a") as out:
        out.write(json.dumps(stack)+"\\n")
    return False

def __lldb_init_module(debugger, data):
    target = debugger.GetSelectedTarget()
    for fn in ("__cxa_throw", "objc_exception_throw"):
        stop = target.BreakpointCreateByName(fn)
        stop.SetScriptCallbackFunction("window_events.event")
''')
    trace = module.with_suffix(".jsonl")
    trace.write_bytes(b"")
    cmd = ["xcrun", "lldb", "--no-lldbinit", "--batch",
           "-o", "breakpoint set -n _ZN6Slic3r3GUI9MainFrame13init_tabpanelEv",
           "-o", "run", "-o", "breakpoint delete --force 1",
           "-o", "command script import " + str(module), "-o", "continue",
           "-k", "thread backtrace -c 26", "-k", "quit", "--", *args]
    stream = work / "retry.log"
    try:
        with stream.open("wb") as fd:
            sub = subprocess.Popen(cmd, env=env, stdout=fd, stderr=fd, start_new_session=True)
            try:
                sub.wait(timeout=50)
            except subprocess.TimeoutExpired:
                os.killpg(sub.pid, 9)
                sub.wait(timeout=6)
        text = stream.read_text(errors="replace")
        names = [safe_frame(s) for s in re.findall(r"frame #\d+:\s*(.+)", text)]
        events = [[safe_frame(fn) for fn in json.loads(line)] for line in trace.read_text().splitlines() if line]
        observed = [row[:14] for row in events if any("MainFrame" in fn for fn in row)]
        notes = [s for s in ("no locations", "error:", "SyntaxError", "ModuleNotFoundError", "AttributeError",
                              "TypeError", "NameError", "Traceback", "1 location", "stop reason = breakpoint") if s in text]
        return {"frames": names[:14], "exit": sub.returncode, "observations": notes,
                "throws": len(events), "recent": (observed or events)[-5:]}
    except (OSError, subprocess.SubprocessError):
        return {}


def observe(bundle, output, work):
    if (sys.platform != "darwin" or os.getenv("GITHUB_ACTIONS") != "true" or
            os.getenv("ImageOS") != "macos15" or os.getenv("RUNNER_ENVIRONMENT", "github-hosted") != "github-hosted" or
            output.resolve() != Path(os.environ["RUNNER_TEMP"]).resolve() / "snorca13/artifacts"):
        raise ValueError("Observation requires a disposable hosted Mac")
    # Validate the same ZIP a user would extract, including symlinks.
    package = output / "Snorca-CM-v1.3-macos-arm64-app.zip"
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
    query = work / "windows.swift"
    query.write_text('''import CoreGraphics
import Foundation
import AppKit
let pid = Int(CommandLine.arguments[1])!
if CommandLine.arguments.count == 3 && CommandLine.arguments[2] == "--request-quit" {
    let app = NSRunningApplication(processIdentifier: pid_t(pid))
    let target = app?.executableURL?.lastPathComponent == "Snapmaker_Orca"
    print(target && app?.terminate() == true ? "requested" : "unavailable")
    exit(0)
}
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
    fresh = trial([str(exe)], output, data, work, probe, "fresh")
    print("Fresh launch", json.dumps(fresh, sort_keys=True), flush=True)
    # This directory was created above, exclusively on the disposable runner.
    saved = data.with_name(data.name + "-first-launch")
    if data.is_symlink() or saved.exists() or saved.is_symlink():
        raise ValueError("Unrecognised profile directory")
    data.rename(saved)
    data.mkdir()
    second = trial([str(exe)], output, data, work, probe, "fresh_repeat")
    print("Independent empty profile", json.dumps(second, sort_keys=True), flush=True)
    saved_repeat = data.with_name(data.name + "-first-launch-repeat")
    if data.is_symlink() or saved_repeat.exists() or saved_repeat.is_symlink():
        raise ValueError("Unrecognised second profile directory")
    data.rename(saved_repeat)
    data.mkdir()
    (data / "ChromaMatter_Orca_Dev.conf").write_text(json.dumps(config, indent=4))
    report = trial([str(exe), "--no-single-instance", str(sample)], output, data, work, probe, "project")
    report["freshProfile"] = fresh
    report["freshRepeat"] = second
    print("Project launch", json.dumps(report, sort_keys=True), flush=True)
    if clean(fresh) and clean(second) and clean(report):
        # Reopen the same on-disk profile and saved layout with no file argument.
        saved_profile_cycle(report, exe, output, data, work, probe)
    return report


# The exit check is deliberately repeated on an identical saved profile as
# well as a profile written by a preceding clean reopen. Never retry into a
# pass after a failed launch. Diagnostic runs have no effect on that gate.
EXTRA_REOPENS = 9


def saved_profile_cycle(report, exe, output, data, work, probe):
    template = work / "project-settings"
    if data.is_symlink() or not data.is_dir() or template.exists():
        raise ValueError("A fresh private profile is required")
    shutil.copytree(data, template, symlinks=True)
    rows = report["profileCycle"] = []
    for number in range(EXTRA_REOPENS + 1):
        # Alternate continuous operation and a fresh copy of the profile
        # saved on project close. Keep all paths on this temporary runner.
        if number and number % 2 == 0:
            used = work / ("post-reopen-" + str(number))
            if used.exists() or data.is_symlink() or not data.is_dir():
                raise ValueError("Unexpected state after reopen")
            data.rename(used)
            shutil.copytree(template, data, symlinks=True)
        mode = "reopened" if not number else "reopened_" + str(number)
        row = trial([str(exe)], output, data, work, probe, mode)
        if number:
            rows.append(row)
        else:
            report["reopened"] = row
        print("Saved profile", mode, "exit", row.get("exit_code"), "clean", bool(clean(row)), flush=True)
        if not clean(row):
            break


def all_launches_clean(result):
    rows = result.get("profileCycle", [])
    fixed = [result, result.get("freshProfile", {}), result.get("freshRepeat", {}), result.get("reopened", {})]
    modes = ["project", "fresh", "fresh_repeat", "reopened"] + [
        "reopened_" + str(i) for i in range(1, EXTRA_REOPENS + 1)]
    return len(rows) == EXTRA_REOPENS and all(
        row.get("mode") == mode and clean(row) for row, mode in zip(fixed + rows, modes))


def replay_exit(args, env, work, probe, data):
    # After a failed gate only. Launch our own test executable as a debugger
    # child. Do not attach to another process. Use the same macOS quit request.
    # Keep just symbol names from that child; never export the debugger log.
    if len(args) != 1 or Path(args[0]).name != "Snapmaker_Orca":
        return {}
    pidfile = work / "diagnostic-child.pid"
    stream = work / "diagnostic-exit.log"
    if pidfile.exists() or stream.exists():
        return {}
    snippet = "script print(lldb.debugger.GetSelectedTarget().GetProcess().GetProcessID(), file=open(" + repr(str(pidfile)) + ", 'x'))"
    cmd = ["xcrun", "lldb", "--no-lldbinit", "--batch", "-o", "process launch --stop-at-entry",
           "-o", snippet, "-o", "continue", "-k", "thread backtrace -c 30", "-k", "quit", "--", args[0]]
    reply = {"quit": "not requested"}
    try:
        with stream.open("xb") as fd:
            proc = subprocess.Popen(cmd, env=env, stdout=fd, stderr=fd, start_new_session=True)
            try:
                for _ in range(40):
                    if proc.poll() is not None:
                        break
                    if pidfile.is_file() and pidfile.stat().st_size:
                        pid = int(pidfile.read_text().strip())
                        if 1 < pid < 1_000_000:
                            # Only after the same main-window condition was met.
                            for _ in range(12):
                                time.sleep(3)
                                if proc.poll() is not None:
                                    break
                                state = json.loads(subprocess.check_output([str(probe), str(pid)], timeout=8))
                                if main_window(state["windows"], startup(stream, data)):
                                    time.sleep(6)
                                    if proc.poll() is None:
                                        reply["quit"] = subprocess.check_output(
                                            [str(probe), str(pid), "--request-quit"], text=True, timeout=8).strip()
                                    break
                        break
                    time.sleep(.5)
                proc.wait(timeout=28)
            finally:
                if proc.poll() is None:
                    os.killpg(proc.pid, 9)
                    proc.wait(timeout=6)
        text = stream.read_text(errors="replace")
        reply["captured"] = any(reason in text for reason in ("EXC_BAD_ACCESS", "SIGSEGV", "SIGABRT"))
        reply["frames"] = [safe_frame(s) for s in re.findall(r"frame #\d+:\s*(.+)", text)[:28]]
    except (OSError, KeyError, ValueError, subprocess.SubprocessError):
        reply["incomplete"] = True
    return reply


def clean(result):
    return (result.get("mainWindowObserved") and result.get("quit") == "requested"
            and result.get("exit_code") == 0 and not result.get("startup", {}).get("errors")
            and result.get("consecutiveSamples", 0) >= 3 and result.get("extractedSignatureVerified"))


def trial(args, output, data, work, probe, mode):
    report = {"windows": [], "capture": None, "mainWindowObserved": False, "extractedSignatureVerified": True,
              "scope": "Launch of the ZIP-extracted app on hosted macOS", "mode": mode}
    env = dict(os.environ, ORCA_STARTUP_PROFILE="1", LANG="en_US.UTF-8", LC_ALL="en_US.UTF-8")
    logfile = work / (mode + ".log")
    start = time.monotonic()
    with logfile.open("wb") as log:
        app = subprocess.Popen(args, env=env, stdout=log, stderr=log)
        seen = 0
        try:
            for _ in range(15):
                time.sleep(3)
                if app.poll() is not None:
                    report["exit_code"] = app.returncode
                    break
                info = json.loads(subprocess.check_output([str(probe), str(app.pid)], timeout=8))
                report["windows"] = info["windows"]
                report["startup"] = startup(logfile, data)
                win = main_window(info["windows"], report["startup"])
                seen = seen + 1 if win else 0
                if win and "firstSeenSeconds" not in report:
                    report["firstSeenSeconds"] = round(time.monotonic() - start, 2)
                if seen >= 3 and app.poll() is None:
                    report["stableSeconds"] = round(time.monotonic() - start, 2)
                    report["mainWindowObserved"] = True
                    report["consecutiveSamples"] = seen
                    if mode != "project" or not info["canCapture"]:
                        break
                    capture = output / "MAC_WINDOW.png"
                    result = subprocess.run(["screencapture", "-x", "-o", "-l", str(win["id"]), str(capture)], timeout=12)
                    if result.returncode == 0 and capture.is_file():
                        report["capture"] = capture.name
                    break
            report["startup"] = startup(logfile, data)
            if not report["mainWindowObserved"] and app.poll() is None:
                report["timeoutSeconds"] = round(time.monotonic() - start, 2)
                # Only in the failing case. The report may include function labels
                # from this fixed list, never addresses, paths, raw logs or stacks.
                sample_path = work / (mode + "-timeout.txt")
                markers = ("GUI_App::load_language", "GUI_App::start_gateway_service",
                           "GUI_App::log_version_info", "Http::tls_global_init",
                           "AppConfig::save", "NSRunAlertPanel", "wxDialog::ShowModal",
                           "GUI_App::on_init_inner", "MainFrame::MainFrame",
                           "dispatch_sync", "semaphore_wait", "pthread_cond_wait",
                           "CFPreferences", "SecTrustEvaluate", "NSApplicationMain",
                           "CTFontManager", "CTFontDescriptor", "WebKit")
                try:
                    sample = subprocess.run(["/usr/bin/sample", str(app.pid), "1", "10",
                                             "-file", str(sample_path)], timeout=10,
                                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    if not sample.returncode and sample_path.is_file():
                        body = sample_path.read_text(errors="replace").partition("Call graph:")[2]
                        main = body.partition("Thread_")[2].partition("Thread_")[0]
                        report["startupHints"] = [name for name in markers if name in main]
                except (OSError, subprocess.SubprocessError):
                    report["startupHints"] = []
            if report["mainWindowObserved"]:
                # Ask just this test process to close normally. A modal first-use
                # prompt may defer the request. An actual crash is always fatal.
                report["quit"] = subprocess.check_output(
                    [str(probe), str(app.pid), "--request-quit"], timeout=8, text=True).strip()
                try:
                    report["exit_code"] = app.wait(timeout=22)
                    if app.returncode:
                        report["mainWindowObserved"] = False
                except subprocess.TimeoutExpired:
                    report["quit"] = "deferred"
        finally:
            if app.poll() is None:
                app.terminate()
                try:
                    app.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    app.kill()
                    app.wait(timeout=5)
    if report.get("exit_code", 0) < 0:
        report["crash"] = crash_frames(app.pid, Path(args[0]))
        if mode == "project":
            report["replay"] = debug_retry(args, env, work)
        elif mode.startswith("reopened") and report.get("quit") == "requested":
            report["replay"] = replay_exit(args, env, work, probe, data)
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
    if not all_launches_clean(result):
        raise SystemExit("Every fresh, project and saved-profile launch must show the editor and exit normally")
