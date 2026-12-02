"""Input validation helpers returning clear per-field error messages."""

import re
from datetime import date

from models import PersonInput

PHONE_PATTERN = re.compile(r"^\+?[\d\s().-]{7,25}$")

REQUIRED_LABELS = {
    "name": "Full name",
    "street": "Street address",
    "city": "City",
    "state": "State / Region",
    "country": "Country",
}


def validate_person_form(raw: dict[str, str]) -> tuple[PersonInput | None, dict[str, str]]:
    """Validate raw form strings; return (PersonInput, {}) or (None, field_errors)."""
    errors: dict[str, str] = {}
    cleaned: dict[str, str] = {}

    for field, label in REQUIRED_LABELS.items():
        value = (raw.get(field) or "").strip()
        if not value:
            errors[field] = f"{label} is required."
        else:
            cleaned[field] = value

    tel = (raw.get("telephone") or "").strip()
    digits = [ch for ch in tel if ch.isdigit()]
    if not tel:
        errors["telephone"] = "Telephone is required."
    elif not PHONE_PATTERN.match(tel) or not (7 <= len(digits) <= 15):
        errors["telephone"] = "Enter a valid phone number (7–15 digits)."

    bday_raw = (raw.get("birthday") or "").strip()
    parsed_bday: date | None = None
    if not bday_raw:
        errors["birthday"] = "Birthday is required (YYYY-MM-DD)."
    else:
        try:
            parsed_bday = date.fromisoformat(bday_raw)
            if parsed_bday > date.today():
                errors["birthday"] = "Birthday cannot be in the future."
        except ValueError:
            errors["birthday"] = "Use YYYY-MM-DD format (e.g. 1990-05-14)."

    if errors or parsed_bday is None:
        return None, errors

    return (
        PersonInput(
            name=cleaned["name"],
            street=cleaned["street"],
            city=cleaned["city"],
            state=cleaned["state"],
            country=cleaned["country"],
            telephone=tel,
            birthday=parsed_bday,
        ),
        {},
    )
