"""The second derivation: a field read by a machine of states over the text, each bare item
recognised by a regular expression and judged by its parts, and each value made by Python's own
conversions (``int``, ``decimal.Decimal``, ``base64``, ``bytes.decode``); and a value written by
expressions and ``decimal.Decimal.quantize``. It shares no code with ``steps.py``.

The reasons and indexes are those ``../cases/README.md`` states, as the library reads; the
machine knows no other way.
"""

from __future__ import annotations

import base64
import re
from decimal import ROUND_HALF_EVEN, Context, Decimal


class Stop(Exception):
    def __init__(self, reason: str, index: int | None = None):
        super().__init__(reason, index)
        self.reason = reason
        self.index = index


SPACES = re.compile(r" *")
WHITESPACE = re.compile(r"[ \t]*")
KEY = re.compile(r"[a-z*][a-z0-9_.*-]*")
TOKEN = re.compile(r"[A-Za-z*][A-Za-z0-9!#$%&'*+.^_`|~:/-]*")
NUMBER = re.compile(r"(-?)([0-9]*)(?:(\.)([0-9]*))?")
STRING_PREFIX = re.compile(r'"(?:[ !#-\[\]-~]|\\["\\])*')
CONTENT = re.compile(r"[A-Za-z0-9+/=]*")
WHOLE_QUANTA = re.compile(r"(?:[A-Za-z0-9+/]{4})*")
BASE64_TEXT = re.compile(r"(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}(?:==?)?|[A-Za-z0-9+/]{3}=?)?")
DATE = re.compile(r"@(-?)([0-9]*)")
DISPLAY_PREFIX = re.compile(r'%"(?:[ !#$&-~]|%[0-9a-f]{2})*')
PIECE = re.compile(r"%([0-9a-f]{2})|(.)", re.DOTALL)
LOWER_HEX = re.compile(r"[0-9a-f]")
FIRSTS = {"-": "number", '"': "string", ":": "bytes", "?": "boolean", "@": "date", "%": "display"}


def bare(s: str, i: int) -> tuple[dict, int]:
    """The bare item that begins at ``i``, and where it ends; or Stop."""
    first = s[i : i + 1]
    if not first:
        raise Stop("BARE_ITEM", i)
    kind = "number" if first.isdigit() and first.isascii() else FIRSTS.get(first)
    if kind is None and re.fullmatch(r"[A-Za-z*]", first):
        kind = "token"
    if kind is None:
        raise Stop("BARE_ITEM", i)
    return globals()["lex_" + kind](s, i)


def lex_number(s: str, i: int) -> tuple[dict, int]:
    m = NUMBER.match(s, i)
    sign, digits, point, fraction = m[1], m[2], m[3], m[4]
    first = i + len(sign)
    if not digits:
        raise Stop("NUMBER_DIGIT", first)
    if len(digits) > 15:
        raise Stop("INTEGER_DIGITS", first + 15)
    if point is None:
        return {"integer": str(int(sign + digits))}, m.end()
    at = first + len(digits)
    if len(digits) > 12:
        raise Stop("DECIMAL_INTEGER_DIGITS", at)
    if not fraction:
        raise Stop("DECIMAL_NO_FRACTION", at + 1)
    if len(fraction) > 3:
        raise Stop("DECIMAL_FRACTION_DIGITS", at + 4)
    return {"decimal": decimal_value(Decimal(sign + digits + "." + fraction))}, m.end()


def decimal_value(d: Decimal) -> str:
    if d.is_zero():
        return "0.0"
    text = format(d.normalize(), "f")
    return text if "." in text else text + ".0"


def lex_string(s: str, i: int) -> tuple[dict, int]:
    m = STRING_PREFIX.match(s, i)
    at = m.end()
    if at == len(s):
        raise Stop("STRING_UNCLOSED", at)
    if s[at] == '"':
        return {"string": re.sub(r"\\(.)", r"\1", s[i + 1 : at])}, at + 1
    if s[at] == "\\":
        raise Stop("STRING_ESCAPE", at + 1)
    raise Stop("STRING_CHARACTER", at)


def lex_token(s: str, i: int) -> tuple[dict, int]:
    m = TOKEN.match(s, i)
    return {"token": m[0]}, m.end()


