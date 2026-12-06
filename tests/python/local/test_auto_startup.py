"""Запуск после восстановления, без GUI и настоящих установок в тестах."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from local_mode.instance import SingleInstance, is_running
from local_mode import launch as launch_local


class AutoStartupTests(unittest.TestCase):
    def test_running_instance_is_detected_without_gui(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            self.assertFalse(is_running(root))
            with SingleInstance(root) as owned:
                self.assertTrue(owned)
                self.assertTrue(is_running(root))
            self.assertFalse(is_running(root))

    def test_running_agent_skips_repair_and_application_import(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(launch_local, "ROOT", Path(folder)), patch("local_mode.instance.is_running", return_value=True), patch("local_mode.setup_state.check_environment") as repair:
            self.assertEqual(launch_local.main(), 0)
            repair.assert_not_called()

    def test_repaired_environment_relaunches_with_original_arguments(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(launch_local, "ROOT", Path(folder)), patch("local_mode.instance.is_running", return_value=False), patch("local_mode.setup_state.check_environment", return_value=True), patch.object(launch_local.subprocess, "Popen") as start, patch.object(sys, "argv", ["local_mode.launch.py", "--model", "gemini-3.5-flash-lite"]):
            self.assertEqual(launch_local.main(), 0)
            args = start.call_args.args[0]
            self.assertEqual(args[-2:], ["--model", "gemini-3.5-flash-lite"])
            self.assertEqual(args[0], sys.executable)
            self.assertEqual(start.call_args.kwargs["creationflags"], subprocess.CREATE_NO_WINDOW)
            self.assertEqual(args[3:5], ["-m", "local_mode.launch"])

    def test_ready_environment_continues_to_application(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(launch_local, "ROOT", Path(folder)), patch("local_mode.instance.is_running", return_value=False), patch("local_mode.setup_state.check_environment", return_value=False), patch("local_mode.cli.main", return_value=0) as run, patch.object(launch_local.subprocess, "Popen") as start, patch.object(sys, "argv", ["local_mode.launch.py", "--model", "gemini-3.5-flash-lite"]):
            self.assertEqual(launch_local.main(), 0)
            run.assert_called_once_with(["--model", "gemini-3.5-flash-lite"])
            start.assert_not_called()

    def test_two_processes_only_repair_once(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "requirements").mkdir()
            (root / "requirements/full.lock.txt").write_text("fixture==1")
            (root / "tools").mkdir()
            (root / "tools/setup_local.ps1").write_text("# fixture")
            (root / "model.bin").write_bytes(b"model")
            child = root / "check.py"
            child.write_text("""from pathlib import Path
import sys, time
sys.path.insert(0, str(Path.cwd()))
from local_mode import setup_state
root=Path(sys.argv[1])
setup_state.MODEL_FILES=("model.bin",)
def repair(root):
    with (root/"repairs.txt").open("a") as stream:
        stream.write("repair\\n")
    time.sleep(0.3)
    setup_state.record(root)
setup_state._run_repair=repair
setup_state.check_environment(root)
""")
            children = [subprocess.Popen([sys.executable, str(child), str(root)], cwd=Path(__file__).resolve().parents[3],
                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW) for _ in range(2)]
            try:
                for process in children:
                    stdout, stderr = process.communicate(timeout=20)
                    self.assertEqual(process.returncode, 0, stderr.decode(errors="replace"))
                self.assertEqual((root / "repairs.txt").read_text().count("repair"), 1)
            finally:
                for process in children:
                    if process.poll() is None:
                        process.terminate()
                        process.wait(timeout=5)


def test_startup_log_failure_still_reports_a_visible_error(tmp_path):
    from unittest.mock import Mock
    (tmp_path / "data").write_text("owned blocking file")
    report = Mock()
    with patch.object(launch_local, "ROOT", tmp_path), patch.object(launch_local, "_show_startup_error", report):
        assert launch_local.main() == 1
    assert "Startup diagnostics could not be written" in report.call_args.args[1]


def test_cli_argument_failure_is_reported_after_preserving_usage(tmp_path):
    from unittest.mock import Mock
    report = Mock()
    def usage(_):
        print("Owned argument usage", file=sys.stderr)
        raise SystemExit(2)
    with patch.object(launch_local, "ROOT", tmp_path), patch("local_mode.instance.is_running", return_value=False), patch("local_mode.setup_state.check_environment", return_value=False), patch("local_mode.cli.main", side_effect=usage), patch.object(launch_local, "_show_startup_error", report), patch.object(sys, "argv", ["local_mode.launch.py", "--owned-invalid"]):
        assert launch_local.main() == 2
    assert "Owned argument usage" in (tmp_path / "data/logs/startup.log").read_text()
    report.assert_called_once_with(tmp_path / "data/logs/startup.log")


def test_startup_application_failure_is_logged_and_reported(tmp_path):
    from unittest.mock import Mock
    report = Mock()
    with patch.object(launch_local, "ROOT", tmp_path), patch("local_mode.instance.is_running", return_value=False), patch("local_mode.setup_state.check_environment", return_value=False), patch("local_mode.cli.main", side_effect=RuntimeError("Owned startup failure")), patch.object(launch_local, "_show_startup_error", report), patch.object(sys, "argv", ["local_mode.launch.py", "--model", "gemini-3.5-flash-lite"]):
        assert launch_local.main() == 1
    assert "Owned startup failure" in (tmp_path / "data/logs/startup.log").read_text()
    report.assert_called_once_with(tmp_path / "data/logs/startup.log")


def test_successful_cli_exit_does_not_show_failure(tmp_path):
    from unittest.mock import Mock
    report = Mock()
    with patch.object(launch_local, "ROOT", tmp_path), patch("local_mode.instance.is_running", return_value=False), patch("local_mode.setup_state.check_environment", return_value=False), patch("local_mode.cli.main", side_effect=SystemExit(0)), patch.object(launch_local, "_show_startup_error", report), patch.object(sys, "argv", ["local_mode.launch.py", "--help"]):
        assert launch_local.main() == 0
    report.assert_not_called()


def test_retired_remote_startup_option_opens_desktop_without_cli(tmp_path):
    with patch.object(launch_local, "ROOT", tmp_path), patch("local_mode.instance.is_running", return_value=False), patch("local_mode.setup_state.check_environment", return_value=False), patch("local_mode.desktop_launch.launch", return_value=0) as launch, patch("local_mode.cli.main") as run, patch.object(sys, "argv", ["local_mode.launch.py", "--remote"]):
        assert launch_local.main() == 0
        launch.assert_called_once_with(tmp_path)
        run.assert_not_called()


def test_repair_drops_retired_option_but_preserves_other_arguments(tmp_path):
    with patch.object(launch_local, "ROOT", tmp_path), patch("local_mode.instance.is_running", return_value=False), patch("local_mode.setup_state.check_environment", return_value=True), patch.object(launch_local.subprocess, "Popen") as start, patch.object(sys, "argv", ["local_mode.launch.py", "--remote", "--model", "gemini-3.5-flash-lite"]):
        assert launch_local.main() == 0
        arguments = start.call_args.args[0]
        assert arguments[-2:] == ["--model", "gemini-3.5-flash-lite"]
        assert "--remote" not in arguments
