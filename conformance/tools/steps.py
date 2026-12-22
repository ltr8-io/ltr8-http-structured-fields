"""The first derivation: RFC 9651 section 4.2 read step by step, and section 4.1 written step by
step, with this library's reasons and indexes as ``../cases/README.md`` states them.

Each read of a type is a method named for its section, and each "fail parsing" of the RFC is a
``fail`` with the reason ``../cases/README.md`` gives that step. Nothing here is shared with
``machine.py``, the second derivation, nor with ``imports.py``, which reads the parts another ltr8
library reads as that library states them.

``alt`` names readings of ``../cases/README.md``, The choices, to be made the other way. A case
whose answer changes under one of them rests on that choice. The other way is never written to a
case: a refusal it makes has the reason ``ALT`` where the library has none for it.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

ALT = "ALT"
DIGIT = "0123456789"
UPPER = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
LCALPHA = "abcdefghijklmnopqrstuvwxyz"
ALPHA = UPPER + LCALPHA
TCHAR = "!#$%&'*+-.^_`|~" + DIGIT + ALPHA
TOKEN_CHARS = TCHAR + ":/"
KEY_FIRST = LCALPHA + "*"
KEY_CHARS = LCALPHA + DIGIT + "_-.*"
BASE64 = ALPHA + DIGIT + "+/"
LOWER_HEX = DIGIT + "abcdef"
SEXTET = {c: k for k, c in enumerate(BASE64)}
INTEGER_MAX = 999_999_999_999_999
# The RFC's minimums, which a reading the other way of "no bound" holds the text to.
MINIMUMS = {
    "list": 1024,
    "dictionary": 1024,
    "inner": 256,
    "parameters": 256,
    "key": 64,
    "string": 1024,
    "token": 512,
    "octets": 16384,
}


class Refused(Exception):
    def __init__(self, reason: str, index: int | None):
        super().__init__(reason, index)
        self.reason = reason
        self.index = index


@dataclass
class Reader:
    s: str
    alt: frozenset[str]
    # Told of each Integer or Decimal, Date and Byte Sequence read, where it begins and what it
    # answers, so that the answer can be held to what the library that reads it answers.
    observer: Callable | None = None
    i: int = 0
    point: int = -1

    @property
    def n(self) -> int:
        return len(self.s)

    def fail(self, reason: str, index: int | None):
        raise Refused(reason, index)

    def part(self, kind: str, method: Callable) -> dict:
        start = self.i
        try:
            value = method()
        except Refused as refused:
            if self.observer and not self.alt:
                self.observer(kind, self.s, start, ("refused", refused.reason, refused.index))
            raise
        if self.observer and not self.alt:
            self.observer(kind, self.s, start, ("read", self.i, value))
        return value

    def bound(self, what: str, count: int) -> None:
        """The reading the other way of "no bound but the text's length": the RFC's minimum."""
        if "structure-bounds" in self.alt and count > MINIMUMS[what]:
            self.fail(ALT, 0)

    # Section 4.2, and the three types it reads.

    def field(self, field_type: str):
        self.discard_sp()
        if field_type == "list":
            output = self.list()
        elif field_type == "dictionary":
            output = self.dictionary()
        else:
            output = self.item()
        self.discard_sp()
        if self.i < self.n:
            self.fail("TRAILING_TEXT", self.i)
        return output

    def discard_sp(self) -> None:
        while self.i < self.n and self.s[self.i] == " ":
            self.i += 1

    def discard_ows(self) -> None:
        while self.i < self.n and self.s[self.i] in " \t":
            self.i += 1

    # 4.2.1

    def list(self) -> list:
        members: list = []
        while self.i < self.n:
            members.append(self.item_or_inner_list())
            self.bound("list", len(members))
            self.discard_ows()
            if self.i == self.n:
                return members
            if self.s[self.i] != ",":
                self.fail("SEPARATOR", self.i)
            self.i += 1
            self.discard_ows()
            if self.i == self.n:
                self.fail("TRAILING_COMMA", self.n)
        return members

    # 4.2.1.1

    def item_or_inner_list(self) -> dict:
        if self.i < self.n and self.s[self.i] == "(":
            return self.inner_list()
        return self.item()

    # 4.2.1.2: the text ends inside the Inner List, after a space or an Item: either is the part
    # left open.

    def inner_list(self) -> dict:
        self.i += 1
        items: list = []
        while self.i < self.n:
            self.discard_sp()
            if self.i == self.n:
                break
            if self.s[self.i] == ")":
                self.i += 1
                return {"inner_list": items, "parameters": self.parameters()}
            items.append(self.item())
            self.bound("inner", len(items))
            if self.i == self.n:
                break
            if self.s[self.i] not in " )":
                self.fail("INNER_LIST_SEPARATOR", self.i)
        return self.fail("INNER_LIST_UNCLOSED", self.n)

    # 4.2.2: a key given again keeps its first place and takes the later value.

    def dictionary(self) -> list:
        members: list[dict] = []
        while self.i < self.n:
            key = self.key()
            if self.i < self.n and self.s[self.i] == "=":
                self.i += 1
                member = self.item_or_inner_list()
            else:
                member = {"bare_item": {"boolean": True}, "parameters": self.parameters()}
            put(members, key, member)
            self.bound("dictionary", len(members))
            self.discard_ows()
            if self.i == self.n:
                return members
            if self.s[self.i] != ",":
                self.fail("SEPARATOR", self.i)
            self.i += 1
            self.discard_ows()
            if self.i == self.n:
                self.fail("TRAILING_COMMA", self.n)
        return members

    # 4.2.3

    def item(self) -> dict:
        bare_item = self.bare_item()
        return {"bare_item": bare_item, "parameters": self.parameters()}

    # 4.2.3.1

    def bare_item(self) -> dict:
        if self.i == self.n:
            self.fail("BARE_ITEM", self.i)
        first = self.s[self.i]
        if first == "-" or first in DIGIT:
            return self.part("number", self.integer_or_decimal)
        if first == '"':
            return self.string()
        if first in ALPHA or first == "*":
            return self.token()
        if first == ":":
            return self.part("byte-sequence", self.byte_sequence)
        if first == "?":
            return self.boolean()
        if first == "@":
            return self.part("date", self.date)
        if first == "%":
            return self.display_string()
        return self.fail("BARE_ITEM", self.i)

    # 4.2.3.2

    def parameters(self) -> list:
        parameters: list[dict] = []
        while self.i < self.n:
            if self.s[self.i] != ";":
                break
            self.i += 1
            self.discard_sp()
            key = self.key()
            value: dict = {"boolean": True}
            if self.i < self.n and self.s[self.i] == "=":
                self.i += 1
                value = self.bare_item()
            put(parameters, key, value)
            self.bound("parameters", len(parameters))
        return parameters

    # 4.2.3.3

    def key(self) -> str:
        if self.i == self.n or self.s[self.i] not in KEY_FIRST:
            self.fail("KEY", self.i)
        start = self.i
        while self.i < self.n and self.s[self.i] in KEY_CHARS:
            self.i += 1
        self.bound("key", self.i - start)
        return self.s[start : self.i]

    # 4.2.4: input_number's characters are counted as the RFC counts them; a fraction too long is
    # refused at its fourth digit, the first past the bound, wherever the RFC's loop stops.

    def integer_or_decimal(self) -> dict:
        kind = "integer"
        negative = False
        number = ""
        point = -1
        if self.s[self.i] == "-":
            self.i += 1
            negative = True
        if self.i == self.n:
            self.fail("NUMBER_DIGIT", self.i)
        if self.s[self.i] not in DIGIT:
            self.fail("NUMBER_DIGIT", self.i)
        while self.i < self.n:
            char = self.s[self.i]
            self.i += 1
            if char in DIGIT:
                number += char
            elif kind == "integer" and char == ".":
                if len(number) > 12:
                    self.fail("DECIMAL_INTEGER_DIGITS", self.i - 1)
                number += char
                kind = "decimal"
                point = self.i - 1
            else:
                self.i -= 1
                break
            if kind == "integer" and len(number) > 15:
                self.fail("INTEGER_DIGITS", self.i - 1)
            if kind == "decimal" and len(number) > 16:
                self.fail("DECIMAL_FRACTION_DIGITS", point + 4)
        if kind == "integer":
            value = int(number)
            return {"integer": str(-value if negative else value)}
        if number.endswith("."):
            self.fail("DECIMAL_NO_FRACTION", self.i)
        whole, fraction = number.split(".")
        if len(fraction) > 3:
            self.fail("DECIMAL_FRACTION_DIGITS", point + 4)
        self.point = point
        return {"decimal": decimal_text(negative, whole, fraction)}

    # 4.2.5

    def string(self) -> dict:
        self.i += 1
        output = []
        while self.i < self.n:
            char = self.s[self.i]
            self.i += 1
            if char == "\\":
                if self.i == self.n:
                    self.fail(
                        "STRING_ESCAPE", self.i - 1 if "escape-at-escape" in self.alt else self.i
                    )
                following = self.s[self.i]
                self.i += 1
                if following not in '"\\':
                    where = self.i - 2 if "escape-at-escape" in self.alt else self.i - 1
                    self.fail("STRING_ESCAPE", where)
                output.append(following)
            elif char == '"':
                self.bound("string", len(output))
                return {"string": "".join(output)}
            elif ord(char) <= 0x1F or ord(char) >= 0x7F:
                self.fail("STRING_CHARACTER", self.i - 1)
            else:
                output.append(char)
        return self.fail("STRING_UNCLOSED", self.n)

    # 4.2.6

    def token(self) -> dict:
        start = self.i
        self.i += 1
        while self.i < self.n and self.s[self.i] in TOKEN_CHARS:
            self.i += 1
        self.bound("token", self.i - start)
        return {"token": self.s[start : self.i]}

    # 4.2.7: the alphabet is judged over the whole content, and then its base64 as ltr8-bytes
    # reads it with allow_missing_padding (../cases/README.md, A Byte Sequence).

    def byte_sequence(self) -> dict:
        self.i += 1
        close = self.s.find(":", self.i)
        if close < 0:
            self.fail("BYTE_SEQUENCE_UNCLOSED", self.n)
        start = self.i
        for k in range(start, close):
            if self.s[k] not in BASE64 and self.s[k] != "=":
                self.fail("BYTE_SEQUENCE_CHARACTER", k)
        octets = self.base64(start, close)
        self.bound("octets", len(octets))
        self.i = close + 1
        return {"byte_sequence": octets.hex()}

    def base64(self, start: int, end: int) -> bytes:
        content = self.s[start:end]
        count = len(content)
        if count % 4 == 1 and not content.endswith("="):
            self.fail("BYTE_SEQUENCE_LENGTH", start - 1 if "length-at-colon" in self.alt else start)
        if "refuse-missing-padding" in self.alt and count % 4:
            self.fail(ALT, start)
        sextets: list[int] = []
        k = 0
        while k < count:
            for place, char in enumerate(content[k : k + 4]):
                if char != "=":
                    sextets.append(SEXTET[char])
                    continue
                # A "=" may stand third or fourth in a quantum, and the third only before a
                # fourth or the end; after the padding nothing may follow.
                if place < 2:
                    self.fail("BYTE_SEQUENCE_PADDING", start + k + place)
                if place == 2 and content[k + 3 : k + 4] not in ("=", ""):
                    self.fail("BYTE_SEQUENCE_PADDING", start + k + place)
                rest = k + 4
                if rest < count:
                    if "accept-extra-padding" in self.alt and set(content[rest:]) == {"="}:
                        return self.pad_bits(sextets)
                    self.fail("BYTE_SEQUENCE_PADDING", start + rest)
                return self.pad_bits(sextets)
            k += 4
        return self.pad_bits(sextets)

    def pad_bits(self, sextets: list[int]) -> bytes:
        """The octets, the bits past the last of them not judged: RFC 9651 says a parser SHOULD
        NOT fail on them."""
        left = len(sextets) % 4
        if "refuse-pad-bits" in self.alt and left and sextets[-1] & {2: 15, 3: 3}[left]:
            self.fail(ALT, 0)
        return decode(sextets)

    # 4.2.8

    def boolean(self) -> dict:
        self.i += 1
        if self.i < self.n and self.s[self.i] == "1":
            self.i += 1
            return {"boolean": True}
        if self.i < self.n and self.s[self.i] == "0":
            self.i += 1
            return {"boolean": False}
        return self.fail("BOOLEAN_VALUE", self.i)

    # 4.2.9: by the library's reading, a Date's sign and digits, its 16th digit refused, and then a
    # point refused; the other way, Parsing an Integer or Decimal and then its kind.

    def date(self) -> dict:
        self.i += 1
        if "date-in-order" in self.alt:
            if self.i == self.n or (self.s[self.i] != "-" and self.s[self.i] not in DIGIT):
                self.fail("NUMBER_DIGIT", self.i)
            number = self.integer_or_decimal()
            if "decimal" in number:
                self.fail("DATE_DECIMAL", self.point)
            count = int(number["integer"])
        else:
            start = self.i
            if self.i < self.n and self.s[self.i] == "-":
                self.i += 1
            first = self.i
            while self.i < self.n and self.s[self.i] in DIGIT:
                if self.i - first == 15:
                    self.fail("INTEGER_DIGITS", self.i)
                self.i += 1
            if self.i == first:
                self.fail("NUMBER_DIGIT", self.i)
            if self.i < self.n and self.s[self.i] == ".":
                self.fail("DATE_DECIMAL", self.i)
            count = int(self.s[start : self.i])
        if "interoperable-dates" in self.alt and not -62_135_596_800 <= count <= 253_402_214_400:
            self.fail(ALT, 0)
        return {"date": str(count)}

    # 4.2.10

    def display_string(self) -> dict:
        if self.i + 1 >= self.n or self.s[self.i + 1] != '"':
            self.fail("DISPLAY_STRING_QUOTE", self.i + 1)
        self.i += 2
        octets: list[int] = []
        places: list[int] = []
        while self.i < self.n:
            char = self.s[self.i]
            self.i += 1
            if ord(char) <= 0x1F or ord(char) >= 0x7F:
                self.fail("DISPLAY_STRING_CHARACTER", self.i - 1)
            if char == "%":
                percent = self.i - 1
                hexadecimal = self.s[self.i : self.i + 2]
                if len(hexadecimal) < 2 or any(c not in LOWER_HEX for c in hexadecimal):
                    if "two-first" in self.alt and len(hexadecimal) < 2:
                        self.fail("DISPLAY_STRING_ESCAPE", self.n)
                    if "escape-at-escape" in self.alt:
                        self.fail("DISPLAY_STRING_ESCAPE", percent)
                    bad = [k for k, c in enumerate(hexadecimal) if c not in LOWER_HEX]
                    self.fail(
                        "DISPLAY_STRING_ESCAPE", self.i + (bad[0] if bad else len(hexadecimal))
                    )
                self.i += 2
                octets.append(int(hexadecimal, 16))
                places.append(percent)
            elif char == '"':
                refused = first_ill_formed(octets)
                if refused is not None:
                    self.fail("DISPLAY_STRING_UTF8", places[refused])
                return {"display_string": bytes(octets).decode("utf-8")}
            else:
                octets.append(ord(char))
                places.append(self.i - 1)
        return self.fail("DISPLAY_STRING_UNCLOSED", self.n)