def lex_bytes(s: str, i: int) -> tuple[dict, int]:
    close = s.find(":", i + 1)
    if close == -1:
        raise Stop("BYTE_SEQUENCE_UNCLOSED", len(s))
    start = i + 1
    content = s[start:close]
    good = CONTENT.match(content).end()
    if good < len(content):
        raise Stop("BYTE_SEQUENCE_CHARACTER", start + good)
    if len(content) % 4 == 1 and content[-1:] != "=":
        raise Stop("BYTE_SEQUENCE_LENGTH", start)
    if not BASE64_TEXT.fullmatch(content):
        p = WHOLE_QUANTA.match(content).end()
        quantum = content[p : p + 4]
        place = quantum.index("=")
        if place < 2 or (place == 2 and quantum[3:4] not in ("", "=")):
            raise Stop("BYTE_SEQUENCE_PADDING", start + p + place)
        raise Stop("BYTE_SEQUENCE_PADDING", start + p + 4)
    data = content.rstrip("=")
    octets = base64.b64decode(data + "=" * (-len(data) % 4))
    return {"byte_sequence": octets.hex()}, close + 1


def lex_boolean(s: str, i: int) -> tuple[dict, int]:
    if s[i + 1 : i + 2] in ("0", "1") and len(s) > i + 1:
        return {"boolean": s[i + 1] == "1"}, i + 2
    raise Stop("BOOLEAN_VALUE", i + 1)


def lex_date(s: str, i: int) -> tuple[dict, int]:
    m = DATE.match(s, i)
    first = i + 1 + len(m[1])
    if not m[2]:
        raise Stop("NUMBER_DIGIT", first)
    if len(m[2]) > 15:
        raise Stop("INTEGER_DIGITS", first + 15)
    if s[m.end() : m.end() + 1] == ".":
        raise Stop("DATE_DECIMAL", m.end())
    return {"date": str(int(m[1] + m[2]))}, m.end()


def lex_display(s: str, i: int) -> tuple[dict, int]:
    if s[i + 1 : i + 2] != '"':
        raise Stop("DISPLAY_STRING_QUOTE", i + 1)
    m = DISPLAY_PREFIX.match(s, i)
    at = m.end()
    if at == len(s):
        raise Stop("DISPLAY_STRING_UNCLOSED", at)
    if s[at] == "%":
        following = s[at + 1 : at + 3]
        bad = next((k for k, c in enumerate(following) if not LOWER_HEX.fullmatch(c)), None)
        raise Stop("DISPLAY_STRING_ESCAPE", at + 1 + (len(following) if bad is None else bad))
    if s[at] != '"':
        raise Stop("DISPLAY_STRING_CHARACTER", at)
    octets = bytearray()
    places = []
    for piece in PIECE.finditer(s, i + 2, at):
        places.append(piece.start())
        octets.append(int(piece[1], 16) if piece[1] else ord(piece[2]))
    try:
        text = octets.decode("utf-8")
    except UnicodeDecodeError as e:
        raise Stop("DISPLAY_STRING_UTF8", places[e.start]) from None
    return {"display_string": text}, at + 1


