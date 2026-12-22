# Where the ports differ on purpose

A difference between two ports is a defect in one of them unless it is listed here. An entry says
what differs, why, and whether it changes an answer: one that does has a rule in the conformance
suite, named in the entry, so that the suite expects it and nothing else.

No difference is listed. No port is implemented: the Java port's repository holds no code yet.

## Capability declarations

A port declares each capability of the suite it lacks, and its reader skips exactly the cases a
declaration marks. The suite's README lists them under The capabilities: `octets`,
`lone_surrogates`, and each reason of the writer, `KEY`, `INTEGER_RANGE`, `DECIMAL_RANGE`,
`STRING_CHARACTER`, `TOKEN`, `DATE_RANGE` and `DISPLAY_STRING_SCALAR`. No port declares any yet.

| Port | Declares it lacks |
| --- | --- |

## Ones that change an answer

None.

## Ones that change no answer

None.
