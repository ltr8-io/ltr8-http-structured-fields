"""The parts another ltr8 library reads for this one, as that library's hub states them, and the
map from its refusal to this library's reason and index (``../cases/README.md``, The imports).

- ltr8-number's ``scan``, under ``allow_leading_zeros`` and ``refuse_exponent``
  (ltr8-io/ltr8-number#71) and the bounds ``max_integer_digits`` 15,
  ``max_decimal_integer_digits`` 12 and ``max_fraction_digits`` 3 (ltr8-io/ltr8-number#72): the
  longest prefix some number begins with, refused at a bound and not ended before it.
- ltr8-number's writer of an exact decimal to places (ltr8-io/ltr8-number#72, points 7 to 10).
- ltr8-datetime's reader of seconds from the epoch, ``["-"] 1*DIGIT``, with leading zeros allowed
  and a bound of 15 on its digits (ltr8-io/ltr8-datetime#58 and its pull request 60).
- ltr8-bytes' base64 under ``allow_missing_padding`` (ltr8-io/ltr8-bytes#55): its length first,
  then from the left.

``observe`` holds each Integer or Decimal, Date and Byte Sequence that ``steps.py`` reads to what
the import answers, mapped, and stops the writer where they part: a port that imports answers as
one that reads for itself.
"""

from __future__ import annotations

from decimal import Decimal

DIGITS = frozenset("0123456789")
ALPHABET = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/")


# ltr8-number


def viable(s: str, i: int, bounded: bool) -> int:
    """The end of the longest prefix of ``s[i:]`` that some number of the grammar begins with:
    ``["-"] 1*DIGIT ["." 1*DIGIT]``, leading zeros read and no exponent, under the three bounds
    where ``bounded``."""
    j = i
    if j < len(s) and s[j] == "-":
        j += 1
    whole = 0
    while j < len(s) and s[j] in DIGITS:
        if bounded and whole == 15:
            return j
        whole += 1
        j += 1
    if not whole or j == len(s) or s[j] != ".":
        return j
    if bounded and whole > 12:
        return j
    j += 1
    fraction = 0
    while j < len(s) and s[j] in DIGITS:
        if bounded and fraction == 3:
            return j
        fraction += 1
        j += 1
    return j


def is_number(text: str) -> bool:
    body = text[1:] if text.startswith("-") else text
    whole, point, fraction = body.partition(".")
    return (
        bool(whole)
        and set(whole) <= DIGITS
        and (not point or (bool(fraction) and set(fraction) <= DIGITS))
    )


def scan(s: str, i: int) -> tuple[str, int]:
    """``scan`` from ``i``: ("end", E), or its refusal ("CHARACTER" or "END", index)."""
    p = viable(s, i, bounded=True)
    if viable(s, i, bounded=False) > p:
        return "CHARACTER", p
    if is_number(s[i:p]):
        return "end", p
    return ("END", p) if p == len(s) else ("CHARACTER", p)


def number(s: str, i: int) -> tuple:
    """A bare item's Integer or Decimal at ``i``, as the import and the map give it."""
    answer, k = scan(s, i)
    if answer == "end":
        text = s[i:k]
        if "." in text:
            return "read", k, {"decimal": canonical(Decimal(text))}
        return "read", k, {"integer": str(int(text))}
    before, at = s[k - 1], s[k : k + 1]
    if before == "-":
        return "refused", "NUMBER_DIGIT", k
    if before == ".":
        return "refused", "DECIMAL_NO_FRACTION", k
    if at == ".":
        return "refused", "DECIMAL_INTEGER_DIGITS", k
    if at in DIGITS and k >= 4 and s[k - 4] == ".":
        return "refused", "DECIMAL_FRACTION_DIGITS", k
    return "refused", "INTEGER_DIGITS", k


def canonical(d: Decimal) -> str:
    sign, digits, exponent = d.as_tuple()
    places = -exponent
    text = "".join(map(str, digits)).rjust(places + 1, "0")
    whole, fraction = text[: len(text) - places], text[len(text) - places :]
    whole, fraction = whole.lstrip("0") or "0", fraction.rstrip("0") or "0"
    if whole == "0" and fraction == "0":
        return "0.0"
    return ("-" if sign else "") + whole + "." + fraction


def decimal_text(value: str) -> str | None:
    """ltr8-number's writer of an exact decimal, ``max_fraction_digits`` 3,
    ``min_fraction_digits`` 1, ``half_even`` and ``max_integer_digits`` 12; None where it refuses
    for ``max_integer_digits``."""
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


def epoch_seconds(s: str, start: int, end: int) -> tuple:
    """The reader of seconds over ``[start, end)``: the count, or ``DIGIT`` at the place a digit is
    wanted, or past the bound of 15."""
    j = start
    if j < end and s[j] == "-":
        j += 1
    first = j
    while j < end:
        if s[j] not in DIGITS:
            return "DIGIT", j
        if j - first == 15:
            return "DIGIT", j
        j += 1
    if j == first:
        return "DIGIT", j
    return "count", int(s[start:end])


def date(s: str, i: int) -> tuple:
    """A Date at ``i``: this library finds the run of a sign and digits, the import reads it, and
    this library refuses a point after it."""
    end = i + 1
    if end < len(s) and s[end] == "-":
        end += 1
    while end < len(s) and s[end] in DIGITS:
        end += 1
    answer, at = epoch_seconds(s, i + 1, end)
    if answer == "DIGIT":
        if at < len(s) and s[at] in DIGITS:
            return "refused", "INTEGER_DIGITS", at
        return "refused", "NUMBER_DIGIT", at
    if end < len(s) and s[end] == ".":
        return "refused", "DATE_DECIMAL", end
    return "read", end, {"date": str(at)}


# ltr8-bytes


def base64_read(content: str) -> tuple:
    """ltr8-bytes' base64 under allow_missing_padding: the octets, or (reason, index), ``LENGTH``
    naming none."""
    n = len(content)
    if n % 4 == 1 and not content.endswith("="):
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
    value = 0
    for x in sextets:
        value = value * 64 + x
    total = len(sextets) * 6
    whole = total // 8
    return (value >> (total - whole * 8)).to_bytes(whole, "big") if whole else b""


def byte_sequence(s: str, i: int) -> tuple:
    close = s.find(":", i + 1)
    if close < 0:
        return "refused", "BYTE_SEQUENCE_UNCLOSED", len(s)
    for k in range(i + 1, close):
        if s[k] not in ALPHABET and s[k] != "=":
            return "refused", "BYTE_SEQUENCE_CHARACTER", k
    answer, at = base64_read(s[i + 1 : close])
    if answer == "LENGTH":
        return "refused", "BYTE_SEQUENCE_LENGTH", i + 1
    if answer in ("PADDING", "TRAILING"):
        return "refused", "BYTE_SEQUENCE_PADDING", i + 1 + at
    if answer == "CHARACTER":
        raise SystemExit("ltr8-bytes refused a character this library judged first")
    return "read", close + 1, {"byte_sequence": at.hex()}


PARTS = {"number": number, "date": date, "byte-sequence": byte_sequence}


def observe(kind: str, s: str, start: int, outcome: tuple) -> None:
    """Stops the writer where the import, mapped, answers otherwise than ``steps.py`` read."""
    imported = PARTS[kind](s, start)
    if imported != outcome:
        raise SystemExit(f"{kind} at {start} of {s[:60]!r}: imported {imported}, read {outcome}")
