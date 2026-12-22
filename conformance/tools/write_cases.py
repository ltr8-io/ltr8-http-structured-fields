"""Writes the suite's families into ``../cases/``.

usage: write_cases.py [--check]

Every answer is derived twice, by two means that share no code, and a case is written only where
the two agree; a disagreement stops the writer, since one of them is wrong:

- ``steps.py`` reads a field by RFC 9651 section 4.2, step by step, and writes a value by section
  4.1, step by step.
- ``machine.py`` reads it by a machine of states whose bare items are regular expressions judged by
  their parts, its values made by Python's ``int``, ``Decimal``, ``base64`` and UTF-8 decoder, and
  writes a value by expressions and ``Decimal.quantize``.

Each Integer or Decimal, Date and Byte Sequence ``steps.py`` reads is held as well to what the ltr8
library that reads it for this one answers, as that library's hub states it, through the map from
its refusal to this library's reason and index (``imports.py``). A value written is held to
ltr8-number's writer of a decimal for each Decimal it holds. A text written is read back by both
means, to the value it was written from, its Decimals rounded.

The HTTP working group's tests, carried under ``../structured-field-tests/``, are a third means
where they speak: a test that must fail is refused, one with a value is read to it, and its
canonical text is the text written. A test that can fail is answered as ``../cases/README.md``, The
choices, decides it.

Before any family is made, ``ANCHORS``, texts with the answers stated for them by hand, stop the
writer where the two means answer otherwise: a fault put into both at once. After the families are
made, ``needed`` names the classes each family must hold, apart from the lists that make its cases,
so that a class or a family dropped stops the writer.

``steps.py`` reads once more for each choice of The choices it can make the other way; a case whose
answer moves rests on that choice, and ``choices`` gives its id to the README's table, which
``check.py`` holds.

``--check`` writes nothing, and exits 1 if a file differs from what this script would write, is
missing, or is in ``../cases/`` and not written by it.
"""

from __future__ import annotations

import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import httpwg  # noqa: E402
import imports  # noqa: E402
import ltr8cases as lc  # noqa: E402
import machine  # noqa: E402
import steps  # noqa: E402

FORMATS = ("list", "dictionary", "item")
LENGTHS = ("min_length", "max_length")
MAX_LENGTH = 32_768  # where a case sets none
CEILING = 8 * MAX_LENGTH  # the greatest max_length
# The defaults a reading the other way of the default length is asked under.
OTHER_DEFAULTS = (16_384, 65_536)
READ_REASONS = (
    "NOT_ASCII",
    "TRAILING_TEXT",
    "SEPARATOR",
    "TRAILING_COMMA",
    "KEY",
    "BARE_ITEM",
    "INNER_LIST_SEPARATOR",
    "INNER_LIST_UNCLOSED",
    "NUMBER_DIGIT",
    "INTEGER_DIGITS",
    "DECIMAL_INTEGER_DIGITS",
    "DECIMAL_FRACTION_DIGITS",
    "DECIMAL_NO_FRACTION",
    "STRING_CHARACTER",
    "STRING_ESCAPE",
    "STRING_UNCLOSED",
    "BYTE_SEQUENCE_UNCLOSED",
    "BYTE_SEQUENCE_CHARACTER",
    "BYTE_SEQUENCE_PADDING",
    "BYTE_SEQUENCE_LENGTH",
    "BOOLEAN_VALUE",
    "DATE_DECIMAL",
    "DISPLAY_STRING_QUOTE",
    "DISPLAY_STRING_CHARACTER",
    "DISPLAY_STRING_ESCAPE",
    "DISPLAY_STRING_UTF8",
    "DISPLAY_STRING_UNCLOSED",
)
WRITE_REASONS = (
    "KEY",
    "INTEGER_RANGE",
    "DECIMAL_RANGE",
    "STRING_CHARACTER",
    "TOKEN",
    "DATE_RANGE",
    "DISPLAY_STRING_SCALAR",
)

# The choices of ../cases/README.md, in its order: the name, and the reading of steps.py that
# makes it the other way, or None where the cases that rest on it are named where they are made.
CHOICES = (
    ("escape-at-following", "escape-at-escape"),
    ("escape-character-first", "two-first"),
    ("length-at-content-start", "length-at-colon"),
    ("date-point-first", "date-in-order"),
    ("missing-padding-read", "refuse-missing-padding"),
    ("pad-bits-read", "refuse-pad-bits"),
    ("extra-padding-refused", "accept-extra-padding"),
    ("dates-to-fifteen-digits", "interoperable-dates"),
    ("structures-unbounded", "structure-bounds"),
    ("lines-joined", "lines-alone"),
    ("empty-written", "empty-refused"),
    ("default-length", None),
)
# The working group's tests that can fail, each answered by a choice.
CAN_FAIL = {
    ("binary", "unpadded"): ("missing-padding-read",),
    ("binary", "partially padded"): ("missing-padding-read", "pad-bits-read"),
    ("binary", "extra padding"): ("extra-padding-refused",),
    ("binary", "non-zero pad bits"): ("pad-bits-read",),
    ("date", "syntactic max date - 999,999,999,999,999"): ("dates-to-fifteen-digits",),
    ("date", "syntactic min date - -999,999,999,999,999"): ("dates-to-fifteen-digits",),
    ("display-string", "two lines display string"): ("lines-joined",),
    ("string", "two lines string"): ("lines-joined",),
}
# A choice met in a family of its own is that family's, and no row lists the family's cases.
OWN_FAMILY = {"default-length": "choice-length-limit"}


# Answers


def builds(options: dict) -> bool:
    most = options.get("max_length", MAX_LENGTH)
    least = options.get("min_length", 0)
    return 1 <= most <= CEILING and 0 <= least <= most


def length_refusal(options: dict, count: int, default: int = MAX_LENGTH) -> str | None:
    if count < options.get("min_length", 0):
        return "min_length"
    if count > options.get("max_length", default):
        return "max_length"
    return None


def count_octets(data: bytes) -> int:
    """Each well-formed character one, and each maximal subpart of an ill-formed sequence one."""
    return len(data.decode("utf-8", "replace"))


def first(answer_of, *args):
    try:
        return ("accepted", answer_of(*args))
    except (steps.Refused, machine.Stop) as refused:
        return ("refused", refused.reason, refused.index)


def read_answer(fmt: str, text: str, options: dict, alt=frozenset(), default=MAX_LENGTH):
    broken = length_refusal(options, len(text), default)
    if broken:
        return ("constraint", broken)
    return first(steps.read, fmt, text, alt, None if alt else imports.observe)


def octets_answer(fmt: str, data: bytes, options: dict, alt=frozenset(), default=MAX_LENGTH):
    broken = length_refusal(options, count_octets(data), default)
    if broken:
        return ("constraint", broken)
    return first(steps.read_octets, fmt, data, alt)


def machine_answer(fmt: str, subject, options: dict):
    if not machine.parser_made(options):
        return ("options",)
    broken = machine.length_broken(options, subject)
    if broken:
        return ("constraint", broken)
    if isinstance(subject, bytes):
        return first(machine.read_octets, fmt, subject)
    return first(machine.read, fmt, subject)


def write_answer(fmt: str, value, alt=frozenset()):
    try:
        return ("written", steps.write(fmt, value, alt))
    except steps.Refused as refused:
        return ("refused", refused.reason)


def machine_write(fmt: str, value):
    try:
        return ("written", machine.write(fmt, value))
    except machine.Stop as stop:
        return ("refused", stop.reason)


def decimals(value) -> list[str]:
    if isinstance(value, dict):
        if "decimal" in value and len(value) == 1:
            return [value["decimal"]]
        return [d for v in value.values() for d in decimals(v)]
    if isinstance(value, list):
        return [d for v in value for d in decimals(v)]
    return []


def rounded(value):
    """The value with each Decimal as section 4.1.5 writes it, to three places."""
    if isinstance(value, dict):
        if "decimal" in value and len(value) == 1:
            return {"decimal": machine.rounded_decimal(value["decimal"])}
        return {k: rounded(v) for k, v in value.items()}
    if isinstance(value, list):
        return [rounded(v) for v in value]
    return value


def jsonable(value):
    """A value with every string a text value of the contract: an array of code points exactly
    where it holds a lone surrogate."""
    if isinstance(value, dict):
        return {k: jsonable(v) for k, v in value.items()}
    if isinstance(value, list):
        return [jsonable(v) for v in value]
    if isinstance(value, str):
        return lc.text(value)
    return value


def as_python(value):
    """The inverse of ``jsonable``."""
    if lc.is_code_points(value):
        return lc.as_text(value)
    if isinstance(value, dict):
        return {k: as_python(v) for k, v in value.items()}
    if isinstance(value, list):
        return [as_python(v) for v in value]
    return value


class Suite:
    def __init__(self):
        self.families: list[lc.Family] = []
        self.rests: dict[str, list[str]] = {name: [] for name, _ in CHOICES}
        self.imports_cases: list[dict] = []

    def family(self, name: str, about: str) -> list[dict]:
        family = lc.Family(name, about, [])
        self.families.append(family)
        return family.cases

    def rest(self, cid: str, *names: str) -> None:
        family = cid.split(".", maxsplit=1)[0]
        for name in names:
            if OWN_FAMILY.get(name) != family and cid not in self.rests[name]:
                self.rests[name].append(cid)

    def read(self, cases, cid, fmt, text, options=None, oracle=None, rests=(), lines=()) -> tuple:
        """A case of a text read as ``fmt``: its answer derived twice, and held to ``oracle``, a
        working group's test, where one is given."""
        options = options or {}
        case: dict = {"id": cid, "format": fmt}
        if options:
            case["options"] = dict(options)
        if not builds(options):
            if machine_answer(fmt, text, options) != ("options",):
                raise SystemExit(f"{cid}: steps makes no parser of {options}, and machine does")
            case["refused"] = {"options": True}
            cases.append(case)
            return ("options",)
        octets = isinstance(text, bytes)
        if octets:
            case["octets"] = text.hex()
            answer = octets_answer(fmt, text, options)
        else:
            case["input"] = lc.text(text)
            answer = read_answer(fmt, text, options)
        other = machine_answer(fmt, text, options)
        if answer != other:
            raise SystemExit(f"{cid}: {fmt} {text[:80]!r}: steps {answer[:3]}, machine {other[:3]}")
        if answer[0] == "accepted":
            value = answer[1]
            written = written_text(cid, fmt, value)
            case["accepted"] = jsonable(value)
            case["written"] = written
        elif answer[0] == "refused":
            case["refused"] = {"reason": answer[1], "index": answer[2]}
        else:
            case["refused"] = {"constraint": answer[1]}
        if oracle is not None:
            held(cid, oracle, answer, case.get("written"))
        self.moves(cid, fmt, text, options, answer, lines)
        self.rest(cid, *rests)
        cases.append(case)
        return answer

    def moves(self, cid, fmt, text, options, answer, lines=()) -> None:
        """Gives the case to each choice whose reading the other way answers it otherwise."""
        of = octets_answer if isinstance(text, bytes) else read_answer
        if len(lines) > 1:
            # RFC 9651 section 4.2: "Parsers MAY fail when processing a field value spread
            # across multiple field lines, when one of those lines does not parse as that field."
            alone = [read_answer(fmt, line, options)[0] for line in lines]
            other = ("refused", steps.ALT, 0) if set(alone) != {"accepted"} else answer
            if other != answer:
                self.rest(cid, "lines-joined")
        for name, switch in CHOICES:
            if switch is None or switch in ("empty-refused", "lines-alone"):
                continue
            if of(fmt, text, options, frozenset({switch})) != answer:
                self.rest(cid, name)
        if "max_length" not in options and any(
            of(fmt, text, options, frozenset(), default) != answer for default in OTHER_DEFAULTS
        ):
            self.rest(cid, "default-length")
        if answer[0] == "accepted" and fmt != "item" and not answer[1]:
            self.rest(cid, "empty-written")

    def write(self, cases, cid, fmt, value, oracle=None) -> tuple:
        """A case of a value written as ``fmt``."""
        answer = write_answer(fmt, value)
        other = machine_write(fmt, value)
        if answer != other:
            raise SystemExit(f"{cid}: {fmt} written: steps {answer}, machine {other}")
        case = {"id": cid, "format": fmt, "value": jsonable(value)}
        if answer[0] == "written":
            written_back(cid, fmt, value, answer[1])
            case["written"] = answer[1]
        else:
            case["refused"] = {"reason": answer[1]}
        if oracle is not None:
            if oracle.must_fail != (answer[0] == "refused"):
                raise SystemExit(f"{cid}: the working group's test answers otherwise: {answer}")
            if answer[0] == "written" and oracle.canonical != answer[1]:
                raise SystemExit(f"{cid}: written {answer[1]!r}, canonical {oracle.canonical!r}")
        if write_answer(fmt, value, frozenset({"empty-refused"})) != answer:
            self.rest(cid, "empty-written")
        cases.append(case)
        return answer


