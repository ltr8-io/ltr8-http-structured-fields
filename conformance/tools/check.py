"""Checks the suite without any port: every file and case against the contract in
``../cases/README.md`` and the formats below; each value against the shapes the README states; a
writer's reason only where a value is written; the README's tables of families, capabilities and
limits; its table of the working group's tests against the files carried in
``../structured-field-tests/``, and those files against the digests ``SOURCES.txt`` gives; that
the suite is as ``write_cases.py`` writes it, with no file it does not write; and that the README's
table of choices names, row by row, exactly the cases ``write_cases.choices`` finds resting on each.
Exits 1 on any fault, naming each.

usage: check.py [--cases DIR]

Given ``--cases``, it checks that directory and not the hub's, and skips the comparison with the
writer: it is how a copy with planted faults is checked.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import httpwg  # noqa: E402
import ltr8cases as lc  # noqa: E402
import write_cases  # noqa: E402

INT64 = 2**63
INTEGER = re.compile(r"-?(0|[1-9][0-9]*)")
DECIMAL = re.compile(r"-?(0|[1-9][0-9]*)\.(0|[0-9]*[1-9])")
HEX = re.compile(r"([0-9a-f]{2})*")


def an_integer(v) -> str | None:
    if not isinstance(v, str) or not INTEGER.fullmatch(v) or v == "-0":
        return "no integer written in its shortest decimal form"
    return None if -INT64 <= int(v) < INT64 else "an integer no 64 bits hold"


def a_decimal(v) -> str | None:
    if not isinstance(v, str) or not DECIMAL.fullmatch(v) or v == "-0.0":
        return "no decimal written in its shortest form with a point"
    return None


BARE = {
    "integer": an_integer,
    "decimal": a_decimal,
    "string": lc.text_fault,
    "token": lc.text_fault,
    "byte_sequence": lambda v: None if isinstance(v, str) and HEX.fullmatch(v) else "no base16",
    "boolean": lc.a_bool,
    "date": an_integer,
    "display_string": lc.text_fault,
}


def bare(v) -> str | None:
    if not isinstance(v, dict) or len(v) != 1 or next(iter(v)) not in BARE:
        return f"no bare item: {str(v)[:60]}"
    kind = next(iter(v))
    fault = BARE[kind](v[kind])
    return f"{kind}: {fault}" if fault else None


def entries(v, value_check) -> str | None:
    """An ordered map: an array of key and value, no key given twice."""
    if not isinstance(v, list):
        return "no array of keys and values"
    seen = []
    for entry in v:
        if not isinstance(entry, dict) or sorted(entry) != ["key", "value"]:
            return "an entry of no key and value"
        fault = lc.text_fault(entry["key"]) or value_check(entry["value"])
        if fault:
            return fault
        if entry["key"] in seen:
            return "a key given twice"
        seen.append(entry["key"])
    return None


def parameters(v) -> str | None:
    return entries(v, bare)


def item(v) -> str | None:
    if not isinstance(v, dict) or sorted(v) != ["bare_item", "parameters"]:
        return "no item"
    return bare(v["bare_item"]) or parameters(v["parameters"])


def member(v) -> str | None:
    if isinstance(v, dict) and "inner_list" in v:
        if sorted(v) != ["inner_list", "parameters"] or not isinstance(v["inner_list"], list):
            return "no inner list"
        return next(filter(None, map(item, v["inner_list"])), None) or parameters(v["parameters"])
    return item(v)


def a_list(v) -> str | None:
    if not isinstance(v, list):
        return "no array of members"
    return next(filter(None, map(member, v)), None)


def a_dictionary(v) -> str | None:
    return entries(v, member)


OPTIONS = dict.fromkeys(write_cases.LENGTHS, lc.an_int(-lc.LARGEST))
REASONS = {
    **dict.fromkeys(write_cases.READ_REASONS, True),
    **{r: False for r in write_cases.WRITE_REASONS if r not in write_cases.READ_REASONS},
}
SPEC = lc.Spec(
    {
        name: lc.Format(
            name,
            writes=True,
            octets=True,
            written=True,
            options=OPTIONS,
            reasons=REASONS,
            constraints=frozenset(OPTIONS),
            defaults=frozenset({"max_length"}),
            value=value,
            options_refused=True,
        )
        for name, value in (("list", a_list), ("dictionary", a_dictionary), ("item", item))
    }
)


def case_faults(cases_dir: Path) -> list[str]:
    """What the README says that the contract leaves to the hub: a writer's reason refuses only a
    value, and a reason of the reader alone refuses only a text."""
    faults = []
    for path in lc.family_files(cases_dir):
        data = lc.read_file(path, [])
        for case in data["cases"] if data else []:
            reason = case.get("refused", {}).get("reason")
            if reason is None:
                continue
            if "value" in case and reason not in write_cases.WRITE_REASONS:
                faults.append(f"{path.name}: {case['id']}: a value refused for {reason}")
            if "value" not in case and reason not in write_cases.READ_REASONS:
                faults.append(f"{path.name}: {case['id']}: a text refused for {reason}")
    return faults


def section(lines: list[str], heading: str) -> list[str]:
    if heading not in lines:
        return []
    start = lines.index(heading) + 1
    end = next((i for i in range(start, len(lines)) if lines[i].startswith("## ")), len(lines))
    return lines[start:end]


def working_group_faults(readme: Path) -> list[str]:
    """The README's table of the working group's files against what each holds, and each carried
    file against the digest ``SOURCES.txt`` gives it."""
    faults = []
    lines = readme.read_text(encoding="utf-8").splitlines()
    rows = lc.table_rows(section(lines, "## The working group's tests"), "File") or []
    listed = {}
    for cells in rows:
        name = re.fullmatch(r"`([^`]+)\.json`", cells[0])
        if name and len(cells) == 5:
            listed[name[1]] = tuple(int(c.replace(",", "")) for c in cells[1:4])
        elif cells[0] == "All" and len(cells) == 5:
            listed["All"] = tuple(int(c.replace(",", "")) for c in cells[1:4])
        else:
            faults.append(f"README.md: a row of the working group's tests unread: {cells[:1]}")
    counts = httpwg.counts()
    counts["All"] = tuple(sum(row[k] for row in counts.values()) for k in range(3))
    for name in sorted(set(counts) | set(listed)):
        if listed.get(name) != counts.get(name):
            faults.append(
                f"README.md: {name}.json holds {counts.get(name)}, not {listed.get(name)}"
            )
    sources = (httpwg.CARRIED / "SOURCES.txt").read_text(encoding="ascii").splitlines()
    digests = dict(re.findall(r"^([0-9a-f]{64})  (\S+)$", "\n".join(sources), re.MULTILINE))
    carried = {
        p.relative_to(httpwg.CARRIED).as_posix()
        for p in httpwg.CARRIED.rglob("*")
        if p.is_file() and p.name != "SOURCES.txt"
    }
    for name in sorted(carried | set(digests.values())):
        path = httpwg.CARRIED / name
        digest = next((d for d, n in digests.items() if n == name), None)
        if digest is None:
            faults.append(f"structured-field-tests/{name}: carried and no digest in SOURCES.txt")
        elif not path.is_file():
            faults.append(f"structured-field-tests/{name}: in SOURCES.txt and not carried")
        elif hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            faults.append(f"structured-field-tests/{name}: not the bytes SOURCES.txt names")
    return faults


def choice_faults(readme: Path) -> list[str]:
    """The README's table of choices against the ids each choice decides, row by row in the order
    ``write_cases.CHOICES`` gives them."""
    rows: list[list[str]] = []
    lines = readme.read_text(encoding="utf-8").splitlines()
    for line in section(lines, lc.CHOICES):
        if line.startswith("| ") and not set(line) <= set("|- "):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cells[-1] != "Cases":
                rows.append(re.findall(r"`([^`]+)`", cells[-1]))
    found = write_cases.choices()
    if len(rows) != len(found):
        return [f"README.md: {len(rows)} choices listed, not {len(found)}"]
    return [
        f"README.md: the choice {name} names {sorted(set(listed) ^ set(ids))[:5]} wrongly"
        for listed, (name, ids) in zip(rows, found.items(), strict=True)
        if sorted(listed) != sorted(ids)
    ]


def stray_faults(cases_dir: Path) -> list[str]:
    return [
        f"{p.name}: in the suite, and not written by write_cases.py"
        for p in write_cases.stray(cases_dir, write_cases.families()[0])
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    cases = args.cases or HERE.parent / "cases"
    faults = case_faults(cases) + working_group_faults(cases / "README.md")
    if not args.cases:
        faults += choice_faults(cases / "README.md") + stray_faults(cases)
    for fault in faults:
        print(fault)
    if faults:
        sys.exit(1)
    lc.main_check(SPEC, cases, None if args.cases else write_cases.families)


if __name__ == "__main__":
    main()
