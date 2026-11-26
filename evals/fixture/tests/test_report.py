import unittest
from datetime import date
from decimal import Decimal

from claims.report import format_date, render


class ReportTest(unittest.TestCase):
    def test_format_date(self):
        self.assertEqual(format_date(date(2026, 3, 4)), "2026-03-04")

    def test_render(self):
        claims = [{"id": "C1", "opened": date(2026, 3, 4), "status": "open", "amount": Decimal("10.00")}]
        self.assertEqual(render(claims).splitlines()[1], "C1 | 2026-03-04 | open | 10.00")


if __name__ == "__main__":
    unittest.main()