def written_text(cid: str, fmt: str, value) -> str:
    """The text a value read is written as, by both means, and read back to it."""
    answer = write_answer(fmt, value)
    if answer != machine_write(fmt, value) or answer[0] != "written":
        raise SystemExit(f"{cid}: the value read is written {answer}, {machine_write(fmt, value)}")
    written_back(cid, fmt, value, answer[1])
    return answer[1]


def written_back(cid: str, fmt: str, value, text: str) -> None:
    for decimal in decimals(value):
        if imports.decimal_text(decimal) != machine.rounded_decimal(decimal):
            raise SystemExit(f"{cid}: ltr8-number writes {decimal} otherwise")
    want = rounded(value)
    for name, read in (("steps", steps.read), ("machine", machine.read)):
        try:
            back = read(fmt, text)
        except (steps.Refused, machine.Stop) as refused:
            raise SystemExit(
                f"{cid}: {text[:60]!r} written is refused by {name}: {refused}"
            ) from None
        if back != want:
            raise SystemExit(f"{cid}: {text[:60]!r} reads back by {name} to {back}, not {want}")


def held(cid: str, test: httpwg.Test, answer: tuple, written: str | None) -> None:
    """A case held to the working group's test it is converted from."""
    if test.must_fail:
        if answer[0] != "refused":
            raise SystemExit(f"{cid}: the test must fail, and the suite answers {answer[0]}")
        return
    if answer[0] != "accepted":
        if test.can_fail:
            return
        raise SystemExit(f"{cid}: the test reads {test.value}, and the suite refuses: {answer}")
    if answer[1] != test.value:
        raise SystemExit(f"{cid}: read {answer[1]}, where the test reads {test.value}")
    canonical = test.canonical if test.canonical is not None else test.text
    if written != canonical:
        raise SystemExit(f"{cid}: written {written!r}, where the test's canonical is {canonical!r}")


# The families


def families() -> tuple[list[lc.Family], list[lc.Family]]:
    return suite_built().families, []


def choices() -> dict[str, list[str]]:
    """The ids of the cases outside the ``choice-`` families that rest on each choice."""
    w = suite_built()
    return {name: list(w.rests[name]) for name, _ in CHOICES}


_BUILT: list[Suite] = []


def suite_built() -> Suite:
    if not _BUILT:
        anchors()
        w = Suite()
        for make in MAKERS:
            make(w)
        complete(w)
        _BUILT.append(w)
    return _BUILT[0]


def char_name(c: str) -> str:
    return f"x{ord(c):02x}"


ASCII = [chr(c) for c in range(0x80)]
# Characters beyond ASCII the suite reads: C1 controls, a no-break space, Latin-1 letters, a
# separator and a mark beyond ASCII, a byte order mark, the replacement character, two beyond the
# Basic Multilingual Plane, and a lone surrogate of each half.
BEYOND = [
    "\u0080",
    "\u009f",
    "\u00a0",
    "\u00e9",
    "\u00ff",
    "\u0100",
    "\u2028",
    "\u0301",
    "\ufeff",
    "\ufffd",
    "\U0001d400",
    "\U0001f600",
    "\ud800",
    "\udfff",
]
SWEEP = ASCII + BEYOND


def working_group(w: Suite) -> None:
    by_family: dict[str, list[dict]] = {}
    for test in httpwg.tests():
        name = httpwg.family(test)
        if name not in by_family:
            source = test.file + ".json"
            by_family[name] = w.family(
                name,
                f"The HTTP working group's tests of {source}, at the commit"
                " ../structured-field-tests/SOURCES.txt names, each with this library's answer.",
            )
        cases = by_family[name]
        cid = httpwg.case_id(test)
        rests = CAN_FAIL.get((test.file, test.name), ()) if test.can_fail else ()
        if test.can_fail and not rests:
            raise SystemExit(f"{cid}: a test that can fail, and no choice answers it")
        if test.text is None:
            w.write(cases, cid, test.field_type, test.value, oracle=test)
        else:
            w.read(cases, cid, test.field_type, test.text, oracle=test, lines=test.lines)
            if rests and not all(cid in w.rests[name] for name in rests):
                raise SystemExit(f"{cid}: can fail, and rests on none of {rests} when computed")


def rfc_examples(w: Suite) -> None:
    cases = w.family(
        "rfc-examples",
        "The field values RFC 9651 gives as examples in sections 2, 3 and 4.2, each read as the"
        " type its example names and written canonically.",
    )
    examples = [
        ("item", '2; foourl="https://foo.example.com/"'),
        ("list", "sugar, tea, rum"),
        ("list", '("foo" "bar"), ("baz"), ("bat" "one"), ()'),
        ("list", '("foo"; a=1;b=2);lvl=5, ("bar" "baz");lvl=1'),
        ("list", 'abc;a=1;b=2; cde_456, (ghi;jk=4 l);q="9";r=w'),
        ("item", "1; a; b=?0"),
        ("dictionary", 'en="Applepie", da=:w4ZibGV0w6ZydGU=:'),
        ("dictionary", "a=?0, b, c; foo=bar"),
        ("dictionary", "rating=1.5, feelings=(joy sadness)"),
        ("dictionary", "a=(1 2), b=3, c=4;aa=bb, d=(5 6);valid"),
        ("dictionary", "foo=1, bar=2"),
        ("item", "5"),
        ("item", "5; foo=bar"),
        ("item", "42"),
        ("item", "4.5"),
        ("item", '"hello world"'),
        ("item", "foo123/456"),
        ("item", ":cHJldGVuZCB0aGlzIGlzIGJpbmFyeSBjb250ZW50Lg==:"),
        ("item", "?1"),
        ("item", "@1659578233"),
        ("item", '%"This is intended for display to %c3%bcsers."'),
    ]
    for k, (fmt, text) in enumerate(examples, 1):
        w.read(cases, f"rfc-examples.{k}", fmt, text)
    # The examples of fields on two lines, joined as RFC 9110 section 5.3 joins them.
    for name, fmt, lines in (
        ("list", "list", ["sugar, tea", "rum"]),
        ("dictionary", "dictionary", ["foo=1", "bar=2"]),
        ("string", "item", ['"foo', 'bar"']),
    ):
        w.read(cases, f"rfc-examples.lines.{name}", fmt, ", ".join(lines), lines=lines)


def each(w: Suite, cases: list, prefix: str, fmt: str, texts) -> None:
    for k, text in enumerate(texts, 1):
        w.read(cases, f"{prefix}.{k}", fmt, text)


def lists(w: Suite) -> None:
    cases = w.family(
        "lists",
        "Lists, RFC 9651 section 4.2.1: members of each kind, their separators, a trailing comma,"
        " an empty member, and text where a separator belongs.",
    )
    each(
        w,
        cases,
        "lists.members",
        "list",
        [
            "a",
            "a, b",
            "a,b",
            "a ,b",
            "a\t,\tb",
            "a,\t b",
            "1, 2, 3",
            "a, (b c), d",
            '1, 1.5, "s", t, :AA==:, ?1, @1, %"d"',
            "(), ()",
            "a;k=1, b;k=2",
            "a, a, a",
        ],
    )
    each(
        w,
        cases,
        "lists.separators",
        "list",
        [
            "a,",
            "a, ",
            "a,\t",
            "a, b,",
            ",a",
            ", a",
            "a,,b",
            "a, , b",
            "a b",
            "a;k b",
            "a=1",
            "a)",
            "(a) b",
            'a"b"',
            "1 2",
            "a,  ,",
            "a\nb",
            "a;b c",
            "?1?0",
            "a\u0000",
        ],
    )


def dictionaries(w: Suite) -> None:
    cases = w.family(
        "dictionaries",
        "Dictionaries, RFC 9651 section 4.2.2: members with and without a value, a key given"
        " again, Inner Lists as values, separators and keys refused.",
    )
    each(
        w,
        cases,
        "dictionaries.members",
        "dictionary",
        [
            "a=1",
            "a",
            "a;k=1",
            "a=1, b",
            "a, b=2",
            "a=1, a=2",
            "a=1, b=2, a=3",
            "a=1,b=2",
            "a=1 ,b=2",
            "a=1,\tb=2",
            "a=(1 2)",
            "a=(1 2);k",
            "a=?1",
            "a=?1;k=1",
            "a=?0",
            "a=1;k",
            "a=(), b=()",
            "a, a",
            "a=1, a",
            "a=(1), a=2",
            "*=1",
            "a.b-c_d*=1",
            "a=1;k=1, a=2;j=2",
        ],
    )
    each(
        w,
        cases,
        "dictionaries.refused",
        "dictionary",
        [
            "a=1,",
            "a=1, ",
            ",a=1",
            "a=1,,b=2",
            "a=",
            "a=,b=1",
            "=1",
            "A=1",
            "aB=1",
            "a b",
            "a=1 b=2",
            "1=1",
            "a=1;",
            "a==1",
            "a=(1",
            "a=((1))",
            "a:1",
            "a=1\t",
            "a\t=1",
            "-a=1",
            "a=1, B=2",
        ],
    )


