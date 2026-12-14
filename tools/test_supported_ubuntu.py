#!/usr/bin/env python3
"""Check the host the platform accepts: Ubuntu 24.04 or 26.04 on arm64 or amd64.

Every place that refuses a host before anything is installed must accept the
same releases: the two platform playbooks' asserts and the SSH installer's
check of /etc/os-release."""
from __future__ import annotations

import pathlib
import re
import subprocess
import unittest

import jinja2
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
PLAYBOOKS = [ROOT / "deploy/platform/bootstrap.yml", ROOT / "deploy/platform/configure.yml"]
INSTALLER = ROOT / "tools/install-to-node.sh"

SUPPORTED = [("24.04", "x86_64"), ("24.04", "aarch64"), ("26.04", "x86_64"), ("26.04", "aarch64")]
REFUSED = [("22.04", "x86_64"), ("25.10", "aarch64"), ("26.10", "x86_64"), ("24.04", "armv7l")]


def host_asserts(path: pathlib.Path) -> list[str]:
    """The `that` list of the play's assert on ansible_distribution_version."""
    for task in yaml.safe_load(path.read_text(encoding="utf-8"))[0]["tasks"]:
        that = (task.get("ansible.builtin.assert") or {}).get("that") or []
        if any("ansible_distribution_version" in t for t in that):
            return that
    raise AssertionError(f"{path.name} has no assert on ansible_distribution_version")


def accepts(that: list[str], version: str, arch: str) -> bool:
    env = jinja2.Environment()
    facts = {
        "ansible_distribution": "Ubuntu",
        "ansible_distribution_version": version,
        "ansible_architecture": arch,
    }
    return all(env.compile_expression(t)(**facts) for t in that)


def installer_os_check() -> str:
    """The remote command install-to-node.sh runs to check the node's release."""
    text = INSTALLER.read_text(encoding="utf-8")
    match = re.search(r"'(test -r /etc/os-release[^']*)'", text)
    if not match:
        raise AssertionError("install-to-node.sh has no /etc/os-release check")
    return match.group(1)


class SupportedUbuntuTests(unittest.TestCase):
    def test_playbooks_accept_24_04_and_26_04_on_both_architectures(self):
        for path in PLAYBOOKS:
            that = host_asserts(path)
            for version, arch in SUPPORTED:
                with self.subTest(playbook=path.name, version=version, arch=arch):
                    self.assertTrue(accepts(that, version, arch))
            for version, arch in REFUSED:
                with self.subTest(playbook=path.name, version=version, arch=arch, refused=True):
                    self.assertFalse(accepts(that, version, arch))

    def test_playbook_refusals_name_both_releases(self):
        for path in PLAYBOOKS:
            text = path.read_text(encoding="utf-8")
            with self.subTest(playbook=path.name):
                self.assertRegex(text, r"fail_msg: .*Ubuntu 24\.04 or 26\.04")

    def test_installer_accepts_the_same_releases(self):
        # Only the release part of the check: stub sudo and the commands it looks for.
        check = installer_os_check()
        release = check.split("&& sudo -n true")[0]
        for version, accepted in [("24.04", True), ("26.04", True), ("22.04", False), ("25.10", False)]:
            with self.subTest(version=version):
                script = f"ID=ubuntu; VERSION_ID={version}; " + release.replace(
                    "test -r /etc/os-release && . /etc/os-release && ", ""
                )
                rc = subprocess.run(["bash", "-c", script], check=False).returncode
                self.assertEqual(rc == 0, accepted, script)


if __name__ == "__main__":
    unittest.main()
