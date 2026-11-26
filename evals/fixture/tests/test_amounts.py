import unittest
from decimal import Decimal

from claims.amounts import InvalidAmount, parse_amount


class ParseAmountTest(unittest.TestCase):
    def test_plain(self):
        self.assertEqual(parse_amount("1000.50"), Decimal("1000.50"))

    def test_invalid(self):
        with self.assertRaises(InvalidAmount):
            parse_amount("abc")


if __name__ == "__main__":
    unittest.main()