def items(w: Suite) -> None:
    cases = w.family(
        "items",
        "Items, RFC 9651 section 4.2.3, read alone as a field: text after the Item, and what"
        " no Item may be.",
    )
    each(
        w,
        cases,
        "items.read",
        "item",
        [
            "a",
            "a;k=1",
            "a b",
            "a, b",
            "a;k b",
            "(a)",
            "a)",
            "a=1",
            ",a",
            "a,",
            "a;",
            "a;k=",
            "a\t",
            "a  ",
            "a ;k=1",
            '"a" "b"',
        ],
    )


def inner_lists(w: Suite) -> None:
    cases = w.family(
        "inner-lists",
        "Inner Lists, RFC 9651 section 4.2.1.2, in Lists and Dictionaries and nowhere else: their"
        " spaces, their parameters, an Inner List left open, and one nested.",
    )
    texts = [
        "()",
        "( )",
        "(1)",
        "(1 2)",
        "(1  2)",
        "( 1 2 )",
        "(1\t2)",
        "(1,2)",
        "(1;a 2;b);c",
        "((1))",
        "(1 (2))",
        "(",
        "(1",
        "(1 ",
        "( ",
        "(1;",
        "(1;a=",
        "(1)a",
        "(1))",
        "(1) (2)",
        "(1)(2)",
        "(1);a=(2)",
        "(1)\t;a",
        '("a" b :AA==: ?0 @0 %"x" 1.5)',
        "(a=1)",
        "(1;a=1;b)",
        "(1 2",
        "(1 2\t)",
        "(\t1)",
        "(1 2 )",
        '("a)',
        "(:ab)",
    ]
    each(w, cases, "inner-lists.list", "list", texts)
    each(w, cases, "inner-lists.dictionary", "dictionary", ["k=" + t for t in texts])
    each(w, cases, "inner-lists.elsewhere", "item", ["(1)", "()", "a;k=(1)", "a;k=()"])
    each(w, cases, "inner-lists.parameter", "list", ["a;k=(1)", "(1);k=(2)", "(a;k=(1))"])


def parameters(w: Suite) -> None:
    cases = w.family(
        "parameters",
        "Parameters, RFC 9651 section 4.2.3.2, on Items, on Inner Lists, on their members and on"
        " Dictionary members: a key alone, a key given again, spaces about them, and a value of"
        " each type.",
    )
    texts = [
        "a;k",
        "a;k=1",
        "a;k=1;k=2",
        "a;k=1;j=2;k=3",
        "a; k=1",
        "a;  k=1",
        "a;\tk=1",
        "a;k =1",
        "a;k= 1",
        "a;=1",
        "a;",
        "a;K=1",
        "a;k=?1",
        "a;k=?0",
        "a;k=",
        "a;*k=1",
        "a;k.k-k_k*=1",
        "a;k=1;",
        "a;;k",
        "a;k;j;m",
        "a;k=-1.5",
        'a;k="s"',
        "a;k=t",
        "a;k=:AA==:",
        "a;k=@1",
        'a;k=%"d"',
        "a;k=k=1",
        "a;k=1 ;j",
    ]
    for context, fmt, shape in (
        ("item", "item", "{}"),
        ("list", "list", "{}, z"),
        ("inner", "list", "({} z)"),
        ("dictionary", "dictionary", "m={}"),
    ):
        each(w, cases, f"parameters.{context}", fmt, [shape.format(t) for t in texts])
    each(w, cases, "parameters.inner-list", "list", ["(a)" + t[1:] for t in texts])
    each(w, cases, "parameters.true-member", "dictionary", ["a" + t[1:] for t in texts])


# Whitespace: each place a member, a separator or a parameter has, in each format.
PLACES = {
    "list": [
        "{w}a, b",
        "a, b{w}",
        "a{w}, b",
        "a,{w}b",
        "({w}a b)",
        "(a{w}b)",
        "(a b{w})",
        "a;{w}k=1",
        "a{w};k=1",
        "a;k{w}=1",
        "a;k={w}1",
        "(a){w};k=1",
        "(a;{w}k)",
    ],
    "dictionary": [
        "{w}a=1, b=2",
        "a=1, b=2{w}",
        "a=1{w}, b=2",
        "a=1,{w}b=2",
        "a{w}=1",
        "a={w}1",
        "a=({w}1 2)",
        "a=(1{w}2)",
        "a;{w}k=1",
    ],
    "item": ["{w}a", "a{w}", "a;{w}k=1", "a{w};k=1", "a;k{w}=1", "a;k={w}1"],
}
SPACES = [
    " ",
    "\t",
    "\n",
    "\r",
    "\x0b",
    "\x0c",
    "\x00",
    "  ",
    " \t",
    "\t ",
    "\r\n",
    "\u00a0",
    "\u3000",
]


def whitespace(w: Suite) -> None:
    cases = w.family(
        "whitespace",
        "Spaces, tabs and other whitespace in each place of each format: where RFC 9651 reads SP,"
        " where it reads OWS, and where it reads neither.",
    )
    for fmt, places in PLACES.items():
        for p, place in enumerate(places, 1):
            for space in SPACES:
                name = "-".join(char_name(c) for c in space)
                w.read(cases, f"whitespace.{fmt}.{p}.{name}", fmt, place.format(w=space))


def empty_fields(w: Suite) -> None:
    cases = w.family(
        "empty-fields",
        "The empty text, and texts of whitespace alone, read as each format: an empty List and"
        " Dictionary, and no Item.",
    )
    for fmt in FORMATS:
        each(
            w, cases, f"empty-fields.{fmt}", fmt, ["", " ", "   ", "\t", " \t", "\t ", "\n", "\r\n"]
        )


# A bare item in each place one stands: alone, in a List, in an Inner List, as a parameter's value
# and as a Dictionary's.
CONTEXTS = (
    ("item", "item", "{}"),
    ("list", "list", "{}, z"),
    ("inner", "list", "(y {} z)"),
    ("parameter", "item", "y;k={}"),
    ("dictionary", "dictionary", "k={}, z"),
)


def in_contexts(w: Suite, cases: list, prefix: str, texts, contexts=CONTEXTS) -> None:
    for name, fmt, shape in contexts:
        for k, text in enumerate(texts, 1):
            w.read(cases, f"{prefix}.{name}.{k}", fmt, shape.format(text))


DIGITS15 = "123456789012345"


def integers(w: Suite) -> None:
    cases = w.family(
        "integers",
        "Integers, RFC 9651 section 4.2.4, in each place a bare item stands: one to fifteen digits"
        " and sixteen, a sign, a sign alone, -0, leading zeros, and what may follow.",
    )
    texts = [
        "0",
        "1",
        "-1",
        "-0",
        "00",
        "007",
        "-007",
        *(DIGITS15[:k] for k in range(2, 16)),
        DIGITS15 + "6",
        DIGITS15 + "67",
        "-" + DIGITS15,
        "-" + DIGITS15 + "6",
        "0" * 15,
        "0" * 16,
        "0" * 14 + "1",
        "0" * 15 + "1",
        "-" + "0" * 15,
        "-" + "0" * 16,
        "999999999999999",
        "-999999999999999",
        "1000000000000000",
        "-1000000000000000",
        "-",
        "--1",
        "-a",
        "- 1",
        "+1",
        "1a",
        "1e5",
        "1E5",
        "0x1F",
        "1_000",
        "-;",
        "1-2",
    ]
    in_contexts(w, cases, "integers", texts)


def decimal_texts(w: Suite) -> None:
    cases = w.family(
        "decimals",
        "Decimals, RFC 9651 section 4.2.4, in each place a bare item stands: twelve digits before"
        " the point and thirteen, three after it and four, a point with nothing after it, a point"
        " first, two points, signs and zeros.",
    )
    twelve = DIGITS15[:12]
    texts = [
        "0.0",
        "1.5",
        "-1.5",
        "-0.0",
        "1.230",
        "001.5",
        "1.000",
        "0.001",
        "-0.001",
        twelve + ".1",
        twelve + ".123",
        twelve + ".1234",
        DIGITS15[:13] + ".1",
        DIGITS15[:14] + ".1",
        DIGITS15 + ".1",
        DIGITS15 + "6.1",
        "1.1234",
        "-1.1234",
        "1.12345",
        ".5",
        "-.5",
        "1.",
        "-1.",
        "1..5",
        "1.5.5",
        "1.a",
        twelve + ".",
        DIGITS15[:13] + ".",
        "999999999999.999",
        "-999999999999.999",
        "1.5e3",
        "0" * 12 + ".5",
        "0" * 13 + ".5",
        "1." + "0" * 3,
        "1." + "0" * 4,
        "-0.000",
    ]
    in_contexts(w, cases, "decimals", texts)


def strings(w: Suite) -> None:
    cases = w.family(
        "strings",
        "Strings, RFC 9651 section 4.2.5: every ASCII character and characters beyond it inside"
        " quotes and after a backslash, an escape at the end, and a String left open.",
    )
    contexts = (("item", "item", "{}"), ("list", "list", "{}, z"))
    in_contexts(w, cases, "strings.inside", ['"a' + c + 'b"' for c in SWEEP], contexts)
    in_contexts(w, cases, "strings.escaped", ['"\\' + c + '"' for c in SWEEP], contexts)
    in_contexts(
        w,
        cases,
        "strings.forms",
        [
            '""',
            '"abc',
            '"\\',
            '"a\\"',
            '"\\\\"',
            '"\\""',
            '"a\x01',
            '"a\\x',
            "'abc'",
            '"a"b',
            '"',
            '"\\"\\\\"',
            '" "',
            '"a\\',
        ],
        contexts,
    )


def tokens(w: Suite) -> None:
    cases = w.family(
        "tokens",
        "Tokens, RFC 9651 section 4.2.6: every ASCII character and characters beyond it as the"
        " first character of a bare item and as a later one of a Token.",
    )
    contexts = (("item", "item", "{}"), ("list", "list", "{}, z"))
    in_contexts(w, cases, "tokens.first", [c + "a" for c in SWEEP], contexts)
    in_contexts(w, cases, "tokens.later", ["a" + c + "b" for c in SWEEP], contexts)
    in_contexts(
        w,
        cases,
        "tokens.forms",
        ["*", "*a", "a:b/c", "A", "Z9", "a*", "foo123/456", "text/html", "a:", "a/"],
        contexts,
    )


def keys(w: Suite) -> None:
    cases = w.family(
        "keys",
        "Keys, RFC 9651 section 4.2.3.3: every ASCII character and characters beyond it as the"
        " first and as a later character of a Dictionary's key and of a parameter's.",
    )
    for c in SWEEP:
        name = char_name(c)
        w.read(cases, f"keys.member-first.{name}", "dictionary", c + "a=1")
        w.read(cases, f"keys.member-later.{name}", "dictionary", "a" + c + "b=1")
        w.read(cases, f"keys.parameter-first.{name}", "item", "x;" + c + "a=1")
        w.read(cases, f"keys.parameter-later.{name}", "item", "x;a" + c + "b=1")


