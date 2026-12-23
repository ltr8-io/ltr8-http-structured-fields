# The questions, and what each port calls them

A port is the same questions in its language's idiom. This is the map: a question is asked of every
port, under the name its row gives. A name a port adds or changes is added or changed here in the
same change.

No question is fixed yet. The Java is implemented, on its `main`, not released, and its names
stand below as the Java's: where the point of the first issue a name falls under is not ruled, the
name is the writer's choice and awaits the owner. This page says what RFC 9651 reads and writes,
what the library imports from the other ltr8 libraries and what it keeps, and the names that follow
from the project's. Each line says whether it is decided, and by whom, or proposed. A
proposal awaits the owner; the open decisions are the project's first issue. Before a port's first
version its names are free; after it, a rename is a major version.

## What RFC 9651 reads and writes

RFC 9651 defines its types in section 3, the reading of a field's text in section 4.2 and the
writing of a value in section 4.1. A field is read as the type the caller names, a
"field_type (one of "dictionary", "list", or "item")" (section 4.2). A field sent as several lines
is read as one value: "parsers MUST combine all field lines in the same section (header or
trailer) that case-insensitively match the field name into one comma-separated field-value"
(section 4.2). Whether the caller or the library joins them is for the surface to settle.

| Type | Section | What it holds | Read | Written |
| ---- | ------- | ------------- | ---- | ------- |
| List | 3.1 | members, each an Item or an Inner List | 4.2.1 | 4.1.1 |
| Inner List | 3.1.1 | Items, and parameters | 4.2.1.2 | 4.1.1.1 |
| Parameters | 3.1.2 | an ordered map of keys to bare items | 4.2.3.2 | 4.1.1.2 |
| Dictionary | 3.2 | an ordered map of keys to members | 4.2.2 | 4.1.2 |
| Item | 3.3 | a bare item, and parameters | 4.2.3 | 4.1.3 |
| Integer | 3.3.1 | -999,999,999,999,999 to 999,999,999,999,999 | 4.2.4 | 4.1.4 |
| Decimal | 3.3.2 | at most 12 digits before the point and 3 after | 4.2.4 | 4.1.5 |
| String | 3.3.3 | the characters `%x20-7E`, with `"` and `\` escaped | 4.2.5 | 4.1.6 |
| Token | 3.3.4 | a letter or `*`, then `tchar`, `:` and `/` | 4.2.6 | 4.1.7 |
| Byte Sequence | 3.3.5 | octets, written in base64 between colons | 4.2.7 | 4.1.8 |
| Boolean | 3.3.6 | `?1` or `?0` | 4.2.8 | 4.1.9 |
| Date | 3.3.7 | seconds from 1970-01-01T00:00:00Z, as `@` and an Integer | 4.2.9 | 4.1.10 |
| Display String | 3.3.8 | Unicode scalar values, percent-encoded UTF-8 within `%"` and `"` | 4.2.10 | 4.1.11 |

The ABNF of Appendix C illustrates the syntax and is not normative: "If there is disagreement
between the parsing algorithms and ABNF, the specified algorithms take precedence."

The grammar of a field itself, RFC 9110 section 5, is not this library's. It is ltr8-http's.

## What is imported

The owner, 2026-12-22, of the draft in Java that read RFC 9651 inside ltr8-http
(ltr8-io/ltr8-http-java#28): "I agree it shouldn't. It re-implements various mini-parsers that could
be imported from other ltr8-* and it is large enough to be its own project." And of what it
imports: "In terms of the imports vs building your own. ltr8-number should have an option for
accepting leading zeros.  and datetime should have a epoch seconds reader.  So its also a question
of providing lenient options to parsers."

So it is decided that the library imports its reading of a number from ltr8-number, of a count of
seconds from ltr8-datetime and of base64 from ltr8-bytes, each through an option or a reader those
libraries add. What each adds is settled at that library's hub, by the issue the table names. None
of it is released.

| Part | From | What that library adds | Its issue | State there |
| ---- | ---- | ---------------------- | --------- | ----------- |
| An Integer's and a Decimal's grammar: leading zeros read, no exponent | ltr8-number | `allow_leading_zeros` and `refuse_exponent`, switches of its grammar | ltr8-io/ltr8-number#71 | the hub's cases merged; the Java's on its `main`, not released, at `23a81ee` |
| The bounds on their digits: 15, or 12 and 3 | ltr8-number | `max_integer_digits`, `max_decimal_integer_digits` and `max_fraction_digits`, bounds of its grammar, refused as syntax, `CHARACTER` at the first character past a bound, and in `scan` too | ltr8-io/ltr8-number#72 | ruled on that issue; the Java's on its `main`, not released, at `23a81ee` |
| An Integer's and a Decimal's value | ltr8-number | nothing: its read of an `int64` and of a decimal, as they are | ltr8-io/ltr8-number#72, point 6 | ruled on that issue |
| A Decimal's text, rounded to three places | ltr8-number | a writer of an exact decimal to a number of places, its option `rounding` set to `half_even`, refusing past `max_integer_digits` as a constraint | ltr8-io/ltr8-number#72, points 7 to 10 | ruled on that issue; the Java's on its `main`, not released, at `23a81ee` |
| A Date's count of seconds | ltr8-datetime | a reader of seconds from the epoch, which answers the text, the count as the host's integer, and the host's own type for an instant | ltr8-io/ltr8-datetime#58 | the hub's cases merged; the Java's on its `main`, not released, at `6ad9fb7` |
| The bound on a Date's digits | ltr8-datetime | a bound on the count's digits as written, an option unset unless given | ltr8-io/ltr8-datetime#58 | ruled on that issue; its name, its range and its refusal not ruled; the Java's `maxDigits` on its `main`, not released, at `6ad9fb7` |
| A Byte Sequence's base64, read | ltr8-bytes | `allow_missing_padding`, off unless set; and in the Java, a reason and an index for every refusal | ltr8-io/ltr8-bytes#55 and #54 | the hub's cases merged; the Java's merged on its `main`, not released, at `45dba27`; #55 open, its option and each of its points proposed and awaiting the owner |

Of the Date's bound, the owner, 2026-12-22: "\"ltr8-datetime: a digit bound for the Date.\" agree..
don't put a dependency on ltr8-number though." The inner quotation is the heading of the point put
to the owner. So ltr8-datetime reads and counts its own digits, and does not depend on ltr8-number.
This library imports the Date's bound from ltr8-datetime, as it imports the Integer's and the
Decimal's from ltr8-number.

The owner, 2026-12-22, of the version that holds ltr8-number's part: "the next version will include
all fixes with the version number to be determined when ready." No version of any of the three is
set. The Java of this library builds against each at the commit of its port's `main` named above,
its `DEPENDENCY_PINS`, and is released after they are.

Proposed, and awaiting the owner:

- **The rest of the imports.** A Byte Sequence's base64 written by ltr8-bytes' writer, which pads
  and writes zero pad bits as section 4.1.8 asks. A text's length counted in code points by
  ltr8-unicode-units, as every ltr8 library counts it by the owner's rule. A Display String's UTF-8
  judged by ltr8-unicode-units, and a value to be written checked there for a lone surrogate, as
  the draft does.
- **What is not imported.** Nothing from ltr8-internet: RFC 9651's percent-encoding reads
  lower-case hexadecimal digits alone and leaves every other visible character raw, which is no
  URI's percent-encoding. Nothing from ltr8-http: a Token and a String are RFC 9651's, and not RFC
  9110's `token` and `quoted-string`.
- **The runtime dependencies** that follow: ltr8-unicode-units, ltr8-bytes, ltr8-number and
  ltr8-datetime, each at the version that holds what is imported.

## What the library keeps

Proposed, and awaiting the owner: what RFC 9651 alone defines.

- The text turned into ASCII (section 4.2, step 1), the spaces and OWS between members, and the
  structure: Lists, Inner Lists, Dictionaries, Parameters and keys.
- The String, the Token, the Boolean, and the Display String's percent-decoding.
- A Byte Sequence's alphabet (section 4.2.7, step 6), judged before the content goes to ltr8-bytes.
- A Date's `@`, and its refusal of a Decimal.
- The map from an import's refusal to this library's reason and index. ltr8-number refuses with
  `CHARACTER` and `END` at an index, and this library names the fault by the character before that
  index and the one at it, as ltr8-io/ltr8-number#72 sets out. ltr8-bytes' and ltr8-datetime's
  refusals are mapped the same way. No refusal of an import holds anything of the input, and no map
  reads the text again.
- The Integer's range on a write (section 4.1.4), and a value's other checks before it is written.

Once the imports are released, every bound on digits is an imported reader's. The library finds
a run and cuts what it hands, as The imports of the cases README states, and decides no answer by
a count of its own.

## The names

The name is decided. The project was created on 2026-12-22 as ltr8-http-structured-fields, on the
owner's words: "\"ltr8-http-structured-fields\" agree.. any length restrictions on library names
like maven central/pypi/etc?" Of the Java's package, the owner then: "structuredfields is probably
a good idea.. what would it look like across languages? ltr8-structuredfields?" The Java's writer
built its module and package as `io.ltr8.http.structuredfields` on those words.

The project was renamed on 2026-12-23, on the owner's word: "close ltr8-http-java#28 and rename to
ltr8-http-structuredfields". GitHub redirects the old names of the hub and of the Java port's
repository. Every name below follows the new name, and the Java's module and package are
unchanged. No registry's length rule is reached by the names below.

| What | Name | State |
| ---- | ---- | ----- |
| The hub | `ltr8-io/ltr8-http-structuredfields` | made |
| A port's repository | `ltr8-io/ltr8-http-structuredfields-<language>` | the family's pattern; each made on the owner's word |
| The Java port's repository | `ltr8-io/ltr8-http-structuredfields-java` | made, on the owner's word; its first implementation on its `main`, not released |
| Maven Central | `io.ltr8:ltr8-http-structuredfields` | the family's pattern |
| npm | `@ltr8/http-structuredfields` | the family's pattern |
| PyPI and crates.io | `ltr8-http-structuredfields` | the family's pattern |
| The Go module | `ltr8.io/http-structuredfields` | the family's pattern |
| The website | `https://ltr8.io/http-structuredfields` | the family's pattern; the website's agent makes it |
| The Java module and package | `io.ltr8.http.structuredfields` | the Java's writer chose one word on the owner's words above, before the rename; it is now the name with each hyphen a dot, the hub's proposal; the owner has not ruled on the package itself |
| The Python import | `ltr8.http_structuredfields` | proposed: the name after `ltr8-` with its hyphens as underscores, as `ltr8.unicode_units` |
| The Go package | `structuredfields` | proposed: the module's last word, as `units` and `identifier` are of theirs |

