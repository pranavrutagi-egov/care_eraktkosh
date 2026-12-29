"""Pure parsing of eRaktKosh stock strings ("A+Ve : 3, A-Ve : 2"). No Django imports.

Mirrors care_eraktkosh_fe/src/lib/bloodStock.ts; run `python3 -I blood_stock.py` for the self-check.
"""

import re

BLOOD_GROUPS = ("A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-", "Oh+", "Oh-")

_UPSTREAM = re.compile(r"^(ab|a|b|o|oh)([+-])ve$", re.IGNORECASE)
_SHORT = re.compile(r"^(ab|a|b|o|oh)([+-])$", re.IGNORECASE)


def clean_text(value):
    """Collapse double/trailing spaces."""
    return re.sub(r"\s+", " ", value or "").strip()


def normalize_blood_group(name):
    """'A+Ve', 'A +ve', 'Oh+VE', 'AB-' -> 'A+', 'A+', 'Oh+', 'AB-'; None when unknown."""
    squashed = re.sub(r"\s+", "", name or "")
    match = _UPSTREAM.match(squashed) or _SHORT.match(squashed)
    if not match:
        return None
    letters = match.group(1).lower()
    return ("Oh" if letters == "oh" else letters.upper()) + match.group(2)


def parse_stock(value):
    """Return {group: count}; negative or unparseable counts become 0."""
    result = {}
    for part in (value or "").split(","):
        name, sep, raw = part.rpartition(":")
        group = normalize_blood_group(name) if sep else None
        if not group:
            continue
        raw = raw.strip()
        result[group] = max(0, int(raw)) if re.fullmatch(r"-?\d+", raw) else 0
    return result


def has_stock(available, blood_group=None):
    """True if `available` has count > 0 for blood_group, or for any group when it is None."""
    stock = parse_stock(available)
    if blood_group:
        return stock.get(blood_group, 0) > 0
    return any(n > 0 for n in stock.values())


def sort_availability(banks):
    """Portal order: live (offline "0") first, then newest entrydate; non-numeric offline / missing date last.

    Two stable passes: newest date first (missing last), then offline ascending.
    """
    if not isinstance(banks, list) or not all(isinstance(b, dict) for b in banks):
        return banks  # unexpected body: leave for the caller's validity check
    banks = sorted(banks, key=lambda b: b.get("entrydate") or "", reverse=True)  # "YYYY-MM-DD HH:mm:ss" sorts as text

    def offline(b):
        try:
            return int(str(b.get("offline")).strip())
        except ValueError:
            return float("inf")

    return sorted(banks, key=offline)


if __name__ == "__main__":
    def _b(i, o, d):
        return {"id": i, "offline": o, "entrydate": d}

    assert [b["id"] for b in sort_availability([
        _b(1, "1", "2024-05-01 10:00:00"), _b(2, "0", "2024-01-01 10:00:00"), _b(3, "0", "2024-03-01 10:00:00"),
        _b(4, "x", "2025-01-01 00:00:00"), _b(5, "0", None), _b(6, None, "2025-01-01 00:00:00"),
        _b(7, "1", "2024-06-01 10:00:00"),
    ])] == [3, 2, 5, 7, 1, 4, 6]
    assert normalize_blood_group("A+Ve") == "A+"
    assert normalize_blood_group(" A +ve ") == "A+"
    assert normalize_blood_group("Oh+VE") == "Oh+"
    assert normalize_blood_group("AB -ve") == "AB-"
    assert normalize_blood_group("Oh-") == "Oh-"
    assert normalize_blood_group("X+Ve") is None
    assert normalize_blood_group(None) is None
    assert parse_stock("") == {} and parse_stock(None) == {}
    assert parse_stock("A+Ve : -6, A-Ve : 0,  B+Ve  :  7 , junk, O+Ve : x") == {"A+": 0, "A-": 0, "B+": 7, "O+": 0}
    assert parse_stock("A +ve : 5,Oh+VE : 2") == {"A+": 5, "Oh+": 2}
    assert has_stock("A+Ve : 5, B+Ve : 0", "A+") and not has_stock("A+Ve : 5, B+Ve : 0", "B+")
    assert has_stock("A+Ve : 5") and not has_stock("A+Ve : -6, B+Ve : 0") and not has_stock("")
    assert not has_stock("A+Ve : 5", "Oh+")
    assert clean_text("North  & Middle ") == "North & Middle"
    print("blood_stock OK")
