from decimal import Decimal, InvalidOperation

LIMIT = Decimal("1000000")


class InvalidAmount(ValueError):
    pass


def parse_amount(text: str) -> Decimal:
    try:
        return Decimal(text.strip())
    except InvalidOperation as exc:
        raise InvalidAmount(f"Invalid amount: {text!r}") from exc


def validate_amount(amount: Decimal) -> Decimal:
    if amount < 0:
        raise InvalidAmount("Amount cannot be negative")
    if amount >= LIMIT:
        raise InvalidAmount("Amount exceeds 1,000,000; refer to a senior handler")
    return amount
