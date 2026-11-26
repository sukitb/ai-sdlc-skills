from datetime import date


def format_date(d: date) -> str:
    return d.isoformat()


def render_row(claim: dict) -> str:
    return f"{claim['id']} | {format_date(claim['opened'])} | {claim['status']} | {claim['amount']}"


def render(claims: list[dict]) -> str:
    header = "ID | Opened | Status | Amount"
    return "\n".join([header, *(render_row(c) for c in claims)])
