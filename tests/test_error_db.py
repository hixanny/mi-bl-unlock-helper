"""Unit tests for offline error code lookup."""

from __future__ import annotations

import unittest

from mi_bl_helper.error_db import ERROR_ENTRIES, search_errors


class TestErrorDb(unittest.TestCase):
    def test_empty_query_returns_all(self) -> None:
        self.assertEqual(len(search_errors("")), len(ERROR_ENTRIES))

    def test_search_by_code(self) -> None:
        results = search_errors("20045")
        self.assertTrue(any(e.code == "20045" for e in results))

    def test_search_by_keyword_case_insensitive(self) -> None:
        results = search_errors("SHUTDOWN")
        self.assertTrue(any(e.code == "USB_SHUTDOWN" for e in results))

    def test_search_no_match(self) -> None:
        self.assertEqual(search_errors("zzz_nonexistent_code_999"), [])


if __name__ == "__main__":
    unittest.main()
