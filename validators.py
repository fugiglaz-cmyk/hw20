"""Input validation helpers."""
from datetime import date


def validate_amount(value: str) -> float:
    """Return a positive monetary amount."""
    try:
        amount = float(value.replace(",", "."))
    except (TypeError, ValueError) as exc:
        raise ValueError("Сума має бути числом.") from exc
    if amount <= 0:
        raise ValueError("Сума повинна бути більшою за нуль.")
    return round(amount, 2)


def validate_date(value: str) -> str:
    """Validate and return a date in YYYY-MM-DD format."""
    try:
        parsed = date.fromisoformat(value)
    except (TypeError, ValueError) as exc:
        raise ValueError("Дата має бути у форматі РРРР-ММ-ДД.") from exc
    return parsed.isoformat()


def validate_text(value: str, field_name: str) -> str:
    """Validate non-empty text."""
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"Поле «{field_name}» не може бути порожнім.")
    return cleaned
