# Conformance

The same questions asked of every port, and the answers held to each other and to RFC 9651. It is
what "the ports agree" means.

The stated cases are [`cases/`](cases/), texts and their answers in JSON, with the contract a
port's reader is written to in [`cases/README.md`](cases/README.md), which holds the contract every
ltr8 hub's suite shares and then this hub's formats, values, reasons, options, choices and
families. [`tools/`](tools/) writes and checks them. The HTTP working group's tests are carried
unchanged in [`structured-field-tests/`](structured-field-tests/SOURCES.txt), and each is a case.
The first corpus is a proposal, and awaits the owner; the Java reads it, on its `main`, not
released.

## What it is held to

- **Cases with stated answers**, taken from RFC 9651 where it gives them, its examples among them,
  and from the tests of the HTTP working group (https://github.com/httpwg/structured-field-tests),
  which state a verdict, a value and a canonical text but no reason and no index. They are
  carried byte for byte with their licence, and each is converted to a case with this library's
  reason and index (`cases/README.md`, The working group's tests). A comparison of ports alone
  cannot find a mistake every port shares.
- **Every answer can be stated.** Each case is a field's text, the type it is read as, and the
  value read and the text written; or the reason and the index of the refusal; or a value and the
  text it is written as, or the writer's refusal. A refusal's message is each port's own and is not
  compared, and a refusal holds nothing of the input.
- **The same reason and index in every port** for the same text. A reason and an index are this
  library's, since RFC 9651 states neither. Where a part is read by another ltr8 library, the case
  states this library's reason and index as the map from that library's refusal gives them.
- **A port's reader**, a test of its own that reads every case and asks it of the library, at a
  commit of this hub the port pins.
- **A deliberate difference is a rule that names its entry** of `docs/differences.md`, allows that
  difference and nothing wider, and is added with the entry in one change.
- **A check of the suite itself**: a wrong answer planted in a copy of the cases is shown to fail a
  port's reader.

## A difference

Two ports that differ are not settled here: the suite says where, and the RFC says who.
[`.claude/skills/conformance`](../.claude/skills/conformance/SKILL.md) is what to do with one.

## What it does not show

A behaviour outside its cases. See the issues labelled `conformance`.
