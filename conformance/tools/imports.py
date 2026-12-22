"""The parts another ltr8 library reads for this one, as that library's hub states them, with
every setting ``../cases/README.md``, The imports, names, the range of the text handed to it, and
the map from its refusal to this library's reason and index.

- ltr8-number's ``scan`` (ltr8-io/ltr8-number#71 and #72), under ``NUMBER``: the longest prefix
  some number begins with, refused at a bound and not ended before it. It is handed the text from
  the bare item's first character to the text's end, and holds no length. The value is then read
  by ltr8-number's ``int64`` or ``decimal`` read of the range the scan ends, under the same
  settings and its ``max_length`` of 128, which no range the bounds admit reaches.
- ltr8-number's writer of an exact decimal to places (ltr8-io/ltr8-number#72, points 7 to 10).
- ltr8-datetime's reader of seconds from the epoch, ``epoch-seconds`` (ltr8-io/ltr8-datetime#58
  and its pull request 60), under ``DATE``. It is handed the ``-``, if any, and no more of the
  digits after it than the first sixteen, and its ``max_length`` is set to 17.
- ltr8-bytes' base64 (ltr8-io/ltr8-bytes#55), under ``BYTES``. It is handed the content between
  the colons, and its ``max_length`` is left at its default of 16 MiB of octets.

``observe`` holds each Integer or Decimal, Date and Byte Sequence that ``steps.py`` reads to what
the import answers, mapped, and stops the writer where they part: a port that imports answers as
one that reads for itself. A refusal of an import that no row of the map names, a length or a
range among them, stops the writer too: the settings are meant to make none.
"""

from __future__ import annotations

from decimal import Decimal

DIGITS = frozenset("0123456789")
ALPHABET = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/")

# The settings this library gives each import, as ../cases/README.md, The imports, names them.
NUMBER = {
    "allow_leading_zeros": True,
    "refuse_exponent": True,
    "max_integer_digits": 15,
    "max_decimal_integer_digits": 12,
    "max_fraction_digits": 3,
}
NUMBER_MAX_LENGTH = 128  # ltr8-number's default, of its int64 and decimal reads; scan holds none
DATE = {
    "allow_leading_zeros": True,
    "max_digits": 15,
    "min": -999_999_999_999_999,
    "max": 999_999_999_999_999,
    "max_length": 17,
}
DATE_HANDED_DIGITS = 16  # the digits of the run handed to the reader, at most
BYTES = {"encoding": "base64", "allow_missing_padding": True, "max_length": 16 * 1024 * 1024}


class Unmapped(SystemExit):
    """An import's refusal that no row of the map names."""


# ltr8-number


def viable(s: str, i: int, settings: dict, bounded: bool) -> int:
    """The end of the longest prefix of ``s[i:]`` that some number of the grammar begins with,
    ``["-"] natural ["." 1*DIGIT] [exponent]``, as the switches have it, under the three bounds
    where ``bounded``."""
    j = i
    n = len(s)
    if j < n and s[j] == "-":
        j += 1
    whole = 0
    while j < n and s[j] in DIGITS:
        if bounded and whole == settings["max_integer_digits"]:
            return j
        if whole == 1 and s[j - 1] == "0" and not settings["allow_leading_zeros"]:
            return j
        whole += 1
        j += 1
    if not whole or j == n:
        return j
    if s[j] == ".":
        if bounded and whole > settings["max_decimal_integer_digits"]:
            return j
        j += 1
        fraction = 0
        while j < n and s[j] in DIGITS:
            if bounded and fraction == settings["max_fraction_digits"]:
                return j
            fraction += 1
            j += 1
        if not fraction:
            return j
    if j < n and s[j] in "eE" and not settings["refuse_exponent"]:
        j += 1
        if j < n and s[j] in "+-":
            j += 1
        while j < n and s[j] in DIGITS:
            j += 1
    return j


def is_number(text: str, settings: dict) -> bool:
    body = text[1:] if text.startswith("-") else text
    mantissa, letter, exponent = body.replace("E", "e").partition("e")
    if letter and (settings["refuse_exponent"] or not exponent.lstrip("+-").isdigit()):
        return False
    whole, point, fraction = mantissa.partition(".")
    if not whole or not set(whole) <= DIGITS:
        return False
    if len(whole) > 1 and whole[0] == "0" and not settings["allow_leading_zeros"]:
        return False
    return not point or (bool(fraction) and set(fraction) <= DIGITS)


