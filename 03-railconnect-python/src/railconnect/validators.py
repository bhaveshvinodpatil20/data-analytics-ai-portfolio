import re

from .exceptions import InvalidPassengerError

PATTERNS = {
    "pnr": r"[0-9]{10}",
    "train_number": r"[0-9]{5}",
    "mobile": r"[6-9][0-9]{9}",
    "email": r"[A-Za-z0-9_+%-]+(?:\.[A-Za-z0-9_+%-]+)*@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}",
    "name": r"[^\W\d_]+(?:[ .'-][^\W\d_]+)*\.?",
}


def matches(field, value):
    return isinstance(value, str) and re.fullmatch(PATTERNS[field], value) is not None


def passenger_errors(passenger):
    errors = {}
    for field, message in {
        "name": "Enter a name using letters, with spaces, periods, hyphens or apostrophes between names.",
        "mobile": "Enter 10 digits beginning with 6, 7, 8 or 9.",
        "email": "Enter an email address such as name@example.com.",
    }.items():
        if not matches(field, getattr(passenger, field)):
            errors[field] = message
    if type(passenger.age) is not int or not 1 <= passenger.age <= 120:
        errors["age"] = "Enter an age from 1 to 120."
    return errors


def validate_passenger(passenger):
    errors = passenger_errors(passenger)
    if errors:
        raise InvalidPassengerError(" ".join(errors.values()))