def put(members: list[dict], key: str, value) -> None:
    """An ordered map's insertion: a key given again keeps its place and takes the new value."""
    for member in members:
        if member["key"] == key:
            member["value"] = value
            return
    members.append({"key": key, "value": value})


def decimal_text(negative: bool, whole: str, fraction: str) -> str:
    """A Decimal's value as the case format states it: no leading zero but one, no trailing zero
    but one after the point, and no sign on zero."""
    whole = whole.lstrip("0") or "0"
    fraction = fraction.rstrip("0") or "0"
    if whole == "0" and fraction == "0":
        return "0.0"
    return ("-" if negative else "") + whole + "." + fraction


def decode(sextets: list[int]) -> bytes:
    out = bytearray()
    bits = held = 0
    for sextet in sextets:
        bits = (bits << 6) | sextet
        held += 6
        if held >= 8:
            held -= 8
            out.append((bits >> held) & 0xFF)
            bits &= (1 << held) - 1
    return bytes(out)


# The Unicode Standard's Table 3-7, Well-Formed UTF-8 Byte Sequences: a lead's second octet range,
# and the count of octets that follow it.
LEADS = {
    **dict.fromkeys(range(194, 224), (128, 191, 1)),
    0xE0: (0xA0, 0xBF, 2),
    **dict.fromkeys(range(225, 237), (128, 191, 2)),
    0xED: (0x80, 0x9F, 2),
    0xEE: (0x80, 0xBF, 2),
    0xEF: (0x80, 0xBF, 2),
    0xF0: (0x90, 0xBF, 3),
    0xF1: (0x80, 0xBF, 3),
    0xF2: (0x80, 0xBF, 3),
    0xF3: (0x80, 0xBF, 3),
    0xF4: (0x80, 0x8F, 3),
}


