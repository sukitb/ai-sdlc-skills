import unittest
from datetime import date
from decimal import Decimal

from claims.amounts import InvalidAmount
from claims.export import export_csv
from claims.store import add_claim, connect, list_claims


class StoreTest(unittest.TestCase):
    def test_roundtrip_and_export(self):
        conn = connect()
        add_claim(conn, "C1", date(2026, 3, 4), "open", Decimal("10.00"))
        claims = list_claims(conn)
        self.assertEqual(claims[0]["amount"], Decimal("10.00"))
        self.assertEqual(export_csv(claims).splitlines(), ["id,opened,status,amount", "C1,2026-03-04,open,10.00"])

    def test_rejected_amount_not_saved(self):
        conn = connect()
        with self.assertRaises(InvalidAmount):
            add_claim(conn, "C2", date(2026, 3, 4), "open", Decimal("-5"))
        self.assertEqual(list_claims(conn), [])


if __name__ == "__main__":
    unittest.main()