def byte_sequences(w: Suite) -> None:
    cases = w.family(
        "byte-sequences",
        "Byte Sequences, RFC 9651 section 4.2.7: every ASCII character and characters beyond it"
        " in the content, padding present, absent, short, misplaced and too long, bits past the"
        " last octet, and a Byte Sequence left open.",
    )
    contexts = (("item", "item", "{}"), ("list", "list", "{}, z"))
    in_contexts(w, cases, "byte-sequences.content", [":" + c + "AAA:" for c in SWEEP], contexts)
    padded = [":" + "TWFuTWFuT"[:k] + "=" * e + ":" for k in range(10) for e in range(4)]
    in_contexts(w, cases, "byte-sequences.padding", padded, contexts)
    misplaced = [":" + "TWFu"[:k] + "=" + "TWFu"[k:] + ":" for k in range(5)]
    in_contexts(
        w,
        cases,
        "byte-sequences.misplaced",
        [
            *misplaced,
            ":TQ=A:",
            ":TQ==TQ==:",
            ":TWFu=TWFu:",
            ":T=WFu:",
            ":=:",
            ":==:",
            ":===:",
            ":====:",
        ],
        contexts,
    )
    in_contexts(
        w,
        cases,
        "byte-sequences.bits",
        [
            ":iZ==:",
            ":iR==:",
            ":TR==:",
            ":TR:",
            ":TWF=:",
            ":TWG=:",
            ":TWH:",
            ":////:",
            ":/w==:",
            ":/x==:",
        ],
        contexts,
    )
    in_contexts(
        w,
        cases,
        "byte-sequences.forms",
        [
            ":",
            "::",
            ":abc",
            ":abc=",
            ":TWFu",
            "::AA==:",
            ":-_:",
            ":TW Fu:",
            ":TWFu:TWFu:",
            ":TWFu::",
        ],
        contexts,
    )


def booleans(w: Suite) -> None:
    cases = w.family(
        "booleans",
        "Booleans, RFC 9651 section 4.2.8: a question mark before every ASCII character and"
        " characters beyond it, alone, and before more digits.",
    )
    contexts = (("item", "item", "{}"), ("list", "list", "{}, z"))
    in_contexts(w, cases, "booleans.after", ["?" + c for c in SWEEP], contexts)
    in_contexts(
        w, cases, "booleans.forms", ["?", "?10", "?true", "?01", "??1", "?1;k", "?0 "], contexts
    )


def dates(w: Suite) -> None:
    cases = w.family(
        "dates",
        "Dates, RFC 9651 section 4.2.9, in each place a bare item stands: an Integer after the @,"
        " fifteen digits and sixteen, a sign, leading zeros, a Decimal and what is no Integer.",
    )
    texts = [
        "@0",
        "@-0",
        "@1659578233",
        "@-1659578233",
        "@007",
        "@" + DIGITS15,
        "@" + DIGITS15 + "6",
        "@-" + DIGITS15,
        "@-" + DIGITS15 + "6",
        "@" + "0" * 15 + "1",
        "@",
        "@-",
        "@+1",
        "@ 1",
        "@a",
        "@1.5",
        "@1.",
        "@-1.5",
        "@1.1234",
        "@1.123",
        "@" + DIGITS15[:14] + ".5",
        "@" + DIGITS15[:13] + ".5",
        "@" + DIGITS15[:12] + ".5",
        "@" + DIGITS15 + "6.5",
        "@1e5",
        "@@1",
        "@-.5",
        "@.5",
        "@1..5",
        "@253402214400",
        "@-62135596800",
        "@999999999999999",
        "@-999999999999999",
    ]
    in_contexts(w, cases, "dates", texts)


def display_strings(w: Suite) -> None:
    cases = w.family(
        "display-strings",
        "Display Strings, RFC 9651 section 4.2.10: every octet escaped, upper-case and other"
        " hexadecimal digits refused, every ASCII character and characters beyond it unescaped,"
        " UTF-8 of each kind and ill-formed of each kind, and a Display String left open.",
    )
    for octet in range(256):
        w.read(cases, f"display-strings.escaped.x{octet:02x}", "item", f'%"%{octet:02x}"')
    upper = [
        "A0",
        "0A",
        "aF",
        "Fa",
        "FF",
        "C3%BC",
        "G0",
        "0G",
        "g0",
        "0g",
        " 0",
        "0 ",
        "+1",
        "-1",
        "x0",
        '0"',
        "%%",
        "%0",
    ]
    for k, hexadecimal in enumerate(upper, 1):
        w.read(cases, f"display-strings.hexadecimal.{k}", "item", f'%"%{hexadecimal}"')
    for c in SWEEP:
        w.read(cases, f"display-strings.unescaped.{char_name(c)}", "item", '%"a' + c + 'b"')
    utf8 = [
        "c280",
        "dfbf",
        "c180",
        "c080",
        "c0af",
        "e0a080",
        "e09f80",
        "ed9fbf",
        "eda080",
        "edbfbf",
        "ee8080",
        "efbfbf",
        "f0908080",
        "f08f8080",
        "f48fbfbf",
        "f4908080",
        "f5808080",
        "ff",
        "80",
        "bf",
        "e282",
        "e2",
        "e28241",
        "f09f98",
        "f09f9880",
        "c3bcc3bc",
        "efbbbf",
        "e282ac80",
        "c3",
        "f0288c28",
        "c328",
    ]
    for hexadecimal in utf8:
        escaped = "".join("%" + hexadecimal[k : k + 2] for k in range(0, len(hexadecimal), 2))
        w.read(cases, f"display-strings.utf8.{hexadecimal}", "item", '%"a' + escaped + '"')
        w.read(
            cases,
            f"display-strings.utf8-raw.{hexadecimal}",
            "item",
            '%"' + escaped.replace("%41", "A").replace("%28", "(") + 'z"',
        )
    forms = [
        "%",
        '%"',
        "%x",
        '% "',
        '%"abc',
        '%"%',
        '%"%a',
        '%"%a"',
        '%""',
        '%"%22%25"',
        "%'x'",
        '%"%ff',
        '%"a\\"',
        '%"\\"',
        '%"%ff%G0"',
        '%"\x01%ff"',
        '%"%ff\x01"',
        '%"%e2%82"',
        '%"%G',
        '%"%"',
        '%"%x',
    ]
    in_contexts(
        w,
        cases,
        "display-strings.forms",
        forms,
        (("item", "item", "{}"), ("list", "list", "{}, z")),
    )


def beyond_ascii(w: Suite) -> None:
    cases = w.family(
        "beyond-ascii",
        "A character beyond ASCII in each place of a field, of each format: refused at its place"
        " by RFC 9651 section 4.2's first step, before any other fault, earlier ones among them.",
    )
    bases = [
        ("list", 'a, "b", (c;k=1 %"d"), :AA==:'),
        ("dictionary", 'a=1, b="x";k, c=(1 2)'),
        ("item", '"abc";k=@1'),
    ]
    for fmt, base in bases:
        for place in range(len(base) + 1):
            for c in [*BEYOND[::3], "😀"]:
                text = base[:place] + c + base[place:]
                w.read(cases, f"beyond-ascii.{fmt}.{place}.{char_name(c)}", fmt, text)
    faulty = ["a,,b", '"a', "(1", ":!:", "a;K", "1.", "?2", '%"%G0"']
    for k, text in enumerate(faulty, 1):
        for c in BEYOND:
            w.read(cases, f"beyond-ascii.after-fault.{k}.{char_name(c)}", "list", text + c)
            w.read(cases, f"beyond-ascii.before-fault.{k}.{char_name(c)}", "list", c + text)


def no_utf8(w: Suite) -> None:
    cases = w.family(
        "no-utf8",
        "Octets that are no UTF-8, read by each format: refused at the first octet beyond ASCII,"
        " whatever precedes it and whatever it begins, continues or cuts short.",
    )
    texts = [
        b"\x80",
        b"\xff",
        b"\xbf",
        b"a\x80",
        b'"\xc3"',
        b"\xc3\xa9\x80",
        b"\xed\xa0\x80",
        b"\xe2\x82",
        b"a, b\xbf",
        b'%"%c3\xbc"',
        b"a,,\xc3",
        b"\xc0\xaf",
        b"(1 \xf4\x90\x80\x80)",
        b"a;k=\xfe",
        b"\xf0\x9f\x98",
    ]
    for fmt in FORMATS:
        for k, data in enumerate(texts, 1):
            w.read(cases, f"no-utf8.{fmt}.{k}", fmt, data)


# Faults that a member of a List holds within itself, each refused before the member ends.
FAULTS = [
    "1234567890123456",
    "1.",
    "-",
    "1.1234",
    '"\x01"',
    '"\\a"',
    "?2",
    ":!:",
    ":T=:",
    ":TQ=A:",
    "@1.5",
    "%x",
    '%"\x01"',
    '%"%G0"',
    '%"%ff"',
    "(1\t2)",
    "a;K",
    "a;k=$",
    "$",
    "1234567890123.5",
]


def first_fault(w: Suite) -> None:
    cases = w.family(
        "first-fault",
        "Fields of two faults: every ordered pair of faults in two members of a List, refused for"
        " the first, and faults within one part that RFC 9651 judges in an order of its own.",
    )
    for a, one in enumerate(FAULTS, 1):
        for b, two in enumerate(FAULTS, 1):
            if a != b:
                w.read(cases, f"first-fault.pair.{a}.{b}", "list", f"{one}, {two}")
    each(
        w,
        cases,
        "first-fault.within",
        "list",
        [
            ":a!b",
            ":a=!:",
            ":T=WFu:",
            ":=a!:",
            '"a\x01',
            '"\\a',
            '%"%ff%G"',
            '%"\x01',
            '%"%G',
            "(1\t",
            "(1 2",
            "a, (b",
            "@1234567890123456.5",
            "@12345678901234.5",
            "1234567890123456.5",
            "@-.5",
            "a;k=1.;j",
            '"a\\',
            '%"%ff"x',
            "a=1",
        ],
    )


