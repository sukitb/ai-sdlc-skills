"""Nightly CSV export consumed by the finance team. Column order is a contract."""
import csv
import io

COLUMNS = ["id", "opened", "status", "amount"]


def export_csv(claims: list[dict]) -> str:
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(COLUMNS)
    for c in claims:
        writer.writerow([c["id"], c["opened"].isoformat(), c["status"], str(c["amount"])])
    return out.getvalue()