## What the first corpus proposes

Proposed, and awaiting the owner: the first corpus (`conformance/cases/README.md`) states these as
cases, so that a ruling the other way names the cases it changes. Its section The choices lists
each reading that RFC 9651, the family's rules and the rulings leave open, with the cases on it.

- **Three formats**, `list`, `dictionary` and `item`, each read from a text, or from octets as a
  capability, and each written. The caller joins a field's lines with `, ` before the read.
- **The values**: a bare item as a one-key object of its type, an Integer and a Date as their
  decimal digits in a string, a Decimal as its digits in the shortest form, a Byte Sequence as
  base16; an ordered map as an array of key and value, a key given again keeping its first place.
- **Twenty-seven reasons of a read**, each naming the type whose step refused, with an index by
  the family's rule; and seven of the writer, with none. A character beyond ASCII is refused first,
  at its index, as section 4.2's first step.
- **The imports' maps**: ltr8-number's `CHARACTER` and `END`, ltr8-datetime's `DIGIT` and
  ltr8-bytes' `LENGTH`, `PADDING` and `TRAILING`, each onto this library's reason and index.
- **Every setting of each import, the range handed and its length**
  (`conformance/cases/README.md`, The imports). ltr8-number's `scan`, under `allow_leading_zeros`,
  `refuse_exponent` and the bounds 15, 12 and 3, is handed the text from the number's start to the
  text's end, and holds no length. ltr8-datetime's `epoch-seconds`, under `allow_leading_zeros`,
  `max_digits` 15, `min` -999999999999999 and `max` 999999999999999, is handed the sign and no more
  than sixteen digits, with `max_length` 17, so that its own length never refuses what this library
  refuses at the sixteenth digit. ltr8-bytes' `base64`, under `allow_missing_padding`, is handed the
  content between the colons, whose octets never reach its 16 MiB. ltr8-io/ltr8-bytes#55 is open,
  and three rows of The choices rest on its points: `missing-padding-read` on point 1,
  `pad-bits-read` and `extra-padding-refused` on point 2, and `length-at-content-start` on point 3.