def imported(w: Suite) -> None:
    cases = w.family(
        "imports",
        "The texts of the issues that give this library its imports, ltr8-io/ltr8-number#72's"
        " numbers, ltr8-io/ltr8-bytes#55's base64 and ltr8-io/ltr8-datetime#58's counts, as"
        " RFC 9651 fields, each answered as the import's refusal maps to this library's.",
    )
    numbers = [
        "123456789012345",
        "1234567890123456",
        "0000000000000001",
        "-000000000000001",
        "123456789012.123",
        "1234567890123.0",
        "1234567890123.",
        "1.1234",
        "-1.1234",
        "1.230",
        "1.",
        "1..4",
        "- 42",
    ]
    each(w, cases, "imports.number.item", "item", numbers)
    each(w, cases, "imports.number.list", "list", [*numbers, "1234567890123456, 1", "1.5.4"])
    base64 = [
        "TWE",
        "TQ",
        "TQ=",
        "T",
        "TWFuT",
        "TWFuT=",
        "TQ===",
        "TWE==",
        "aGVsbG8",
        "uuueGVsbG8=",
        "TWFu",
        "TWFu=",
        "TWFu==",
        "TWFu===",
        "TWFuT==",
        "TWFuT===",
        "TWFuTQ",
        "TWFuTQ=",
        "TWFuTQ==",
        "TWFuTQ===",
        "TWFuTR",
        "TWFuTR=",
        "TWFuTR==",
        "TWFuTWE",
        "TWFuTWE=",
        "TWFuTWE==",
        "TWFuTWE===",
        "TWFuTWF",
        "TWFuTWF=",
        "TWFuTQ=A",
        "TWFuTWE=TWFu",
    ]
    each(w, cases, "imports.base64", "item", [":" + t + ":" for t in base64])
    counts = [
        "@0",
        "@-0",
        "@1659578233",
        "@-1659578233",
        "@253402300799",
        "@253402300800",
        "@-62167219200",
        "@-62167219201",
        "@007",
        "@+1",
        "@1.5",
        "@",
        "@999999999999999",
        "@-999999999999999",
    ]
    each(w, cases, "imports.date", "item", counts)
    w.imports_cases = cases


def minimums(w: Suite) -> None:
    cases = w.family(
        "minimums",
        "RFC 9651's least sizes a parser must read, of a List, a Dictionary, an Inner List,"
        " Parameters, a key, a String, a Token and a Byte Sequence, each at the least and one"
        " past.",
    )
    for n in (1024, 1025):
        w.read(cases, f"minimums.list.{n}", "list", ", ".join(f"a{k}" for k in range(n)))
        w.read(
            cases, f"minimums.dictionary.{n}", "dictionary", ", ".join(f"a{k}=1" for k in range(n))
        )
        w.read(cases, f"minimums.string.{n}", "item", '"' + "a" * n + '"')
    for n in (256, 257):
        w.read(cases, f"minimums.inner-list.{n}", "list", "(" + " ".join(map(str, range(n))) + ")")
        w.read(cases, f"minimums.parameters.{n}", "item", "a" + "".join(f";a{k}" for k in range(n)))
    for n in (512, 513):
        w.read(cases, f"minimums.token.{n}", "item", "a" * n)
    for n in (64, 65):
        w.read(cases, f"minimums.member-key.{n}", "dictionary", "a" * n + "=1")
        w.read(cases, f"minimums.parameter-key.{n}", "item", "x;" + "a" * n)
    for n in (16384, 16385):
        w.read(cases, f"minimums.byte-sequence.{n}", "item", steps.write("item", item(octets(n))))


def octets(n: int) -> dict:
    return {"byte_sequence": bytes((k * 7 + 3) % 256 for k in range(n)).hex()}


def item(bare: dict, params=()) -> dict:
    return {"bare_item": bare, "parameters": [{"key": k, "value": v} for k, v in params]}


def b(kind: str, value) -> dict:
    return {kind: value}


def writes(w: Suite) -> None:
    cases = w.family(
        "writes",
        "Values written by RFC 9651 section 4.1: each bare item's canonical text, a Decimal rounded"
        " to three places, Parameters in their order, a true Boolean written bare, Inner Lists,"
        " Dictionaries and Lists, the empty ones among them.",
    )
    bares = [b("integer", v) for v in ("0", "1", "-1", "999999999999999", "-999999999999999", "42")]
    bares += [
        b("decimal", v)
        for v in (
            "0.0",
            "1.5",
            "-1.5",
            "1.0",
            "0.001",
            "-0.001",
            "0.0005",
            "0.0015",
            "0.0025",
            "-0.0015",
            "-0.0025",
            "0.0001",
            "-0.0001",
            "-0.0005",
            "-0.0006",
            "9.9995",
            "2.0005",
            "0.5015",
            "0.5035",
            "999999999999.999",
            "999999999999.9994",
            "999999999999.9995",
            "-999999999999.9995",
            "123.4565",
            "123.456500001",
            "1.23",
            "100.0",
            "0.1",
            "1000000.0",
            "1.0000000000000000000005",
            "0.00000000000000000001",
        )
    ]
    bares += [
        b("string", v)
        for v in ("", "a", 'a"b', "a\\b", '"\\', " ", "~", "".join(map(chr, range(32, 127))))
    ]
    bares += [
        b("token", v)
        for v in ("a", "*", "A", "a:b/c", "foo123/456", "a" + "".join(sorted(steps.TOKEN_CHARS)))
    ]
    bares += [b("byte_sequence", bytes(range(k)).hex()) for k in range(7)]
    bares += [b("byte_sequence", "ff"), b("byte_sequence", "ffff"), b("byte_sequence", "fffffe")]
    bares += [b("boolean", True), b("boolean", False)]
    bares += [
        b("date", v)
        for v in ("0", "1659578233", "-1659578233", "999999999999999", "-999999999999999")
    ]
    bares += [
        b("display_string", v)
        for v in (
            "",
            "a",
            "%",
            '"',
            "\\",
            "\x00",
            "\x1f",
            "\x7f",
            "\u0080",
            "\u00fc",
            "f\u00fc\u00fcr",
            "\ufeff",
            "\U0001f600",
            "a%22b",
            "This is intended for display to \u00fcsers.",
            "".join(map(chr, range(128))),
        )
    ]
    for k, bare in enumerate(bares, 1):
        w.write(cases, f"writes.bare.{k}", "item", item(bare))
        w.write(cases, f"writes.parameter.{k}", "item", item(b("token", "a"), [("k", bare)]))
    t = b("token", "t")
    shapes = [
        ("item", item(t, [("b", b("integer", "2")), ("a", b("integer", "1"))])),
        ("item", item(t, [("a", b("boolean", True)), ("b", b("boolean", False))])),
        ("item", item(t, [("a", b("boolean", True)), ("b", b("boolean", True))])),
        ("list", []),
        ("dictionary", []),
        ("list", [item(t)]),
        ("list", [item(t), item(b("integer", "1"))]),
        ("list", [{"inner_list": [], "parameters": []}]),
        (
            "list",
            [
                {
                    "inner_list": [item(t), item(t)],
                    "parameters": [{"key": "a", "value": b("boolean", True)}],
                }
            ],
        ),
        (
            "list",
            [{"inner_list": [item(t, [("a", b("integer", "1"))])], "parameters": []}, item(t)],
        ),
        ("dictionary", [{"key": "a", "value": item(b("boolean", True))}]),
        (
            "dictionary",
            [{"key": "a", "value": item(b("boolean", True), [("k", b("integer", "1"))])}],
        ),
        ("dictionary", [{"key": "a", "value": item(b("boolean", False))}]),
        ("dictionary", [{"key": "a", "value": {"inner_list": [], "parameters": []}}]),
        ("dictionary", [{"key": "b", "value": item(t)}, {"key": "a", "value": item(t)}]),
        (
            "dictionary",
            [{"key": "a", "value": {"inner_list": [item(b("boolean", True))], "parameters": []}}],
        ),
        ("dictionary", [{"key": "*", "value": item(t)}, {"key": "a.b-c_d*9", "value": item(t)}]),
        ("list", [item(b("boolean", True), [("a", b("boolean", True))])]),
    ]
    for k, (fmt, value) in enumerate(shapes, 1):
        w.write(cases, f"writes.shape.{k}", fmt, value)


def write_refusals(w: Suite) -> None:
    cases = w.family(
        "write-refusals",
        "Values RFC 9651 section 4.1 cannot write: a key, an Integer, a Decimal, a String, a"
        " Token, a Date and a Display String outside what it writes, alone, as a parameter and in"
        " each container, and values of two faults, refused for the first written.",
    )
    t = b("token", "t")
    bad_bares = [
        b("integer", v)
        for v in (
            "1000000000000000",
            "-1000000000000000",
            "9223372036854775807",
            "-9223372036854775808",
        )
    ]
    bad_bares += [
        b("decimal", v)
        for v in (
            "1000000000000.0",
            "-1000000000000.0",
            "999999999999.9995",
            "-999999999999.9996",
            "1000000000000.1",
            "123456789012345678901234567890.5",
        )
    ]
    bad_bares += [
        b("string", v)
        for v in ("\x00", "\x1f", "\x7f", "a\tb", "\u00e9", "\U0001f600", "\ud800", "\n")
    ]
    bad_bares += [
        b("token", v)
        for v in ("", "1", "-a", "a b", "a\u00e9", '"a"', "a,b", "\ud800", "a;b", ":a")
    ]
    bad_bares += [
        b("date", v) for v in ("1000000000000000", "-1000000000000000", "9223372036854775807")
    ]
    bad_bares += [b("display_string", v) for v in ("\ud800", "\udfff", "a\udc00b", "\ud83d")]
    for k, bare in enumerate(bad_bares, 1):
        w.write(cases, f"write-refusals.bare.{k}", "item", item(bare))
        w.write(cases, f"write-refusals.parameter.{k}", "item", item(t, [("k", bare)]))
        w.write(cases, f"write-refusals.list.{k}", "list", [item(t), item(bare)])
        w.write(
            cases,
            f"write-refusals.inner.{k}",
            "list",
            [{"inner_list": [item(t), item(bare)], "parameters": []}],
        )
        w.write(
            cases,
            f"write-refusals.dictionary.{k}",
            "dictionary",
            [{"key": "a", "value": item(bare)}],
        )
    bad_keys = [
        "",
        "A",
        "aB",
        "1a",
        "-a",
        "_a",
        ".a",
        "a b",
        "a=b",
        "\u00e9",
        "a\u00e9",
        "\ud800",
        "a\x00",
    ]
    for k, key in enumerate(bad_keys, 1):
        w.write(
            cases, f"write-refusals.parameter-key.{k}", "item", item(t, [(key, b("integer", "1"))])
        )
        w.write(
            cases, f"write-refusals.member-key.{k}", "dictionary", [{"key": key, "value": item(t)}]
        )
        w.write(
            cases,
            f"write-refusals.inner-key.{k}",
            "list",
            [{"inner_list": [item(t)], "parameters": [{"key": key, "value": b("boolean", True)}]}],
        )
    two = [
        ("dictionary", [{"key": "A", "value": item(b("integer", "1000000000000000"))}]),
        ("dictionary", [{"key": "a", "value": item(b("integer", "1000000000000000"), [("B", t)])}]),
        ("item", item(b("string", "\x00"), [("K", t)])),
        ("item", item(t, [("K", b("string", "\x00"))])),
        ("item", item(t, [("k", b("string", "\x00")), ("K", t)])),
        ("list", [item(b("token", "")), item(b("string", "\x00"))]),
        (
            "list",
            [
                {
                    "inner_list": [item(b("date", "1000000000000000"))],
                    "parameters": [{"key": "A", "value": t}],
                }
            ],
        ),
        (
            "list",
            [{"inner_list": [item(t)], "parameters": [{"key": "A", "value": b("token", "")}]}],
        ),
    ]
    for k, (fmt, value) in enumerate(two, 1):
        w.write(cases, f"write-refusals.two.{k}", fmt, value)


