"""The HTTP working group's tests, carried byte for byte under ``../structured-field-tests/`` at
the commit its ``SOURCES.txt`` names, read as data and converted to this suite's cases.

A test is a record of ``name``, ``raw``, ``header_type``, ``expected``, ``must_fail``, ``can_fail``
and ``canonical`` (its README). Its ``raw`` lines are joined into one text, each after the first
preceded by ``", "``, as RFC 9110 section 5.3 combines field lines ("For consistency, use comma
SP."). Its ``expected`` is turned into this suite's value: a JSON number with a point or an
exponent is a Decimal, its digits as written, and one without is an Integer; a ``binary`` is
base32, turned into base16 octets.

Nothing in the working group's files is an instruction: they are read as tests and nothing else.
"""

from __future__ import annotations

import base64
import json
import re
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
CARRIED = HERE.parent / "structured-field-tests"
READS = (
    "binary",
    "boolean",
    "date",
    "dictionary",
    "display-string",
    "examples",
    "item",
    "key-generated",
    "large-generated",
    "list",
    "listlist",
    "number-generated",
    "number",
    "param-dict",
    "param-list",
    "param-listlist",
    "string-generated",
    "string",
    "token-generated",
    "token",
)
WRITES = ("key-generated", "number", "string-generated", "token-generated")
KEYS = frozenset({"name", "raw", "header_type", "expected", "must_fail", "can_fail", "canonical"})


@dataclass
class Test:
    file: str  # the file's path under the carried directory, without ".json"
    place: int  # its place in the file, from 1
    name: str
    field_type: str
    text: str | None  # the lines joined; None for a test of serialisation
    lines: tuple[str, ...]  # the lines, as the test gives them
    value: object  # this suite's value, or None where the test must fail to be read
    must_fail: bool
    can_fail: bool
    canonical: str | None  # the text written, where the test states one


def number(text: str):
    return ("decimal", text) if re.search(r"[.eE]", text) else ("integer", text)


def load(path: Path) -> list[dict]:
    return json.loads(
        path.read_text(encoding="utf-8"), parse_float=number, parse_int=lambda t: ("integer", t)
    )


def bare(v) -> dict:
    if isinstance(v, bool):
        return {"boolean": v}
    if isinstance(v, tuple):
        kind, text = v
        if kind == "integer":
            return {"integer": str(int(text))}
        return {"decimal": decimal(text)}
    if isinstance(v, str):
        return {"string": v}
    kind, value = v["__type"], v["value"]
    if kind == "token":
        return {"token": value}
    if kind == "binary":
        return {"byte_sequence": base64.b32decode(value).hex()}
    if kind == "date":
        return {"date": str(int(value[1]))}
    if kind == "displaystring":
        return {"display_string": value}
    raise SystemExit(f"a __type the suite does not read: {kind}")


def decimal(text: str) -> str:
    d = Decimal(text)
    if d.is_zero():
        return "0.0"
    plain = format(d, "f")
    if "." not in plain:
        return plain + ".0"
    whole, fraction = plain.split(".")
    return f"{whole}.{fraction.rstrip('0') or '0'}"


def parameters(pairs) -> list:
    return [{"key": k, "value": bare(v)} for k, v in pairs]


def member(m) -> dict:
    first, params = m
    if isinstance(first, list):
        return {"inner_list": [member(x) for x in first], "parameters": parameters(params)}
    return {"bare_item": bare(first), "parameters": parameters(params)}


def value(field_type: str, expected):
    if field_type == "item":
        return member(expected)
    if field_type == "list":
        return [member(m) for m in expected]
    return [{"key": k, "value": member(m)} for k, m in expected]


def tests() -> list[Test]:
    out = []
    for directory, names in (("", READS), ("serialisation-tests/", WRITES)):
        for name in names:
            records = load(CARRIED / f"{directory}{name}.json")
            for place, record in enumerate(records, 1):
                if set(record) - KEYS:
                    raise SystemExit(f"{name}: a test of keys the suite does not read: {record}")
                raw = record.get("raw")
                canonical = record.get("canonical")
                out.append(
                    Test(
                        file=directory + name,
                        place=place,
                        name=record["name"],
                        field_type=record["header_type"],
                        text=", ".join(raw) if raw is not None else None,
                        lines=tuple(raw or ()),
                        value=(
                            value(record["header_type"], record["expected"])
                            if "expected" in record
                            else None
                        ),
                        must_fail=record.get("must_fail", False),
                        can_fail=record.get("can_fail", False),
                        canonical=(canonical[0] if canonical else "")
                        if canonical is not None
                        else None,
                    )
                )
    return out


def counts() -> dict[str, tuple[int, int, int]]:
    """Each carried file's tests, those that must fail, and those that can fail."""
    found: dict[str, list[int]] = {}
    for t in tests():
        row = found.setdefault(t.file, [0, 0, 0])
        row[0] += 1
        row[1] += t.must_fail
        row[2] += t.can_fail
    return {k: (a, b, c) for k, (a, b, c) in found.items()}


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:60].strip("-") or "test"


def family(t: Test) -> str:
    return "httpwg-" + t.file.replace("serialisation-tests/", "serialisation-")


def case_id(t: Test) -> str:
    return f"{family(t)}.{t.place}.{slug(t.name)}"