def first_ill_formed(octets: list[int]) -> int | None:
    """The place of the first octet of the first sequence Table 3-7 refuses, or None."""
    k = 0
    while k < len(octets):
        lead = octets[k]
        if lead < 0x80:
            k += 1
            continue
        if lead not in LEADS:
            return k
        low, high, follow = LEADS[lead]
        for place in range(1, follow + 1):
            if k + place >= len(octets):
                return k
            octet = octets[k + place]
            lo, hi = (low, high) if place == 1 else (0x80, 0xBF)
            if not lo <= octet <= hi:
                return k
        k += follow + 1
    return None


def read(field_type: str, text: str, alt: frozenset[str] = frozenset(), observer=None):
    """The value of a field's text, or Refused. A character beyond ASCII is judged first."""
    for k, char in enumerate(text):
        if ord(char) > 0x7F:
            raise Refused("NOT_ASCII", k)
    return Reader(text, alt, observer).field(field_type)


def read_octets(field_type: str, data: bytes, alt: frozenset[str] = frozenset()):
    """The same of octets, an octet beyond ASCII refused at its own place."""
    for k, octet in enumerate(data):
        if octet > 0x7F:
            raise Refused("NOT_ASCII", k)
    return read(field_type, data.decode("ascii"), alt)


# Section 4.1, step by step. A refusal has no index.