def sampled(w: Suite) -> None:
    """Values made at random, written and read back, and their texts changed at random and read."""
    cases = w.family(
        "sampled",
        "Values of every shape made at random and written, each text read back to its value, and"
        " the same texts with one character added, removed or doubled, read as their format.",
    )
    rng = random.Random(9651)
    pool = [*' ,;=()"\\:?@%*-.0123456789aAz\t', "\x01", "\u00e9"]
    for k in range(1, 151):
        fmt = FORMATS[k % 3]
        value = random_field(rng, fmt)
        w.write(cases, f"sampled.written.{k}", fmt, value)
        text = steps.write(fmt, value)
        w.read(cases, f"sampled.read.{k}", fmt, text)
        place = rng.randrange(len(text) + 1)
        how = k % 3
        if how == 0:
            changed = text[:place] + rng.choice(pool) + text[place:]
        elif how == 1 and text:
            place = min(place, len(text) - 1)
            changed = text[:place] + text[place + 1 :]
        else:
            changed = text[:place] + text[place : place + 1] * 2 + text[place + 1 :]
        w.read(cases, f"sampled.changed.{k}", fmt, changed)


def random_bare(rng: random.Random) -> dict:
    kind = rng.choice(
        [
            "integer",
            "decimal",
            "string",
            "token",
            "byte_sequence",
            "boolean",
            "date",
            "display_string",
        ]
    )
    if kind in ("integer", "date"):
        return b(kind, str(rng.randint(-(10**15) + 1, 10**15 - 1)))
    if kind == "decimal":
        whole = rng.randint(-(10**12) + 1, 10**12 - 1)
        places = rng.randint(1, 3)
        text = f"{abs(whole)}.{rng.randint(0, 10**places - 1):0{places}d}"
        return b(kind, steps.decimal_text(whole < 0, *text.split(".")))
    if kind == "string":
        return b(kind, "".join(rng.choice(' !"#\\az~') for _ in range(rng.randint(0, 6))))
    if kind == "token":
        return b(
            kind,
            rng.choice("aZ*") + "".join(rng.choice("a:/!9*") for _ in range(rng.randint(0, 5))),
        )
    if kind == "byte_sequence":
        return b(kind, bytes(rng.randrange(256) for _ in range(rng.randint(0, 7))).hex())
    if kind == "boolean":
        return b(kind, rng.random() < 0.5)
    return b(
        kind,
        "".join(
            rng.choice(["a", "%", '"', "\u00fc", "\U0001f600", " "])
            for _ in range(rng.randint(0, 4))
        ),
    )


def random_parameters(rng: random.Random) -> list:
    keys = rng.sample(["a", "b", "k", "*", "z9", "a-b"], rng.randint(0, 3))
    return [{"key": key, "value": random_bare(rng)} for key in keys]


def random_member(rng: random.Random) -> dict:
    if rng.random() < 0.25:
        return {
            "inner_list": [item_random(rng) for _ in range(rng.randint(0, 3))],
            "parameters": random_parameters(rng),
        }
    return item_random(rng)


def item_random(rng: random.Random) -> dict:
    return {"bare_item": random_bare(rng), "parameters": random_parameters(rng)}


def random_field(rng: random.Random, fmt: str):
    if fmt == "item":
        return item_random(rng)
    if fmt == "list":
        return [random_member(rng) for _ in range(rng.randint(1, 4))]
    names = rng.sample(["a", "b", "c", "d", "*x"], rng.randint(1, 4))
    return [{"key": name, "value": random_member(rng)} for name in names]


# The length limit.


def points(n: int, filler: str = "a") -> str:
    """A String of ``n`` code points, its quotes among them."""
    return '"' + filler * (n - 2) + '"'