def read(field_type: str, s: str) -> dict | list:
    """The value of a field's text, or Stop."""
    beyond = re.search(r"[^\x00-\x7f]", s)
    if beyond:
        raise Stop("NOT_ASCII", beyond.start())
    n = len(s)
    i = SPACES.match(s).end()
    top: list = []
    state = {"list": "member", "dictionary": "key", "item": "item"}[field_type]
    # The Item or Inner List being read, the Parameters being filled, where an Inner List opened,
    # and the state each returns to.
    holder: dict = {}
    after_parameters = ""
    after_inner = ""
    inner: dict = {}
    key = ""
    while True:
        if state in ("member", "value"):
            if i == n and state == "member":
                return top
            back = "after" if state == "member" else "after-member"
            if s[i : i + 1] == "(":
                inner = {"inner_list": [], "parameters": []}
                i += 1
                after_inner = back
                state = "inner"
                continue
            value, i = bare(s, i)
            holder = {"bare_item": value, "parameters": []}
            after_parameters = back
            state = "parameters"
        elif state == "item":
            value, i = bare(s, i)
            holder = {"bare_item": value, "parameters": []}
            after_parameters = "end"
            state = "parameters"
        elif state == "parameters":
            while s[i : i + 1] == ";":
                i = SPACES.match(s, i + 1).end()
                m = KEY.match(s, i)
                if not m:
                    raise Stop("KEY", i)
                i = m.end()
                value = {"boolean": True}
                if s[i : i + 1] == "=":
                    value, i = bare(s, i + 1)
                entries = holder["parameters"]
                same = [e for e in entries if e["key"] == m[0]]
                if same:
                    same[0]["value"] = value
                else:
                    entries.append({"key": m[0], "value": value})
            state = after_parameters
            if state == "after":
                top.append(holder)
            elif state == "after-member":
                place(top, key, holder)
                state = "after"
            elif state == "in-inner":
                inner["inner_list"].append(holder)
                state = "inner-after"
        elif state == "inner":
            i = SPACES.match(s, i).end()
            if i == n:
                raise Stop("INNER_LIST_UNCLOSED", n)
            if s[i] == ")":
                holder = inner
                after_parameters = after_inner
                i += 1
                state = "parameters"
                continue
            value, i = bare(s, i)
            holder = {"bare_item": value, "parameters": []}
            after_parameters = "in-inner"
            state = "parameters"
        elif state == "inner-after":
            if i == n:
                raise Stop("INNER_LIST_UNCLOSED", n)
            if s[i] not in " )":
                raise Stop("INNER_LIST_SEPARATOR", i)
            state = "inner"
        elif state == "key":
            if i == n:
                return top
            m = KEY.match(s, i)
            if not m:
                raise Stop("KEY", i)
            key, i = m[0], m.end()
            if s[i : i + 1] == "=":
                i += 1
                state = "value"
            else:
                holder = {"bare_item": {"boolean": True}, "parameters": []}
                after_parameters = "after-member"
                state = "parameters"
        elif state == "after":
            i = WHITESPACE.match(s, i).end()
            if i == n:
                return top
            if s[i] != ",":
                raise Stop("SEPARATOR", i)
            i = WHITESPACE.match(s, i + 1).end()
            if i == n:
                raise Stop("TRAILING_COMMA", n)
            state = "key" if field_type == "dictionary" else "member"
        elif state == "end":
            i = SPACES.match(s, i).end()
            if i < n:
                raise Stop("TRAILING_TEXT", i)
            return holder


def place(members: list, key: str, value: dict) -> None:
    for member in members:
        if member["key"] == key:
            member["value"] = value
            return
    members.append({"key": key, "value": value})


def read_octets(field_type: str, data: bytes) -> dict | list:
    beyond = re.search(rb"[\x80-\xff]", data)
    if beyond:
        raise Stop("NOT_ASCII", beyond.start())
    return read(field_type, data.decode("ascii"))


# Writing.

CONTEXT = Context(prec=4000)
THOUSANDTH = Decimal("0.001")
SURROGATE = re.compile(r"[\ud800-\udfff]")
ESCAPED = {**{b: f"%{b:02x}" for b in range(256) if b < 0x20 or b > 0x7E or b in b'%"'}}


def write(field_type: str, value) -> str:
    """The text of a value, or Stop with no index."""
    if field_type == "item":
        return item(value)
    if field_type == "list":
        return ", ".join(member(m) for m in value)
    return ", ".join(dictionary_member(m) for m in value)


def member(m: dict) -> str:
    if "inner_list" in m:
        inside = " ".join(item(x) for x in m["inner_list"])
        return f"({inside}){parameters(m['parameters'])}"
    return item(m)


def dictionary_member(m: dict) -> str:
    name = key(m["key"])
    value = m["value"]
    if value.get("bare_item") == {"boolean": True}:
        return name + parameters(value["parameters"])
    return f"{name}={member(value)}"


def item(m: dict) -> str:
    return bare_text(m["bare_item"]) + parameters(m["parameters"])


def parameters(entries: list) -> str:
    out = []
    for e in entries:
        name = key(e["key"])
        out.append(
            f";{name}" if e["value"] == {"boolean": True} else f";{name}={bare_text(e['value'])}"
        )
    return "".join(out)


