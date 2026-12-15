"""Validation and formatting helper functions for user inputs."""

from datetime import datetime


def format_currency(amount: float) -> str:
    """Format a numeric amount as a German currency string (e.g. '1.299,50 EUR')."""
    formatted = f"{amount:,.2f}"
    # Swap US thousands/decimal separators to German style
    formatted = formatted.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{formatted} €"


def validate_required_text(value: str, field_label: str) -> tuple[bool, str]:
    """Check that a text field is not empty after trimming whitespace."""
    if not value.strip():
        return False, f"Bitte füllen Sie das Feld '{field_label}' aus."
    return True, ""


def validate_email(email: str) -> tuple[bool, str]:
    """Perform a simple plausibility check on an email address."""
    cleaned = email.strip()
    if not cleaned:
        return False, "Bitte geben Sie eine E-Mail-Adresse ein."
    if " " in cleaned or "@" not in cleaned:
        return False, "Bitte geben Sie eine gültige E-Mail-Adresse ein (z. B. name@beispiel.de)."

    local_part, _, domain_part = cleaned.partition("@")
    if not local_part or "." not in domain_part or domain_part.startswith(".") or domain_part.endswith("."):
        return False, "Bitte geben Sie eine gültige E-Mail-Adresse ein (z. B. name@beispiel.de)."
    return True, ""


def validate_phone(phone: str) -> tuple[bool, str]:
    """Check that a phone number contains valid characters and enough digits."""
    cleaned = phone.strip()
    if not cleaned:
        return False, "Bitte geben Sie eine Telefonnummer ein."

    allowed_chars = set("0123456789+-/ ()")
    digit_count = 0
    for character in cleaned:
        if character not in allowed_chars:
            return False, "Die Telefonnummer enthält ungültige Zeichen."
        if character.isdigit():
            digit_count += 1

    if digit_count < 5:
        return False, "Die Telefonnummer muss mindestens 5 Ziffern enthalten."
    return True, ""


def parse_positive_float(raw_value: str, field_label: str) -> tuple[bool, float, str]:
    """Parse a positive decimal number (accepting both comma and dot)."""
    cleaned = raw_value.strip().replace(",", ".")
    if not cleaned:
        return False, 0.0, f"Bitte geben Sie einen Wert für '{field_label}' ein."
    try:
        parsed_value = float(cleaned)
    except ValueError:
        return False, 0.0, f"'{field_label}' muss eine gültige Zahl sein (z. B. 19,99)."

    if parsed_value <= 0:
        return False, 0.0, f"'{field_label}' muss größer als 0 sein."
    return True, round(parsed_value, 2), ""


def parse_integer(raw_value: str, field_label: str, minimum: int = 0) -> tuple[bool, int, str]:
    """Parse an integer value and enforce a minimum bound."""
    cleaned = raw_value.strip()
    if not cleaned:
        return False, 0, f"Bitte geben Sie einen Wert für '{field_label}' ein."
    try:
        parsed_value = int(cleaned)
    except ValueError:
        return False, 0, f"'{field_label}' muss eine ganze Zahl sein."

    if parsed_value < minimum:
        return False, 0, f"'{field_label}' darf nicht kleiner als {minimum} sein."
    return True, parsed_value, ""


def validate_date_iso(date_text: str) -> tuple[bool, str]:
    """Validate a date string in YYYY-MM-DD format."""
    cleaned = date_text.strip()
    if not cleaned:
        return False, "Bitte geben Sie ein Bestelldatum ein (JJJJ-MM-TT)."
    try:
        datetime.strptime(cleaned, "%Y-%m-%d")
    except ValueError:
        return False, "Ungültiges Datum. Bitte verwenden Sie das Format JJJJ-MM-TT (z. B. 2026-12-15)."
    return True, ""


def validate_customer_fields(
    customer_number: str,
    first_name: str,
    last_name: str,
    address: str,
    email: str,
    phone: str,
) -> tuple[bool, str]:
    """Validate all required fields of a customer record."""
    required_checks = (
        (customer_number, "Kundennummer"),
        (first_name, "Vorname"),
        (last_name, "Nachname"),
        (address, "Anschrift"),
    )
    for value, label in required_checks:
        is_valid, error_message = validate_required_text(value, label)
        if not is_valid:
            return False, error_message

    is_email_valid, email_error = validate_email(email)
    if not is_email_valid:
        return False, email_error

    is_phone_valid, phone_error = validate_phone(phone)
    if not is_phone_valid:
        return False, phone_error

    return True, ""


def validate_article_fields(
    article_number: str,
    name: str,
    price_text: str,
    stock_text: str,
) -> tuple[bool, float, int, str]:
    """Validate all required fields of an article record and return parsed values."""
    for value, label in ((article_number, "Artikelnummer"), (name, "Artikelbezeichnung")):
        is_valid, error_message = validate_required_text(value, label)
        if not is_valid:
            return False, 0.0, 0, error_message

    is_price_valid, parsed_price, price_error = parse_positive_float(price_text, "Einzelpreis")
    if not is_price_valid:
        return False, 0.0, 0, price_error

    is_stock_valid, parsed_stock, stock_error = parse_integer(stock_text, "Lagerbestand", minimum=0)
    if not is_stock_valid:
        return False, 0.0, 0, stock_error

    return True, parsed_price, parsed_stock, ""