def scan(s: str, i: int, settings: dict = NUMBER) -> tuple[str, int]:
    """``scan`` from ``i``: ("end", E), or its refusal ("CHARACTER" or "END", index)."""
    p = viable(s, i, settings, bounded=True)
    if viable(s, i, settings, bounded=False) > p:
        return "CHARACTER", p
    if is_number(s[i:p], settings):
        return "end", p
    return ("END", p) if p == len(s) else ("CHARACTER", p)


def number(s: str, i: int, settings: dict = NUMBER) -> tuple:
    """A bare item's Integer or Decimal at ``i``, as the import and the map give it."""
    answer, k = scan(s, i, settings)
    if answer == "end":
        text = s[i:k]
        if len(text) > NUMBER_MAX_LENGTH:
            raise Unmapped(f"ltr8-number's read refuses {len(text)} characters for max_length")
        if set(text) & set(".eE"):
            return "read", k, {"decimal": canonical(Decimal(text))}
        return "read", k, {"integer": str(int(text))}
    before, at = s[k - 1], s[k : k + 1]
    # The rows of the map, in their order: the first that holds gives the reason.
    if before == "-":
        return "refused", "NUMBER_DIGIT", k
    if before == ".":
        return "refused", "DECIMAL_NO_FRACTION", k
    if at == ".":
        return "refused", "DECIMAL_INTEGER_DIGITS", k
    if at in DIGITS and k >= 4 and s[k - 4] == ".":
        return "refused", "DECIMAL_FRACTION_DIGITS", k
    if at in DIGITS:
        return "refused", "INTEGER_DIGITS", k
    raise Unmapped(f"ltr8-number's {answer} at {k} is in no row of the map")


def canonical(d: Decimal) -> str:
    sign, digits, exponent = Decimal(format(d, "f")).as_tuple()
    places = -exponent
    text = "".join(map(str, digits)).rjust(places + 1, "0")
    whole, fraction = text[: len(text) - places], text[len(text) - places :]
    whole, fraction = whole.lstrip("0") or "0", fraction.rstrip("0") or "0"
    if whole == "0" and fraction == "0":
        return "0.0"
    return ("-" if sign else "") + whole + "." + fraction


def decimal_text(value: str) -> str | None:
    """ltr8-number's writer of an exact decimal, ``max_fraction_digits`` 3,
    ``min_fraction_digits`` 1, ``rounding`` ``half_even`` and ``max_integer_digits`` 12; None
    where it refuses for ``max_integer_digits``."""
    negative = value.startswith("-")
    whole, fraction = value.lstrip("-").split(".")
    digits = whole + fraction
    places = len(fraction)
    keep = digits[: len(digits) - places + 3] if places > 3 else digits + "0" * (3 - places)
    dropped = digits[len(digits) - places + 3 :] if places > 3 else ""
    thousandths = int(keep)
    if dropped:
        half = "5" + "0" * (len(dropped) - 1)
        if dropped > half or (dropped == half and thousandths % 2 == 1):
            thousandths += 1
    text = str(thousandths).rjust(4, "0")
    integer, places_text = text[:-3], text[-3:].rstrip("0") or "0"
    if len(integer) > 12:
        return None
    if thousandths == 0:
        return "0.0"
    return ("-" if negative else "") + integer + "." + places_text


# ltr8-datetime


def epoch_seconds(text: str, settings: dict = DATE) -> tuple:
    """The reader of seconds over a text: ("count", N), ("DIGIT", index), or a constraint with no
    index, ("max_length", None), ("min", None) or ("max", None)."""
    if len(text) > settings.get("max_length", 64):
        return "max_length", None
    j = 1 if text.startswith("-") else 0
    first = j
    while j < len(text):
        if text[j] not in DIGITS:
            return "DIGIT", j
        if j - first == settings.get("max_digits", len(text) + 1):
            return "DIGIT", j
        if j - first == 1 and text[first] == "0" and not settings.get("allow_leading_zeros"):
            return "DIGIT", j
        j += 1
    if j == first:
        return "DIGIT", j
    count = int(text)
    if count < settings.get("min", -62_167_219_200):
        return "min", None
    if count > settings.get("max", 253_402_300_799):
        return "max", None
    return "count", count


