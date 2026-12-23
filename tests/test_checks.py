"""Unit tests for ADB / Fastboot output parsers and udev detection."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from mi_bl_helper.checks import (
    check_linux_udev_rules,
    parse_adb_devices,
    parse_fastboot_devices,
    parse_fastboot_getvar,
    parse_getprop_output,
)


class TestChecksParsers(unittest.TestCase):
    def test_parse_adb_devices(self) -> None:
        output = (
            "* daemon not running; starting now at tcp:5037\n"
            "List of devices attached\n"
            "12345678\tdevice\n"
            "abcdef01\tunauthorized\n"
            "\n"
        )
        self.assertEqual(
            parse_adb_devices(output),
            [("12345678", "device"), ("abcdef01", "unauthorized")],
        )

    def test_parse_fastboot_devices(self) -> None:
        output = "12345678\tfastboot\n"
        self.assertEqual(parse_fastboot_devices(output), [("12345678", "fastboot")])

    def test_parse_fastboot_getvar(self) -> None:
        stderr = "unlocked: no\nFinished. Total time: 0.002s\n"
        self.assertEqual(parse_fastboot_getvar(stderr, "unlocked"), "no")
        self.assertIsNone(parse_fastboot_getvar(stderr, "anti"))

    def test_parse_getprop_output(self) -> None:
        output = (
            "[ro.product.brand]: [Xiaomi]\n"
            "[ro.product.device]: [dipper]\n"
            "[ro.boot.flash.locked]: [1]\n"
            "malformed line\n"
        )
        props = parse_getprop_output(output)
        self.assertEqual(props["ro.product.brand"], "Xiaomi")
        self.assertEqual(props["ro.product.device"], "dipper")
        self.assertEqual(props["ro.boot.flash.locked"], "1")
        self.assertEqual(len(props), 3)

    def test_check_linux_udev_rules(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            self.assertFalse(check_linux_udev_rules([tmp_path]))
            rule = tmp_path / "99-custom.rules"
            rule.write_text('SUBSYSTEM=="usb", ATTR{idVendor}=="2717", MODE="0666"\n', encoding="utf-8")
            self.assertTrue(check_linux_udev_rules([tmp_path]))


if __name__ == "__main__":
    unittest.main()
