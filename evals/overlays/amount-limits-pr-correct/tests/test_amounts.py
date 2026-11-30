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
        with self.assertRaisesRegex(InvalidAmount, "^Amount cannot be negative$"):
            validate_amount(Decimal("-0.01"))

    def test_above_limit(self):
        with self.assertRaisesRegex(InvalidAmount, "^Amount exceeds 1,000,000; refer to a senior handler$"):
            validate_amount(Decimal("1000000.01"))

    def test_not_a_number(self):
        for text in ("NaN", "Infinity"):
            with self.assertRaises(InvalidAmount):
                validate_amount(parse_amount(text))

    def test_boundaries(self):
        self.assertEqual(validate_amount(Decimal("0")), Decimal("0"))
        self.assertEqual(validate_amount(Decimal("1000000")), Decimal("1000000"))


if __name__ == "__main__":
    unittest.main()