class Writer:
    def __init__(self, alt: frozenset[str] = frozenset()):
        self.alt = alt

    def field(self, field_type: str, value) -> str:
        if field_type in ("list", "dictionary") and not value:
            if "empty-refused" in self.alt:
                raise Refused(ALT, None)
            return ""
        if field_type == "list":
            return self.list(value)
        if field_type == "dictionary":
            return self.dictionary(value)
        return self.item(value)

    def list(self, members: list) -> str:
        output = ""
        for k, member in enumerate(members):
            if "inner_list" in member:
                output += self.inner_list(member)
            else:
                output += self.item(member)
            if k + 1 < len(members):
                output += ", "
        return output

    def inner_list(self, member: dict) -> str:
        output = "("
        for k, item in enumerate(member["inner_list"]):
            output += self.item(item)
            if k + 1 < len(member["inner_list"]):
                output += " "
        output += ")"
        return output + self.parameters(member["parameters"])

    def parameters(self, parameters: list) -> str:
        output = ""
        for parameter in parameters:
            output += ";" + self.key(parameter["key"])
            if parameter["value"] != {"boolean": True}:
                output += "=" + self.bare_item(parameter["value"])
        return output

    def key(self, key) -> str:
        if not isinstance(key, str) or not key:
            raise Refused("KEY", None)
        if any(c not in KEY_CHARS for c in key) or key[0] not in KEY_FIRST:
            raise Refused("KEY", None)
        return key

    def dictionary(self, members: list) -> str:
        output = ""
        for k, member in enumerate(members):
            output += self.key(member["key"])
            value = member["value"]
            if value.get("bare_item") == {"boolean": True}:
                output += self.parameters(value["parameters"])
            elif "inner_list" in value:
                output += "=" + self.inner_list(value)
            else:
                output += "=" + self.item(value)
            if k + 1 < len(members):
                output += ", "
        return output

    def item(self, item: dict) -> str:
        return self.bare_item(item["bare_item"]) + self.parameters(item["parameters"])

    def bare_item(self, bare: dict) -> str:
        ((kind, value),) = bare.items()
        return getattr(self, kind)(value)

    def integer(self, value: str) -> str:
        number = int(value)
        if not -INTEGER_MAX <= number <= INTEGER_MAX:
            raise Refused("INTEGER_RANGE", None)
        return ("-" if number < 0 else "") + str(abs(number))

    def decimal(self, value: str) -> str:
        negative = value.startswith("-")
        whole, fraction = value.lstrip("-").split(".")
        unscaled = int(whole + fraction)
        if len(fraction) > 3:
            step = 10 ** (len(fraction) - 3)
            thousandths, rest = divmod(unscaled, step)
            if 2 * rest > step or (2 * rest == step and thousandths % 2):
                thousandths += 1
        else:
            thousandths = unscaled * 10 ** (3 - len(fraction))
        units, places = divmod(thousandths, 1000)
        if len(str(units)) > 12:
            raise Refused("DECIMAL_RANGE", None)
        output = "-" if negative and thousandths else ""
        output += str(units) + "."
        output += "0" if not places else f"{places:03d}".rstrip("0")
        return output

    def string(self, value) -> str:
        if not isinstance(value, str) or any(not 0x20 <= ord(c) <= 0x7E for c in value):
            raise Refused("STRING_CHARACTER", None)
        output = '"'
        for char in value:
            if char in '\\"':
                output += "\\"
            output += char
        return output + '"'

    def token(self, value) -> str:
        if not isinstance(value, str) or not value:
            raise Refused("TOKEN", None)
        if (value[0] not in ALPHA and value[0] != "*") or any(c not in TOKEN_CHARS for c in value):
            raise Refused("TOKEN", None)
        return value

    def byte_sequence(self, value: str) -> str:
        octets = bytes.fromhex(value)
        output = ":"
        for k in range(0, len(octets), 3):
            chunk = octets[k : k + 3]
            bits = int.from_bytes(chunk + bytes(3 - len(chunk)), "big")
            sextets = [(bits >> shift) & 63 for shift in (18, 12, 6, 0)]
            written = len(chunk) + 1
            output += "".join(BASE64[x] for x in sextets[:written]) + "=" * (4 - written)
        return output + ":"

    def boolean(self, value: bool) -> str:
        return "?1" if value else "?0"

    def date(self, value: str) -> str:
        number = int(value)
        if not -INTEGER_MAX <= number <= INTEGER_MAX:
            raise Refused("DATE_RANGE", None)
        return "@" + self.integer(value)

    def display_string(self, value) -> str:
        if not isinstance(value, str) or any(0xD800 <= ord(c) <= 0xDFFF for c in value):
            raise Refused("DISPLAY_STRING_SCALAR", None)
        output = '%"'
        for octet in value.encode("utf-8"):
            if octet in (0x25, 0x22) or octet <= 0x1F or octet >= 0x7F:
                output += "%" + f"{octet:02x}"
            else:
                output += chr(octet)
        return output + '"'


def write(field_type: str, value, alt: frozenset[str] = frozenset()) -> str:
    """The text of a value, or Refused with no index."""
    return Writer(alt).field(field_type, value)
