import unittest
from decimal import Decimal

from claims.amounts import InvalidAmount, parse_amount, validate_amount


class ParseAmountTest(unittest.TestCase):
    def test_plain(self):
        self.assertEqual(parse_amount("1000.50"), Decimal("1000.50"))

    def test_invalid(self):
        with self.assertRaises(InvalidAmount):
            parse_amount("abc")


class ValidateAmountTest(unittest.TestCase):
    def test_negative(self):
        with self.assertRaises(InvalidAmount):
            validate_amount(Decimal("-1"))

    def test_above_limit(self):
        with self.assertRaises(InvalidAmount):
            validate_amount(Decimal("2000000"))

    def test_accepts_normal_amount(self):
        self.assertEqual(validate_amount(Decimal("500")), Decimal("500"))


if __name__ == "__main__":
    unittest.main()
