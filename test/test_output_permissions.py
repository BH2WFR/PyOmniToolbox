"""Check configuration and output permissions in isolated user directories."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from utils import ConfigStore, Paths, Pdf
from utils.config import _ConfigUser


class OutputPermissionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(ConfigStore, "user_home", return_value=self.home))

    @unittest.skipUnless(sys.platform == "win32", "Windows access rules")
    def test_migration_and_replacement_inherit_like_ordinary_creation(self) -> None:
        import pymupdf
        import win32security as security

        def acl(path: Path) -> str:
            info = security.DACL_SECURITY_INFORMATION
            descriptor = security.GetFileSecurity(str(path), info)
            return security.ConvertSecurityDescriptorToStringSecurityDescriptor(descriptor, 1, info)

        # A TemporaryDirectory itself has the restrictive ACL we want to detect.
        subprocess.run(["icacls", self.home, "/reset"], check=True, stdout=subprocess.DEVNULL)
        old = self.home / ".config" / "PersonalScripts"
        old.mkdir(parents=True)
        reference = old / "config.yaml"
        reference.write_text("value: 1\n", encoding="utf-8")
        store = ConfigStore()
        self.assertIsNotNone(store.copy_legacy_directory())
        self.assertEqual(acl(store.directory()), acl(old))
        self.assertEqual(acl(store.path), acl(reference))
        store.update({"value": 2})
        self.assertEqual(acl(store.path), acl(reference))
        self.assertEqual(acl(store.path.with_suffix(".yaml.lock")), acl(reference))

        output = self.home / "result.pdf"
        with pymupdf.open() as document:
            document.new_page()
            Pdf.save_new(document, output)
            original = acl(output)
            Pdf.save_new(document, output, overwrite=True)
        self.assertEqual(acl(output), original)

    def test_sudo_assigns_only_new_files_to_the_invoker(self) -> None:
        user = _ConfigUser(self.home, 501, 20, "user")
        for system in ("linux", "darwin"):
            path = self.home / system
            with (self.subTest(system=system), patch.object(sys, "platform", system),
                  patch.object(os, "geteuid", return_value=0, create=True),
                  patch.object(_ConfigUser, "sudo_invoker", return_value=user),
                  patch.object(os, "fchown", create=True) as assign):
                with open(path, "xb", opener=Paths.output_opener) as stream:
                    assign.assert_called_once_with(stream.fileno(), user.uid, -1)
                    stream.write(b"first")
                with self.assertRaises(FileExistsError):
                    open(path, "xb", opener=Paths.output_opener)
                self.assertEqual(path.read_bytes(), b"first")
                with open(path, "wb", opener=Paths.output_opener) as stream:
                    stream.write(b"second")
                self.assertEqual(path.read_bytes(), b"second")
                self.assertEqual(assign.call_count, 1)

    def test_sudo_output_is_writable_after_publication(self) -> None:
        if sys.platform == "win32" or os.geteuid() != 0:
            self.skipTest("requires a POSIX root process")
        import pwd

        account = pwd.getpwnam("nobody")
        user = _ConfigUser(self.home, account.pw_uid, account.pw_gid, account.pw_name)
        os.chown(self.home, user.uid, user.gid)
        output = self.home / "result"
        with (patch.object(_ConfigUser, "sudo_invoker", return_value=user),
              Paths.staging_directory(self.home, "test") as stage):
            with open(stage / "result", "xb", opener=Paths.output_opener) as stream:
                stream.write(b"initial")
            (stage / "result").replace(output)
        self.assertEqual(output.stat().st_uid, user.uid)
        user.run(["/bin/sh", "-ec", 'test -r "$1" && echo updated > "$1"', "check", str(output)])
        self.assertEqual(output.read_bytes(), b"updated\n")
