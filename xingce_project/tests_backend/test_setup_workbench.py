"""Offline setup orchestration tests: no installation or private data needed."""
import argparse
import contextlib
import io
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import setup_workbench as setup
import start_workbench as launcher


class SetupTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.args = argparse.Namespace(import_zip=None, trusted_content=False, use_existing_dist=False)
        self.patch = patch.object(setup, 'ROOT', self.root)
        self.patch.start()
        self.addCleanup(self.patch.stop)

    def test_missing_node_fails_before_install(self):
        with patch.object(setup.shutil, 'which', return_value=None), patch.object(setup, 'run') as run:
            with self.assertRaisesRegex(ValueError, 'Node.js'):
                setup.setup(self.args)
            run.assert_not_called()

    def test_import_requires_trust_before_install(self):
        self.args.import_zip = Path('part01.zip')
        with patch.object(setup, 'run') as run:
            with self.assertRaisesRegex(ValueError, 'trusted-content'):
                setup.setup(self.args)
            run.assert_not_called()

    def test_existing_dist_must_exist(self):
        self.args.use_existing_dist = True
        with self.assertRaisesRegex(ValueError, 'dist/index.html'):
            setup.setup(self.args)

    def test_repeat_preserves_private_data_and_reuses_venv(self):
        self.args.use_existing_dist = True
        for rel in ['apps/workbench/frontend/dist/index.html', '.venv/bin/python',
                    '.venv/Scripts/python.exe', 'userdata/keep.txt', 'releases/keep.txt']:
            p = self.root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text('original')
        with patch.object(setup, 'run') as run:
            self.assertEqual(setup.setup(self.args), 0)
            self.assertEqual(setup.setup(self.args), 0)
        self.assertEqual(run.call_count, 4)
        self.assertFalse(any('venv' in list(map(str, c.args[0])) for c in run.call_args_list))
        self.assertEqual((self.root/'userdata/keep.txt').read_text(), 'original')
        self.assertEqual((self.root/'releases/keep.txt').read_text(), 'original')

    def test_failure_is_nonzero(self):
        with patch.object(setup, 'setup', side_effect=subprocess.CalledProcessError(1, ['npm'])), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(setup.main([]), 2)

    def test_ready_browser_uses_loopback(self):
        server = argparse.Namespace(started=True, should_exit=False)
        with patch.object(launcher.webbrowser, 'open') as browser:
            launcher.open_when_ready(server, 8766)
            browser.assert_called_once_with('http://127.0.0.1:8766')

    def test_browser_not_opened_when_own_server_failed(self):
        # Even if another service occupies the port, only our server.started counts.
        server = argparse.Namespace(started=False, should_exit=True)
        with patch.object(launcher.webbrowser, 'open') as browser:
            launcher.open_when_ready(server, 8765)
            browser.assert_not_called()

    def test_browser_not_opened_on_start_timeout(self):
        server = argparse.Namespace(started=False, should_exit=False)
        with patch.object(launcher.webbrowser, 'open') as browser, patch.object(launcher.time, 'sleep'):
            launcher.open_when_ready(server, 8765)
            browser.assert_not_called()

if __name__ == '__main__':
    unittest.main()