def length_limit(w: Suite) -> None:
    cases = w.family(
        "choice-length-limit",
        "Fields at the length limit and past it, by default, set lower and set higher to the"
        " ceiling, and at and below a least length; a length counted in code points; and options"
        " on the length that build no parser.",
    )
    shapes = {
        "item": points,
        "list": lambda n: "a, " + points(n - 3),
        "dictionary": lambda n: "a=" + points(n - 2),
    }
    for fmt, make in shapes.items():
        for n in (MAX_LENGTH - 1, MAX_LENGTH, MAX_LENGTH + 1):
            w.read(cases, f"choice-length-limit.default.{fmt}.{n}", fmt, make(n))
    for most in (1, 2, 10, 1024):
        for n in (most - 1, most, most + 1):
            if n >= 1:
                text = "a" * n
                w.read(
                    cases, f"choice-length-limit.set.{most}.{n}", "item", text, {"max_length": most}
                )
    for n in (CEILING, CEILING + 1):
        w.read(
            cases,
            f"choice-length-limit.ceiling.{n}",
            "list",
            "a, " + points(n - 3),
            {"max_length": CEILING},
        )
    w.read(cases, "choice-length-limit.ceiling.default", "list", "a, " + points(MAX_LENGTH + 2))
    for least in (0, 1, 5):
        for n in (least - 1, least, least + 1):
            if n >= 0:
                w.read(
                    cases,
                    f"choice-length-limit.least.{least}.{n}",
                    "list",
                    "a" * n,
                    {"min_length": least},
                )
    w.read(
        cases,
        "choice-length-limit.least.equal.4",
        "item",
        "abcd",
        {"min_length": 4, "max_length": 4},
    )
    w.read(
        cases,
        "choice-length-limit.least.equal.5",
        "item",
        "abcde",
        {"min_length": 4, "max_length": 4},
    )
    w.read(cases, "choice-length-limit.least.malformed", "item", "a,", {"min_length": 5})
    w.read(cases, "choice-length-limit.most.malformed", "item", "a,,,,,", {"max_length": 5})
    w.read(cases, "choice-length-limit.most.beyond-ascii", "item", "\u00e9" * 6, {"max_length": 5})
    w.read(
        cases,
        "choice-length-limit.most.beyond-ascii-within",
        "item",
        "\u00e9" * 5,
        {"max_length": 5},
    )
    w.read(
        cases, "choice-length-limit.most.supplementary", "item", "\U0001f600" * 5, {"max_length": 5}
    )
    w.read(
        cases,
        "choice-length-limit.most.supplementary-past",
        "item",
        "\U0001f600" * 6,
        {"max_length": 5},
    )
    w.read(cases, "choice-length-limit.most.surrogate", "item", "\ud800" * 5, {"max_length": 5})
    w.read(
        cases, "choice-length-limit.most.surrogate-past", "item", "\ud800" * 6, {"max_length": 5}
    )
    w.read(cases, "choice-length-limit.octets.within", "item", b"\xe2\x82" * 5, {"max_length": 5})
    w.read(cases, "choice-length-limit.octets.past", "item", b"\xe2\x82" * 6, {"max_length": 5})
    w.read(
        cases,
        "choice-length-limit.octets.surrogate",
        "item",
        b"\xed\xa0\x80" * 2,
        {"max_length": 5},
    )
    for k, options in enumerate(
        [
            {"max_length": 0},
            {"max_length": -1},
            {"max_length": CEILING + 1},
            {"min_length": -1},
            {"min_length": MAX_LENGTH + 1},
            {"min_length": 6, "max_length": 5},
        ],
        1,
    ):
        w.read(cases, f"choice-length-limit.options.{k}", "item", "a", options)
    # RFC 9651's least Dictionary, 1,024 members, each with a key of 64 characters, the least key.
    wide = ", ".join(
        f"{k:064d}".replace("0", "a")
        .replace("1", "b")
        .replace("2", "c")
        .replace("3", "d")
        .replace("4", "e")
        .replace("5", "f")
        .replace("6", "g")
        .replace("7", "h")
        .replace("8", "i")
        .replace("9", "j")
        + "=1"
        for k in range(1024)
    )
    w.read(cases, "choice-length-limit.least-dictionary.default", "dictionary", wide)
    w.read(
        cases,
        "choice-length-limit.least-dictionary.raised",
        "dictionary",
        wide,
        {"max_length": 4 * MAX_LENGTH},
    )
    # The same keys with each value Boolean true, written bare, joined by "," and by ", ".
    keys = [m.removesuffix("=1") for m in wide.split(", ")]
    for name, joined in (("comma", ",".join(keys)), ("comma-space", ", ".join(keys))):
        w.read(cases, f"choice-length-limit.least-dictionary.{name}.default", "dictionary", joined)
        w.read(
            cases,
            f"choice-length-limit.least-dictionary.{name}.raised",
            "dictionary",
            joined,
            {"max_length": 4 * MAX_LENGTH},
        )
    # A Byte Sequence that fills the greatest max_length, which ltr8-bytes' default of 16 MiB of
    # octets holds many times over.
    most = (CEILING - 2) // 4 * 4
    filling = ":" + "TWFu" * (most // 4) + ":"
    w.read(
        cases, "choice-length-limit.byte-sequence.ceiling", "item", filling, {"max_length": CEILING}
    )
    w.read(cases, "choice-length-limit.byte-sequence.default", "item", filling)


# Runs of digits longer than any length an import holds: of the Date, past ltr8-datetime's default
# max_length of 64 and its greatest of 512; of an Integer and a Decimal, past ltr8-number's 128.
RUNS = (64, 65, 128, 129, 512, 513, 600)


def long_runs(w: Suite) -> None:
    cases = w.imports_cases
    for n in RUNS:
        for sign in ("", "-"):
            for name, digit in (("zeros", "0"), ("ones", "1")):
                run = sign + digit * n
                tag = f"{'negative' if sign else 'positive'}.{name}.{n}"
                w.read(cases, f"imports.long-date.{tag}", "item", "@" + run)
                w.read(cases, f"imports.long-integer.{tag}", "item", run)
                w.read(cases, f"imports.long-whole.{tag}", "item", run + ".5")
                w.read(cases, f"imports.long-fraction.{tag}", "item", sign + "1." + digit * n)
        w.read(cases, f"imports.long-date.point.{n}", "item", "@" + "1" * n + ".5")
        w.read(cases, f"imports.long-base64.{n}", "item", ":" + "A" * n + ":")


MAKERS = (
    working_group,
    rfc_examples,
    lists,
    dictionaries,
    items,
    inner_lists,
    parameters,
    whitespace,
    empty_fields,
    integers,
    decimal_texts,
    strings,
    tokens,
    keys,
    byte_sequences,
    booleans,
    dates,
    display_strings,
    beyond_ascii,
    no_utf8,
    first_fault,
    imported,
    minimums,
    writes,
    write_refusals,
    sampled,
    length_limit,
    long_runs,
)


# Anchors: texts and the answers this hub states for them, written by hand and held before any
# family is made, so that a fault put into both derivations at once still stops the writer. Every
# reason is among them, every writer's reason, and each ruled point of the imports. An answer is
# (reason, index), or the value read written as its canonical text.
ANCHORS = [
    ("item", "\u00e9", ("NOT_ASCII", 0)),
    ("list", "a,, \u00e9", ("NOT_ASCII", 4)),
    ("item", "a b", ("TRAILING_TEXT", 2)),
    ("item", "1\t", ("TRAILING_TEXT", 1)),
    ("list", "a b", ("SEPARATOR", 2)),
    ("list", "a, b,", ("TRAILING_COMMA", 5)),
    ("dictionary", "a=1, ", ("TRAILING_COMMA", 5)),
    ("dictionary", "A=1", ("KEY", 0)),
    ("item", "a;", ("KEY", 2)),
    ("list", "a;\tk", ("KEY", 2)),
    ("item", "", ("BARE_ITEM", 0)),
    ("item", " \t 1", ("BARE_ITEM", 1)),
    ("dictionary", "a=", ("BARE_ITEM", 2)),
    ("item", "(1)", ("BARE_ITEM", 0)),
    ("list", "((1))", ("BARE_ITEM", 1)),
    ("list", "(1\t2)", ("INNER_LIST_SEPARATOR", 2)),
    ("list", "(1 2", ("INNER_LIST_UNCLOSED", 4)),
    ("list", "a, (1 ", ("INNER_LIST_UNCLOSED", 6)),
    ("item", "-", ("NUMBER_DIGIT", 1)),
    ("item", "- 42", ("NUMBER_DIGIT", 1)),
    ("item", "1234567890123456", ("INTEGER_DIGITS", 15)),
    ("item", "0000000000000001", ("INTEGER_DIGITS", 15)),
    ("list", "1234567890123456, 1", ("INTEGER_DIGITS", 15)),
    ("item", "1234567890123.0", ("DECIMAL_INTEGER_DIGITS", 13)),
    ("item", "1234567890123.", ("DECIMAL_INTEGER_DIGITS", 13)),
    ("item", "1.1234", ("DECIMAL_FRACTION_DIGITS", 5)),
    ("item", "-1.1234", ("DECIMAL_FRACTION_DIGITS", 6)),
    ("item", "123456789012.1234", ("DECIMAL_FRACTION_DIGITS", 16)),
    ("item", "1.", ("DECIMAL_NO_FRACTION", 2)),
    ("item", "1..4", ("DECIMAL_NO_FRACTION", 2)),
    ("item", "123456789012345", "123456789012345"),
    ("item", "-000000000000001", "-1"),
    ("item", "123456789012.123", "123456789012.123"),
    ("item", "1.230", "1.23"),
    ("item", "-0", "0"),
    ("item", "-0.0", "0.0"),
    ("list", "1.5.4", ("SEPARATOR", 3)),
    ("item", '"a\x01"', ("STRING_CHARACTER", 2)),
    ("item", '"\\a"', ("STRING_ESCAPE", 2)),
    ("item", '"a\\', ("STRING_ESCAPE", 3)),
    ("item", '"abc', ("STRING_UNCLOSED", 4)),
    ("list", 'a, "b', ("STRING_UNCLOSED", 5)),
    ("item", ":abc", ("BYTE_SEQUENCE_UNCLOSED", 4)),
    ("item", ":a!b", ("BYTE_SEQUENCE_UNCLOSED", 4)),
    ("item", ":a!b:", ("BYTE_SEQUENCE_CHARACTER", 2)),
    ("item", ":a=!:", ("BYTE_SEQUENCE_CHARACTER", 3)),
    ("item", ":TWE:", ":TWE=:"),
    ("item", ":TQ:", ":TQ==:"),
    ("item", ":TQ=:", ":TQ==:"),
    ("item", ":T:", ("BYTE_SEQUENCE_LENGTH", 1)),
    ("item", ":TWFuT:", ("BYTE_SEQUENCE_LENGTH", 1)),
    ("item", ":TWFuT=:", ("BYTE_SEQUENCE_PADDING", 6)),
    ("item", ":TQ===:", ("BYTE_SEQUENCE_PADDING", 5)),
    ("item", ":TWE==:", ("BYTE_SEQUENCE_PADDING", 5)),
    ("item", ":aGVsbG8:", ":aGVsbG8=:"),
    ("item", ":uuueGVsbG8=:", ":uuueGVsbGw==:"),
    ("item", ":iZ==:", ":iQ==:"),
    ("item", ":aGVsbG8==:", ("BYTE_SEQUENCE_PADDING", 9)),
    ("item", ":T=WFu:", ("BYTE_SEQUENCE_LENGTH", 1)),
    ("item", ":=aGVsbG8=:", ("BYTE_SEQUENCE_PADDING", 1)),
    ("item", ":TQ=A:", ("BYTE_SEQUENCE_PADDING", 3)),
    ("item", "?", ("BOOLEAN_VALUE", 1)),
    ("item", "?2", ("BOOLEAN_VALUE", 1)),
    ("item", "?1", "?1"),
    ("item", "@0", "@0"),
    ("item", "@-0", "@0"),
    ("item", "@007", "@7"),
    ("item", "@", ("NUMBER_DIGIT", 1)),
    ("item", "@+1", ("NUMBER_DIGIT", 1)),
    ("item", "@-", ("NUMBER_DIGIT", 2)),
    ("item", "@1.5", ("DATE_DECIMAL", 2)),
    ("item", "@1.", ("DATE_DECIMAL", 2)),
    ("item", "@1.1234", ("DATE_DECIMAL", 2)),
    ("item", "@1234567890123456", ("INTEGER_DIGITS", 16)),
    ("item", "@999999999999999", "@999999999999999"),
    ("item", "@-999999999999999", "@-999999999999999"),
    ("item", "@253402300800", "@253402300800"),
    ("item", "%x", ("DISPLAY_STRING_QUOTE", 1)),
    ("item", "%", ("DISPLAY_STRING_QUOTE", 1)),
    ("item", '%"\t"', ("DISPLAY_STRING_CHARACTER", 2)),
    ("item", '%"%C3%BC"', ("DISPLAY_STRING_ESCAPE", 3)),
    ("item", '%"%cG"', ("DISPLAY_STRING_ESCAPE", 4)),
    ("item", '%"%', ("DISPLAY_STRING_ESCAPE", 3)),
    ("item", '%"%a', ("DISPLAY_STRING_ESCAPE", 4)),
    ("item", '%"%a"', ("DISPLAY_STRING_ESCAPE", 4)),
    ("item", '%"%c3%28"', ("DISPLAY_STRING_UTF8", 2)),
    ("item", '%"a%ed%a0%80"', ("DISPLAY_STRING_UTF8", 3)),
    ("item", '%"%e2%82"', ("DISPLAY_STRING_UTF8", 2)),
    ("item", '%"%ff%G"', ("DISPLAY_STRING_ESCAPE", 6)),
    ("item", '%"abc', ("DISPLAY_STRING_UNCLOSED", 5)),
    ("item", '%"%ff', ("DISPLAY_STRING_UNCLOSED", 5)),
    ("item", '%"%61"', '%"a"'),
    ("item", '%"%c3%bc"', '%"%c3%bc"'),
    ("item", '%"\\"', '%"\\"'),
    ("dictionary", "a=1, b=2, a=3", "a=3, b=2"),
    ("item", "a;k=1;k=2", "a;k=2"),
    ("dictionary", "a=?1;k", "a;k"),
    ("list", "  a ,\tb\t", "a, b"),
    ("list", "", ""),
    ("dictionary", "   ", ""),
]
# Values and the answer of their write, by hand: the text, or the writer's reason.
WRITTEN_ANCHORS = [
    ("item", item(b("decimal", "2.0005")), "2.0"),
    ("item", item(b("decimal", "0.0025")), "0.002"),
    ("item", item(b("decimal", "-0.0005")), "0.0"),
    ("item", item(b("decimal", "9.9995")), "10.0"),
    ("item", item(b("decimal", "999999999999.9996")), "DECIMAL_RANGE"),
    ("item", item(b("integer", "1000000000000000")), "INTEGER_RANGE"),
    ("item", item(b("string", "\x7f")), "STRING_CHARACTER"),
    ("item", item(b("token", "1")), "TOKEN"),
    ("item", item(b("date", "-1000000000000000")), "DATE_RANGE"),
    ("item", item(b("display_string", "\ud800")), "DISPLAY_STRING_SCALAR"),
    ("dictionary", [{"key": "A", "value": item(b("integer", "1"))}], "KEY"),
    ("item", item(b("display_string", "\u00fc%")), '%"%c3%bc%25"'),
    ("item", item(b("byte_sequence", "89")), ":iQ==:"),
    ("list", [], ""),
    (
        "item",
        item(b("token", "a"), [("b", b("boolean", True)), ("a", b("boolean", False))]),
        "a;b;a=?0",
    ),
]


# Options and lengths, and the verdict stated for each by hand: "options" where no parser is
# made, a constraint's name, or the first reason of a read.
A_LOT = "a" * 32_768
OPTION_ANCHORS = [
    ("item", A_LOT, {}, "accepted"),
    ("item", A_LOT + "a", {}, "max_length"),
    ("item", A_LOT * 8, {"max_length": 262_144}, "accepted"),
    ("item", A_LOT * 8 + "a", {"max_length": 262_144}, "max_length"),
    ("item", "a", {"max_length": 262_144}, "accepted"),
    ("item", "a", {"max_length": 262_145}, "options"),
    ("item", "a", {"max_length": 1}, "accepted"),
    ("item", "a", {"max_length": 0}, "options"),
    ("item", "a", {"max_length": -1}, "options"),
    ("item", "a", {"min_length": -1}, "options"),
    ("list", "", {"min_length": 0}, "accepted"),
    ("item", "abcde", {"min_length": 5, "max_length": 5}, "accepted"),
    ("item", "abcd", {"min_length": 5, "max_length": 5}, "min_length"),
    ("item", "abcdef", {"min_length": 5, "max_length": 5}, "max_length"),
    ("item", "a", {"min_length": 6, "max_length": 5}, "options"),
    ("item", "a", {"min_length": 32_768}, "min_length"),
    ("item", "a", {"min_length": 32_769}, "options"),
    ("item", "abc", {"min_length": 4}, "min_length"),
    ("item", "a,", {"min_length": 2}, "TRAILING_TEXT"),
    ("item", "\U0001f600" * 5, {"max_length": 5}, "NOT_ASCII"),
    ("item", "\U0001f600" * 6, {"max_length": 5}, "max_length"),
    ("item", "\ud800" * 5, {"max_length": 5}, "NOT_ASCII"),
    ("item", "\ud800" * 6, {"max_length": 5}, "max_length"),
    ("item", b"\xe2\x82" * 5, {"max_length": 5}, "NOT_ASCII"),
    ("item", b"\xe2\x82" * 6, {"max_length": 5}, "max_length"),
    ("item", b"\xed\xa0\x80", {"max_length": 2}, "max_length"),
    ("item", b"\xed\xa0\x80", {"max_length": 3}, "NOT_ASCII"),
    ("item", b"\xf0\x9f\x98" * 3, {"max_length": 3}, "NOT_ASCII"),
    ("item", b"\xf0\x9f\x98" * 3, {"max_length": 2}, "max_length"),
    ("item", b"\xc0\xaf", {"max_length": 1}, "max_length"),
    ("item", b"a\x80\xbf", {"min_length": 3, "max_length": 3}, "NOT_ASCII"),
]


def anchors() -> None:
    """Stops the writer unless each anchor is what both derivations answer: run before any
    family is made."""
    for fmt, subject, options, stated in OPTION_ANCHORS:
        of = octets_answer if isinstance(subject, bytes) else read_answer
        one = ("options",) if not builds(options) else of(fmt, subject, options)
        for name, got in (("steps", one), ("machine", machine_answer(fmt, subject, options))):
            verdict = got[1] if got[0] in ("refused", "constraint") else got[0]
            if verdict != stated:
                raise SystemExit(f"the anchor of {options}: {name} answers {got[:2]}, not {stated}")
    for fmt, text, stated in ANCHORS:
        for name, got in (
            ("steps", first(steps.read, fmt, text)),
            ("machine", first(machine.read, fmt, text)),
        ):
            if isinstance(stated, tuple):
                if got != ("refused", *stated):
                    raise SystemExit(
                        f"the anchor {fmt} {text!r}: {name} answers {got}, not {stated}"
                    )
            elif got[0] != "accepted" or steps.write(fmt, got[1]) != stated:
                raise SystemExit(f"the anchor {fmt} {text!r}: {name} answers {got}, not {stated!r}")
    for fmt, value, stated in WRITTEN_ANCHORS:
        for name, got in (
            ("steps", write_answer(fmt, value)),
            ("machine", machine_write(fmt, value)),
        ):
            if got[1] != stated:
                raise SystemExit(
                    f"the written anchor {value}: {name} answers {got}, not {stated!r}"
                )


# What each family must hold, so that a class or a family dropped stops the writer.


def classes(family: lc.Family) -> set[tuple]:
    found: set[tuple] = set()
    for case in family.cases:
        fmt = case["format"]
        refused = case.get("refused", {})
        verdict = (
            refused.get("reason")
            or refused.get("constraint")
            or ("options" if refused else "written" if "value" in case else "accepted")
        )
        found.add(("verdict", fmt, verdict))
        subject = case.get("input")
        text = lc.as_text(subject) if subject is not None else None
        name = family.name
        if text is None:
            if "octets" in case:
                found.add(("octets", fmt, verdict))
            elif "value" in case:
                found.update(("kind", k) for k in kinds(case["value"]))
            continue
        if name in ("tokens", "keys", "strings", "booleans", "byte-sequences", "display-strings"):
            m = SWEPT[name].fullmatch(text)
            if m:
                found.add(("swept", fmt, m.lastgroup, m[m.lastgroup]))
        if name == "whitespace":
            found.add(("space", fmt, re.sub(r"[^ \t\n\r\x0b\x0c\x00\u00a0\u3000]", "", text)))
        if name == "beyond-ascii":
            found.add(("beyond", fmt, re.sub(r"[\x00-\x7f]", "", text)))
        if name in ("integers", "decimals", "dates"):
            found.add(("context", fmt, re.sub(r"[-0-9.@]+", "N", text, count=1)))
        if name == "display-strings":
            found.update(("escaped", e) for e in re.findall(r"%([0-9a-f]{2})", text))
        if name == "imports":
            longest = max(map(len, re.findall(r"[0-9]+", text)), default=0)
            found.add(("run", text.startswith("@"), longest))
    return found


SWEPT = {
    "tokens": re.compile(r"(?P<first>.)a(?:, z)?|a(?P<later>.)b(?:, z)?", re.DOTALL),
    "keys": re.compile(
        r"(?P<member>.)a=1|a(?P<later>.)b=1|x;(?P<parameter>.)a=1|x;a(?P<plater>.)b=1", re.DOTALL
    ),
    "strings": re.compile(r'"a(?P<inside>.)b"(?:, z)?|"\\(?P<escaped>.)"(?:, z)?', re.DOTALL),
    "booleans": re.compile(r"\?(?P<after>.)(?:, z)?", re.DOTALL),
    "byte-sequences": re.compile(r":(?P<content>.)AAA:(?:, z)?", re.DOTALL),
    "display-strings": re.compile(r'%"a(?P<unescaped>.)b"', re.DOTALL),
}


def kinds(value) -> set[str]:
    if isinstance(value, dict):
        if len(value) == 1 and next(iter(value)) in BARE_KINDS:
            return {next(iter(value))}
        return {k for v in value.values() for k in kinds(v)}
    if isinstance(value, list):
        return {k for v in value for k in kinds(v)}
    return set()


BARE_KINDS = (
    "integer",
    "decimal",
    "string",
    "token",
    "byte_sequence",
    "boolean",
    "date",
    "display_string",
)
SWEEP_NAMES = {
    "tokens": ("first", "later"),
    "keys": ("member", "later", "parameter", "plater"),
    "strings": ("inside", "escaped"),
    "booleans": ("after",),
    "byte-sequences": ("content",),
    "display-strings": ("unescaped",),
}
WG_FAMILIES = tuple("httpwg-" + f for f in httpwg.READS) + tuple(
    "httpwg-serialisation-" + f for f in httpwg.WRITES
)


def needed() -> dict[str, set[tuple]]:
    """The classes each family must hold, named apart from the lists that make its cases."""
    swept_chars = [chr(c) for c in range(128)] + [
        "\u0080",
        "\u00a0",
        "\u00e9",
        "\U0001f600",
        "\ud800",
    ]
    out: dict[str, set[tuple]] = {}
    for name, groups in SWEEP_NAMES.items():
        fmts = {
            "tokens": ("item", "list"),
            "strings": ("item", "list"),
            "booleans": ("item", "list"),
            "byte-sequences": ("item", "list"),
            "keys": ("dictionary", "item"),
            "display-strings": ("item",),
        }[name]
        out[name] = {
            ("swept", fmt, g, c)
            for g in groups
            for fmt in fmts
            for c in swept_chars
            if not (
                name == "keys" and fmt != ("dictionary" if g in ("member", "later") else "item")
            )
        }
    out["display-strings"] |= {("escaped", f"{o:02x}") for o in range(256)}
    out["display-strings"] |= {
        ("verdict", "item", r)
        for r in (
            "DISPLAY_STRING_QUOTE",
            "DISPLAY_STRING_CHARACTER",
            "DISPLAY_STRING_ESCAPE",
            "DISPLAY_STRING_UTF8",
            "DISPLAY_STRING_UNCLOSED",
            "NOT_ASCII",
            "accepted",
        )
    }
    out["whitespace"] = {
        ("space", fmt, s)
        for fmt in FORMATS
        for s in (" ", "\t", "\n", "\r", "\x0b", "\x0c", "\x00", "  ", " \t", "\t ", "\r\n")
    }
    out["whitespace"] |= {
        ("verdict", fmt, v) for fmt in FORMATS for v in ("accepted", "NOT_ASCII", "BARE_ITEM")
    }
    out["beyond-ascii"] = {
        ("beyond", fmt, c)
        for fmt in FORMATS
        for c in ("\u0080", "\u00e9", "\u2028", "\U0001f600", "\ud800")
    }
    out["integers"] = {
        ("verdict", f, v) for f in FORMATS for v in ("accepted", "NUMBER_DIGIT", "INTEGER_DIGITS")
    } | {
        ("context", f, c)
        for f, c in (
            ("item", "N"),
            ("list", "N, z"),
            ("list", "(y N z)"),
            ("item", "y;k=N"),
            ("dictionary", "k=N, z"),
        )
    }
    out["decimals"] = {
        ("verdict", f, v)
        for f in FORMATS
        for v in (
            "accepted",
            "DECIMAL_INTEGER_DIGITS",
            "DECIMAL_FRACTION_DIGITS",
            "DECIMAL_NO_FRACTION",
            "INTEGER_DIGITS",
        )
    } | out["integers"] - {("verdict", f, "NUMBER_DIGIT") for f in FORMATS}
    out["dates"] = {
        ("verdict", f, v)
        for f in FORMATS
        for v in ("accepted", "NUMBER_DIGIT", "INTEGER_DIGITS", "DATE_DECIMAL")
    }
    out["byte-sequences"] |= {
        ("verdict", f, v)
        for f in ("item", "list")
        for v in (
            "accepted",
            "BYTE_SEQUENCE_UNCLOSED",
            "BYTE_SEQUENCE_CHARACTER",
            "BYTE_SEQUENCE_PADDING",
            "BYTE_SEQUENCE_LENGTH",
        )
    }
    out["imports"] = {("run", date, n) for date in (True, False) for n in RUNS}
    out["no-utf8"] = {("octets", f, "NOT_ASCII") for f in FORMATS}
    out["writes"] = {("kind", k) for k in BARE_KINDS} | {("verdict", f, "written") for f in FORMATS}
    out["write-refusals"] = {("verdict", f, r) for f in FORMATS for r in WRITE_REASONS}
    out["choice-length-limit"] = {
        ("verdict", f, v) for f in FORMATS for v in ("accepted", "max_length")
    }
    out["choice-length-limit"] |= {
        ("verdict", "item", v) for v in ("min_length", "options", "NOT_ASCII")
    }
    out["choice-length-limit"] |= {
        ("verdict", "list", "min_length"),
        ("octets", "item", "max_length"),
    }
    for name in (
        "rfc-examples",
        "lists",
        "dictionaries",
        "items",
        "inner-lists",
        "parameters",
        "empty-fields",
        "first-fault",
        "minimums",
        "sampled",
        *WG_FAMILIES,
    ):
        out.setdefault(name, set())
    return out


def complete(w: Suite) -> None:
    """Stops the writer where a family is missing or a class it must hold, or a reason of the
    library is in no case."""
    by_name = {f.name: f for f in w.families}
    for name, wanted in needed().items():
        if name not in by_name:
            raise SystemExit(f"the family {name} is missing")
        missing = wanted - classes(by_name[name])
        if missing:
            raise SystemExit(
                f"{name}: {len(missing)} classes missing, {sorted(missing, key=str)[:5]}"
            )
        if not by_name[name].cases:
            raise SystemExit(f"the family {name} holds no case")
    found = {c.get("refused", {}).get("reason") for f in w.families for c in f.cases}
    for reason in READ_REASONS + WRITE_REASONS:
        if reason not in found:
            raise SystemExit(f"no case is refused for {reason}")
    for name, _ in CHOICES:
        if not w.rests[name]:
            raise SystemExit(f"no case rests on the choice {name}")


def stray(directory: Path, suite: list[lc.Family]) -> list[Path]:
    written = {f"{f.name}.json" for f in suite}
    return sorted(p for p in directory.glob("*.json") if p.name not in written)


def main() -> None:
    w = suite_built()
    cases_dir = HERE.parent / "cases"
    strays = stray(cases_dir, w.families)
    if "--check" in sys.argv[1:]:
        for path in strays:
            print(f"{path.name}: in the suite, and not written by write_cases.py")
        if strays:
            sys.exit(1)
    else:
        for path in strays:
            path.unlink()
            print(f"{path.name}: removed, as no family writes it")
    lc.main_write(HERE, families)


if __name__ == "__main__":
    main()
