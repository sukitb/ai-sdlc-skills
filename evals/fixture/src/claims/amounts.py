from decimal import Decimal, InvalidOperation


class InvalidAmount(ValueError):
    pass


def parse_amount(text: str) -> Decimal:
    try:
        return Decimal(text.strip())
    except InvalidOperation as exc:
        raise InvalidAmount(f"Invalid amount: {text!r}") from exc