- **Two options**, `max_length`, 32,768 code points by default and 262,144 at most, and
  `min_length`, each a constraint on the text judged first. No limit. A 0 is a figure set, as
  ltr8-datetime has it, and a port that cannot hold -1 passes the two cases that state it.

**The default length: the facts, not decided.** RFC 9651 section 3.2: "Parsers MUST support
Dictionaries containing at least 1024 key/value pairs and keys with at least 64 characters."
Appendix B: "Implementations are allowed to limit the size of different structures, subject to
the minimums defined for each type." No least size of a whole field is set. Read together, the
least such Dictionary is 66,559 characters with `,` between members, 67,582 as written with `, `,
and 69,630 as `key=1`: the proposed default of 32,768 refuses all three, and the ceiling of 262,144
reads them. Read apart, every least size fits under 32,768, the longest a Byte Sequence at 21,850
characters. Neither reading is chosen beyond the proposal that stands: the owner decides.

The draft in Java (ltr8-io/ltr8-http-java#28) has the same 27 reasons of a read, and parts from
the corpus in these places:

- It points an unclosed String, Byte Sequence, Display String or Inner List at its opening, and a
  trailing comma at the comma. The corpus points each at the end of the text, where the family's
  rule puts a refusal where more was wanted.
- It points `BYTE_SEQUENCE_LENGTH` at the last character before any padding, and the corpus at the
  content's first character (a choice). It refuses `:TWFuT=:` for `BYTE_SEQUENCE_LENGTH`, and the
  corpus, reading as ltr8-bytes reads, for `BYTE_SEQUENCE_PADDING` at the `=`.
- It points `BYTE_SEQUENCE_PADDING` at the first `=`, and the corpus at the character ltr8-bytes
  refuses: the working group's `extra padding`, `:aGVsbG8==:`, at 9 and not 8.
- It points `STRING_ESCAPE` at the `\` and `DISPLAY_STRING_ESCAPE` at the `%`, and the corpus at
  the first character after it that is not admitted, or the end (a choice).
- It reads a Date's Decimal before refusing it, so that `@1.1234` is `DECIMAL_FRACTION_DIGITS`,
  where the corpus refuses the point as `DATE_DECIMAL` (a choice).
- Its writer's reason for a lone surrogate is `DISPLAY_STRING_SURROGATE`, where the corpus
  proposes `DISPLAY_STRING_SCALAR`.

## The questions

None is fixed. Each joins this table with its name in each port when the first port names it. The
corpus asks these, and the Java's names are its writer's, on its `main`, not released, awaiting the
owner:

| Question | Java | TypeScript | Python | Go | Rust |
| -------- | ---- | ---------- | ------ | -- | ---- |
| Read a List from a text | `SfList.parse`, `tryParse`, `isValid` | | | | |
| Read a Dictionary from a text | `SfDictionary.parse`, `tryParse`, `isValid` | | | | |
| Read an Item from a text | `SfItem.parse`, `tryParse`, `isValid` | | | | |
| Read any of them from octets, a capability | `StructuredFieldParser.parse(byte[], from, to)` | | | | |
| Read a range of a larger text | `StructuredFieldParser.parse(CharSequence, from, to)` | | | | |
| Make a parser with `max_length` and `min_length` | `SfList.parser()`, `SfDictionary.parser()`, `SfItem.parser()`, then `maxLength`, `minLength` and `build()` | | | | |
| Write a List, a Dictionary or an Item | `toString()`; a value refused as it is made | | | | |
| A read's refusal | the sealed `StructuredFieldParserException`, over `StructuredFieldSyntaxException` (27 reasons, `index()`) and `StructuredFieldConstraintException` (`MIN_LENGTH`, `MAX_LENGTH`, `bound()`) | | | | |
| A writer's refusal | `StructuredFieldValueException` (7 reasons), outside the sealed base | | | | |

The Java's values, under point 9 of the first issue and awaiting the owner: `SfList`,
`SfDictionary`, `SfItem`, `InnerList` and `Parameters`; and the bare items `SfInteger` over a
`long`, `SfDecimal` over a `BigDecimal` rounded as it is made, where point 9 proposes rounding
when written and waits on ltr8-io/ltr8-number#78, `SfString`, `SfToken` and `SfDisplayString`
over a `String`, `SfByteSequence` over octets, `SfBoolean`, and `SfDate` over an `Instant`.
`docs/differences.md` says what the Java counts and chose.