def date(s: str, i: int, settings: dict = DATE) -> tuple:
    """A Date at ``i``: this library finds the run of a sign and digits, hands the reader its sign
    and at most its first sixteen digits, maps the refusal, and refuses a point after the run."""
    start = i + 1
    first = start + 1 if s[start : start + 1] == "-" else start
    end = first
    while end < len(s) and s[end] in DIGITS:
        end += 1
    handed = min(end, first + DATE_HANDED_DIGITS)
    answer, at = epoch_seconds(s[start:handed], settings)
    if answer == "DIGIT":
        at += start
        if at < len(s) and s[at] in DIGITS:
            return "refused", "INTEGER_DIGITS", at
        return "refused", "NUMBER_DIGIT", at
    if answer != "count":
        raise Unmapped(f"ltr8-datetime refuses for {answer}, which no row of the map names")
    if end < len(s) and s[end] == ".":
        return "refused", "DATE_DECIMAL", end
    return "read", end, {"date": str(at)}


# ltr8-bytes


def base64_read(content: str, settings: dict = BYTES) -> tuple:
    """ltr8-bytes' base64: the octets, or (reason, index), ``LENGTH`` and ``max_length`` naming
    none. Its options count the octets from the text's size, less up to two ``=`` that end it."""
    if settings["encoding"] != "base64":
        raise Unmapped("no encoding but base64 is a Byte Sequence's")
    n = len(content)
    size = n - min(2, len(content) - len(content.rstrip("=")))
    if size * 6 // 8 > settings["max_length"]:
        return "max_length", None
    if n % 4 == 1 and not content.endswith("="):
        return "LENGTH", None
    if not settings["allow_missing_padding"] and n % 4:
        return "LENGTH", None
    bits = []
    k = 0
    while k < n:
        quantum = content[k : k + 4]
        for place, c in enumerate(quantum):
            if c == "=":
                if place < 2 or (place == 2 and content[k + 3 : k + 4] not in ("", "=")):
                    return "PADDING", k + place
                if k + 4 < n:
                    return "TRAILING", k + 4
                return "octets", pack(bits)
            if c not in ALPHABET:
                return "CHARACTER", k + place
            bits.append(ALPHABET_INDEX[c])
        k += 4
    return "octets", pack(bits)


ALPHABET_INDEX = {
    c: k for k, c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/")
}


def pack(sextets: list[int]) -> bytes:
    """The whole octets of the sextets, in groups of four, the bits after the last octet dropped."""
    out = bytearray()
    for k in range(0, len(sextets), 4):
        group = sextets[k : k + 4]
        value = 0
        for x in group:
            value = value * 64 + x
        bits = 6 * len(group)
        out += (value >> (bits % 8)).to_bytes(bits // 8, "big")
    return bytes(out)


def byte_sequence(s: str, i: int, settings: dict = BYTES) -> tuple:
    close = s.find(":", i + 1)
    if close < 0:
        return "refused", "BYTE_SEQUENCE_UNCLOSED", len(s)
    for k in range(i + 1, close):
        if s[k] not in ALPHABET and s[k] != "=":
            return "refused", "BYTE_SEQUENCE_CHARACTER", k
    answer, at = base64_read(s[i + 1 : close], settings)
    if answer == "LENGTH":
        return "refused", "BYTE_SEQUENCE_LENGTH", i + 1
    if answer in ("PADDING", "TRAILING"):
        return "refused", "BYTE_SEQUENCE_PADDING", i + 1 + at
    if answer != "octets":
        raise Unmapped(f"ltr8-bytes refuses for {answer}, which no row of the map names")
    return "read", close + 1, {"byte_sequence": at.hex()}


PARTS = {"number": number, "date": date, "byte-sequence": byte_sequence}


def observe(kind: str, s: str, start: int, outcome: tuple) -> None:
    """Stops the writer where the import, mapped, answers otherwise than ``steps.py`` read."""
    imported = PARTS[kind](s, start)
    if imported != outcome:
        raise SystemExit(f"{kind} at {start} of {s[:60]!r}: imported {imported}, read {outcome}")
