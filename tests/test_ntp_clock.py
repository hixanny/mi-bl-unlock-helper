"""Unit tests for SNTP packet parsing and Beijing Time countdown math."""

from __future__ import annotations

import datetime as dt
import struct
import unittest

from mi_bl_helper.ntp_clock import (
    NTP_EPOCH_DELTA,
    format_duration,
    parse_ntp_packet,
    seconds_until_next_cst_midnight,
)


class TestNtpClock(unittest.TestCase):
    def test_parse_ntp_packet_valid(self) -> None:
        unix_sec = 1700000000
        frac = 2 ** 31  # 0.5 seconds
        words = [0] * 12
        words[10] = unix_sec + NTP_EPOCH_DELTA
        words[11] = frac
        packet = struct.pack("!12I", *words)
        parsed = parse_ntp_packet(packet)
        self.assertAlmostEqual(parsed, unix_sec + 0.5, places=6)

    def test_parse_ntp_packet_too_short(self) -> None:
        with self.assertRaises(ValueError):
            parse_ntp_packet(b"\x00" * 16)

    def test_seconds_until_next_cst_midnight(self) -> None:
        # 2026-12-22 15:00:00 UTC == 2026-12-22 23:00:00 UTC+8
        now_utc = dt.datetime(2026, 12, 22, 15, 0, 0, tzinfo=dt.timezone.utc)
        target, remaining = seconds_until_next_cst_midnight(now_utc)
        self.assertEqual(target.year, 2026)
        self.assertEqual(target.month, 12)
        self.assertEqual(target.day, 23)
        self.assertEqual(target.hour, 0)
        self.assertEqual(target.minute, 0)
        self.assertAlmostEqual(remaining, 3600.0, places=3)

    def test_format_duration(self) -> None:
        self.assertEqual(format_duration(3661), "01:01:01")
        self.assertEqual(format_duration(-5), "00:00:00")


if __name__ == "__main__":
    unittest.main()
