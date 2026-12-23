# Where the ports differ on purpose

A difference between two ports is a defect in one of them unless it is listed here. An entry says
what differs, why, and whether it changes an answer: one that does has a rule in the conformance
suite, named in the entry, so that the suite expects it and nothing else.

One port is implemented, the Java, on its `main`, not released. With no second port, no entry
parts two ports' answers yet: each below says what the Java counts or chose where another port may
do otherwise, so that a port written next knows it is no defect.

## Capability declarations

A port declares each capability of the suite it lacks, and its reader skips exactly the cases a
declaration marks. The suite's README lists them under The capabilities: `octets`,
`lone_surrogates`, and each reason of the writer, `KEY`, `INTEGER_RANGE`, `DECIMAL_RANGE`,
`STRING_CHARACTER`, `TOKEN`, `DATE_RANGE` and `DISPLAY_STRING_SCALAR`.

| Port | Declares it lacks |
| --- | --- |
| Java | nothing: it reads octets, holds a lone surrogate in a `String`, and refuses each value the writer refuses |

## Ones that change an answer

None.

## Ones that change no answer

- **What an index counts.** The Java reads a `CharSequence`, whose index counts UTF-16 units, and
  a `byte[]`, whose index counts octets, each from the start of what the caller handed, a range
  included. The contract allows it: "A port whose own index counts another unit, UTF-16 units in
  Java and JavaScript or octets in Go and Rust, converts it before comparing", and a read of a
  range is one "where both a refusal's index and an accepted read's end count from the larger
  text's start" (`conformance/cases/README.md`, Indexes and lengths, and Judging a case). Over a
  whole text the Java's index is the count of code points too, since every character before a
  refusal's index is ASCII: one beyond it is refused first, `NOT_ASCII`. Over a range, the
  characters before its start are the caller's, of any kind, and count in UTF-16 units: U+1F600,
  `1` and `,`, a `CharSequence` of four units read as a List over `[2, 4)`, is refused
  `TRAILING_COMMA` at 4 by the Java, where its count in code points is 3. Its reader converts,
  and the index less the range's start is the count of code points in every case.
- **A value is judged as it is made.** The Java refuses a value RFC 9651 section 4.1 could not
  write when the caller makes it, with `StructuredFieldValueException` and one of the writer's
  seven reasons, so that a value that exists can always be written; its `toString()` is the text.
  Its reader asks a write case by making the value. The writer's refusal is no
  `StructuredFieldParserException`, the sealed base of a read's refusals, as point 6 of the first
  issue proposes; it awaits the owner.
- **A Decimal is rounded as it is made.** Section 4.1.5 rounds a Decimal when it is written. The
  Java's `SfDecimal` rounds it when it is made, to three places, half to even, by ltr8-number's
  writer of a decimal to places, and holds the number that writer wrote: `1.50` makes `1.5`,
  `2.0005` makes `2.0`. The text written is the same, and two Decimals are equal where they are
  written alike. `DECIMAL_RANGE` is judged once it is rounded, as section 4.1.5 judges it. It
  parts from point 9 of the first issue, which proposes holding what was read and rounding when
  written. The Java's writer chose it so that making a Decimal takes the writer's own time and no
  more: stripping a vast value's zeros is quadratic on Java 21. A caller that needs the value it
  gave keeps it itself. It awaits the owner. Whether ltr8-number's writer rounds a value of more
  places, refuses it, or leaves it to the caller is raised at that hub as a design issue,
  ltr8-io/ltr8-number#78, and point 9 waits on it. Until then the Java stays as it is.
