"""Domain models for the pure-Python CauseEffect application."""

from dataclasses import dataclass
from datetime import date


@dataclass(slots=True)
class PersonInput:
    """Validated input fields for creating or updating a person."""

    name: str
    street: str
    city: str
    state: str
    country: str
    telephone: str
    birthday: date


@dataclass(slots=True)
class Person:
    """Stored person record."""

    id: int
    name: str
    street: str
    city: str
    state: str
    country: str
    telephone: str
    birthday: date
    created_at: str
    updated_at: str
