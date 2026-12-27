"""Contract tests for the hosted saved-profile check. No application launches."""
from pathlib import Path
import copy
import json
import tempfile
import unittest
from unittest.mock import patch

import observe_window as test


def observed(mode):
    return dict(mode=mode, startup=dict(errors=[]), quit="requested", exit_code=0,
                mainWindowObserved=True, consecutiveSamples=3, extractedSignatureVerified=True)


class CloseTests(unittest.TestCase):
    def attempt(self, fail=0):
        data_seen = []
        result = dict(observed("project"), freshProfile=observed("fresh"), freshRepeat=observed("fresh_repeat"))

        def reopen(args, output, data, work, probe, mode):
            data_seen.append((data / "layout").read_text())
            (data / "layout").write_text("second")
            record = observed(mode)
            if len(data_seen) == fail:
                record["exit_code"] = -11
            return record

        with tempfile.TemporaryDirectory() as folder, patch.object(test, "trial", reopen):
            root = Path(folder)
            data = root / "settings"
            data.mkdir()
            (data / "layout").write_text("from project")
            with patch("builtins.print"):
                test.saved_profile_cycle(result, root / "app", root, data, root, root / "tool")
        return result, data_seen

    def test_repeat_and_reset(self):
        result, inputs = self.attempt()
        self.assertTrue(test.all_launches_clean(result))
        self.assertEqual(inputs, ["from project", "second"] * 5)

    def test_fail_closed(self):
        for i in range(1, 11):
            result, inputs = self.attempt(i)
            self.assertEqual(len(inputs), i)
            self.assertFalse(test.all_launches_clean(result))

    def test_invalid_record(self):
        good, _ = self.attempt()
        for field, value in [("quit", "deferred"), ("mainWindowObserved", False), ("exit_code", -11),
                             ("startup", {"errors": ["bad settings"]}), ("mode", "fresh"),
                             ("consecutiveSamples", 2), ("extractedSignatureVerified", False)]:
            result = copy.deepcopy(good)
            result["profileCycle"][4][field] = value
            self.assertFalse(test.all_launches_clean(result))
        good["profileCycle"].pop()
        self.assertFalse(test.all_launches_clean(good))

    def test_match_only_test_process(self):
        with tempfile.TemporaryDirectory() as d, patch.object(Path, "home", return_value=Path(d)):
            reports = Path(d) / "Library/Logs/DiagnosticReports/Retired"
            reports.mkdir(parents=True)
            info = dict(pid=8320, procName="Snapmaker_Orca", faultingThread=0,
                        threads=[dict(frames=[dict(imageIndex=0, symbol="Example::Close()", imageOffset=32)])],
                        usedImages=[dict(name="Snapmaker_Orca")])
            file = reports / "Snapmaker_Orca-1.ips"
            for header in ["", "{}\n"]:
                file.write_text(header + json.dumps(info))
                result = test.crash_frames(8320, Path("Snapmaker_Orca"))
                self.assertEqual(result["frames"], [["Snapmaker_Orca", "Example::Close", 32]])
            with patch.object(test.time, "sleep"):
                self.assertEqual(test.crash_frames(50, Path("Snapmaker_Orca")), {})
                self.assertEqual(test.crash_frames(8320, Path("unrelated")), {})


if __name__ == "__main__":
    unittest.main()