def key(k: str) -> str:
    if not re.fullmatch(r"[a-z*][a-z0-9_.*-]*", k):
        raise Stop("KEY")
    return k


def bare_text(b: dict) -> str:
    kind = next(iter(b))
    v = b[kind]
    if kind == "integer":
        if abs(int(v)) >= 10**15:
            raise Stop("INTEGER_RANGE")
        return str(int(v))
    if kind == "decimal":
        rounded = rounded_decimal(v)
        if rounded is None:
            raise Stop("DECIMAL_RANGE")
        return rounded
    if kind == "string":
        if not re.fullmatch(r"[ -~]*", v):
            raise Stop("STRING_CHARACTER")
        return '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'
    if kind == "token":
        if not TOKEN.fullmatch(v):
            raise Stop("TOKEN")
        return v
    if kind == "byte_sequence":
        return ":" + base64.b64encode(bytes.fromhex(v)).decode("ascii") + ":"
    if kind == "boolean":
        return "?1" if v else "?0"
    if kind == "date":
        if abs(int(v)) >= 10**15:
            raise Stop("DATE_RANGE")
        return "@" + str(int(v))
    if SURROGATE.search(v):
        raise Stop("DISPLAY_STRING_SCALAR")
    return '%"' + "".join(ESCAPED.get(b, chr(b)) for b in v.encode("utf-8")) + '"'


def rounded_decimal(v: str) -> str | None:
    """Section 4.1.5's text of a Decimal, rounded half to even to three places; None where it has
    more than 12 digits before the point once rounded."""
    d = Decimal(v).quantize(THOUSANDTH, rounding=ROUND_HALF_EVEN, context=CONTEXT)
    if abs(d) >= 10**12:
        return None
    if d.is_zero():
        return "0.0"
    text = format(d, "f").rstrip("0")
    return text + "0" if text.endswith(".") else text


# The options and the lengths: a parser made, and a text's length judged, apart from the reading.

DEFAULT_MOST = 1 << 15
GREATEST_MOST = 1 << 18
WELL_FORMED = re.compile(
    rb"[\x00-\x7f]|[\xc2-\xdf][\x80-\xbf]|\xe0[\xa0-\xbf][\x80-\xbf]"
    rb"|[\xe1-\xec\xee\xef][\x80-\xbf]{2}|\xed[\x80-\x9f][\x80-\xbf]"
    rb"|\xf0[\x90-\xbf][\x80-\xbf]{2}|[\xf1-\xf3][\x80-\xbf]{3}|\xf4[\x80-\x8f][\x80-\xbf]{2}"
)
# The longest start of a well-formed sequence that is not the whole of one: a maximal subpart.
CUT_SHORT = re.compile(
    rb"\xe0[\xa0-\xbf]|[\xe1-\xec\xee\xef][\x80-\xbf]|\xed[\x80-\x9f]"
    rb"|\xf0[\x90-\xbf][\x80-\xbf]?|[\xf1-\xf3][\x80-\xbf]{1,2}|\xf4[\x80-\x8f][\x80-\xbf]?"
)


def parser_made(options: dict) -> bool:
    """Whether options make a parser: a ``max_length`` from 1 to the greatest, and a
    ``min_length`` from 0 to the ``max_length`` in force."""
    most = options.get("max_length", DEFAULT_MOST)
    least = options.get("min_length", 0)
    return most in range(1, GREATEST_MOST + 1) and least in range(most + 1)


def code_points_of(subject: str | bytes) -> int:
    """A text's code points, counted from its UTF-32; of octets, each well-formed character and each
    maximal subpart of an ill-formed sequence one (the Unicode Standard, section 3.9)."""
    if isinstance(subject, str):
        return len(subject.encode("utf-32-le", "surrogatepass")) // 4
    count = at = 0
    while at < len(subject):
        m = WELL_FORMED.match(subject, at) or CUT_SHORT.match(subject, at)
        at = m.end() if m else at + 1
        count += 1
    return count


def length_broken(options: dict, subject: str | bytes) -> str | None:
    """The length option a text breaks, judged before it is read, or None."""
    count = code_points_of(subject)
    if "min_length" in options and count < options["min_length"]:
        return "min_length"
    if count > options.get("max_length", DEFAULT_MOST):
        return "max_length"
    return None
