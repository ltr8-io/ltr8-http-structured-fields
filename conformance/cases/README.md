# The conformance suite

This directory is the conformance suite of ltr8-http-structured-fields: cases of texts and
answers, in JSON, that every port must answer as stated. Each port is to have one test, its reader,
that reads every file here and checks every case against the library. This README is everything a
reader's author needs. Its first sections are the contract every ltr8 hub's suite shares, held byte
for byte with ltr8-io-standards' `docs/case-format.md`; the later ones are this hub's formats,
values, reasons, options and families.

The cases are the first corpus, a proposal: the Java reads them, on its `main`, not released, and
what they answer awaits the owner where this hub's sections say so.

The cases are written to version 2 of the case format.

<!-- common: begin -->
## The version

This is version 2 of the case format. The version is raised when a reader written to the last one
would misread a case. The hub's README states the version its cases are written to on a line of
its own, before this contract, reading exactly `The cases are written to version N of the case
format.`, and the hub's checker holds that line to the version it checks. A reader states the
versions it reads. It finds that line first, and a suite with no such line, or of a version it
does not read, is refused as a fault whose message names the version found and the versions the
reader reads; no case of it is judged.

## Discovery

The suite is every regular file in this directory whose name ends in `.json`, matched
case-sensitively, and nothing in its subdirectories. There is no manifest and no order: a reader
lists the directory, reads each such file, and runs every case in it. A file of another name, this
README among them, is no part of the suite. Each of these is a fault: an entry whose name ends in
`.json` that is not a regular file, a directory or a symbolic link among them; a suite of no file;
a suite whose files hold no case.

## A file

A file is ASCII alone: every byte is a printable ASCII character (0x20 to 0x7E) or a line feed
(0x0A), and there is no byte order mark. It is strict JSON (RFC 8259): no object holds a key
twice, no number is `NaN` or `Infinity`, and nothing follows the object but its final line feed.
`null` appears nowhere. A reader's JSON parser may keep the last of a repeated key, so a reader is
not asked to catch one: the hub's own checker does, and a port reads a pinned commit, or a checkout
the hub's checker has passed.

A file is one JSON object with exactly these keys:

- `family`: a string equal to the file's name without `.json`.
- `about`: a string, one sentence ending in `.`, saying what the family aims at.
- `cases`: an array of cases, possibly empty.

The layout of a file is fixed, so that a port's test may read a file, write it back as text of its
own, and compare the two. A file is these lines, each ended by a line feed:

- `{"family": F, "about": A, "cases": [`, where `F` and `A` are the two strings;
- each case, one a line, each line but the last ended by `,` before its line feed;
- `]}`.

Within a line, `, ` separates the members of an object or an array, `: ` follows a key, and there
is no other space outside a string. The keys of a case, and of a refusal, are in the order this
README lists them; the keys of every other object, `options` and each object within a value, are
in ascending order of their names, compared as ASCII. A number is an integer, written in decimal
digits with `-` before a negative one, no leading zero, no fraction and no exponent, and its
magnitude is at most 9007199254740991 (2^53 - 1): a quantity that can be larger is a string, in the
form the hub's README states. In a string, `"` and `\` are written `\"` and `\\`; backspace, form
feed, line feed, carriage return and tab `\b`, `\f`, `\n`, `\r` and `\t`; every other character
below U+0020 or above U+007E `\uXXXX`, in four lower-case hexadecimal digits, a supplementary
character as the two escapes of its UTF-16 surrogate pair; every other character, `/` among them,
as itself. This is what Python's `json.dumps` writes with `ensure_ascii=True` and its default
separators. A reader's JSON parser decodes every escape alike, and judging a case needs none of
this layout.

## A case

A case is a JSON object with these keys, in this order:

- `id`: a string `FAMILY.NAME`, where `FAMILY` is its file's family and `NAME` matches
  `[a-z0-9-]+(\.[a-z0-9-]+)*`. An id is unique in the whole suite and never reused for another
  case. A reader reports a failure by it.
- `format`: a string, the question asked: one of the formats this README's table lists. A format
  reads a text to a value, writes a value as text, or both.
- `options`: absent, or an object of the options the question is asked under, each named and valued
  as this README's table of options says for the format. An option the object does not name is
  unset, and one this README gives a default then holds it. Which reads the question is asked of
  follows from the object (Judging a case). An option whose value is a list is the set the list
  holds, never a way of saying the option is unset. A list this README says admits what it holds
  admits nothing when it is empty, so no parser is made with it and the case refuses the options; a
  list that excludes what it holds excludes nothing when it is empty, and the parser is made as the
  options are written.
- At most one of:
  - `input`: a text value (below), read by the format.
  - `octets`: a string of lower-case base16 digits, the octets read by a format this README says
    reads octets. It is used only where the octets are no UTF-8 of a text; a text's octets are
    stated as its `input`.
  - `value`: a value, in the shape this README gives the format, written by it. A case that holds
    one holds no `options`, since a write is asked of no parser, unless this README says that the
    format's writer takes them.
- Then:
  - with `input` or `octets`, exactly one of `refused` and `accepted`, and `written` beside
    `accepted` exactly when this README says the format writes;
  - with `value`, exactly one of `refused` and `written`;
  - with none of the three, `refused`, holding `options`: the options build no parser.
- `refused`: an object with exactly one of these, in this order:
  - `reason`, a string, one of the format's reasons in this README, and `index`, an integer of
    zero or more. With `input` or `octets`, the port refuses the text with its syntax refusal, of
    that reason, at that index, and `index` is absent exactly where this README says the reason
    names no position. With `value`, the port's writer refuses the value, and `index` is absent: a
    value has no position. The reason is the case's name for why the value is refused, and a
    port's writer refusal need not carry it as data (Judging a case).
  - beside a `reason` and its `index`, possibly `value`, a text value. A case holds it only where
    this README says that a refusal of the format carries a value, and the value holds nothing made
    of the input, since a refusal holds nothing of it (Judging a case). The index is into the
    caller's own text.
  - `constraint`, a string, the name of the option broken, as `options` names it, which the case
    sets or which has a default; or of a rule this README lists for the format: one its parser
    holds every value to, which no option sets. The port refuses with its constraint refusal,
    naming that option or rule, and no index. What breaks it is the value read, from a text of the
    format, unless this README says that the constraint is on the text: then the text is refused
    for it whether or not it is of the format. A port names a constraint as it names the option or
    the rule, in its own casing: `allow_idn` is `ALLOW_IDN` or `allowIdn`, and nothing else.
  - `options`, the value `true`: building a parser with the case's options is refused.
- `accepted`: the value read, in the shape this README gives the format. A format that answers
  only whether a text is of it reads no value: its `accepted` is `true` where the text is of it
  and `false` where it is not, and its `refused` is only ever the options.
- `written`: a text value, the text the format writes for the value: the value read, for a case
  with `input` or `octets`, or `value`.

## Text values

A text value is a sequence of Unicode code points. Every string in a case is one: an `input`, a
`written`, and any string within a `value`, an `accepted` or an option. Each is written in one of
two ways:

- a JSON string, whose escapes the reader's JSON parser decodes. A string never holds a lone
  surrogate, escaped or not; a surrogate pair's escapes denote the one supplementary code point
  they encode.
- exactly when the text holds a lone surrogate (a code point from U+D800 to U+DFFF), a JSON array
  of its code points, each an integer from 0 to 1114111 (0x10FFFF). An array never holds a high
  surrogate directly followed by a low one.

"Exactly when" holds both ways: an array that holds no lone surrogate, the empty array among them,
is a fault where a text is, and so is a string that holds a lone surrogate. No shape a hub gives a
value holds an array of integers one of which is from 55296 to 57343 (U+D800 to U+DFFF) but as a
text, so a reader tells a text written as an array by its content. A port whose string type
cannot hold a lone surrogate declares that it lacks the capability `lone_surrogates` (below).

A text that holds a lone surrogate has no octets: no UTF-8 encodes it, and it is never read as
octets. An encoder that writes another character in its place, as JavaScript's `TextEncoder` writes
U+FFFD and Java's `String.getBytes` a question mark, gives the octets of another text, so a reader
that reads a case's `input` as its UTF-8 octets asks no such read of such an input.

## Indexes and lengths

An index counts the code points of the text read from its start, the first being 0, a
supplementary character counting as one; the end of the text is its length. Where the input is
`octets`, or a port reads a case's `input` as its UTF-8 octets, the index counts octets instead:
the octet index of the code-point index `i` is the length of the UTF-8 encoding of the text's
first `i` code points. A port whose own index counts another unit, UTF-16 units in Java and
JavaScript or octets in Go and Rust, converts it before comparing. The conversion is exact: an
index stands before a character or at the end, never inside one. A port's index that falls
outside the text, or inside a character, fails the case: the reader never reads it as no index.
A refusal's index is into the text read, the caller's own, whether or not the refusal holds a
`value`.

A length a format judges a text by, a whole number of quanta or a maximum, counts code points too,
unless this README says otherwise for the format. Most texts are ASCII, where every unit agrees. A
length an option states of the value counts the value's own unit, which this README names for the
option.

A length an option states of the text counts its code points too, in every port. A lone surrogate
counts one, and so does a surrogate pair. Where the input is `octets`, each well-formed character of
their UTF-8 counts one, and so does each maximal subpart of an ill-formed sequence (the Unicode
Standard, section 3.9), the one U+FFFD a decoder puts in its place: `E2 82` is one, and `ED A0 80`,
the octets of an encoded surrogate, three.

## Judging a case

A case with no `options` is asked of every read the port has for the format: its plain reads and a
parser made with no option. A case with `options` is asked of the parser made with them alone.
The questions a port may answer for a format are these, and the hub's `docs/surface.md` gives each
port's name for each:

- a read that raises a refusal;
- a read that answers nothing where it refuses, an absent value;
- a read that answers whether the text is of the format;
- a read of octets;
- a read of a range of a larger text, where both a refusal's index and an accepted read's end
  count from the larger text's start;
- the making of a parser from options;
- the judgement of a value by the options, which answers the option or rule it breaks, or none;
- why and where a text is refused, answered without raising;
- a write.

In a language that raises nothing, as Go and Rust, the read that raises a refusal is the one that
returns it as an error. What this contract says of a refusal raised holds of one returned.

A reader asks a case through every one of these its port has. A port that lacks a read of a range
or a refusal answered without raising skips no case for it, and declares nothing; a port that
cannot answer a case at all declares a capability (below). The reader holds each answer to the
case:

- **Refused, with a reason.** The raising read raises the port's syntax refusal for the format,
  whose reason is the case's and whose index is the case's, or has none where the case states
  none. Where this README says that a refusal of the format carries a value, it has the case's, or
  none where the case states none. The refusal answered without raising gives the same. Every other
  read refuses. A port that gives the format no raising read, only a boolean or an absent value, is
  held to the verdict alone.
- **Refused, with a constraint.** The raising read raises the port's constraint refusal, naming the
  case's option or rule, and the refusal answered without raising names the same. Every other read
  refuses. The judgement of the value names the same too. To have the value, the reader reads the
  text again with the case's options, leaving out each that names a constraint on the value. One
  that names a constraint on the text stays, and so does one that says how a text is read. The
  reader then asks the judgement of that value by all the case's options. It asks none where the
  constraint is on the text, since no value is judged, nor where no read of the port gives the
  value, as where each holds the rule that is broken.
- **Refused, the options.** Making the parser with the case's options is refused. This is a
  verdict alone: a case never states why options admit nothing, and the names a port gives to why
  are its own, in its language's idiom.
- **Accepted.** Every read accepts, and the value read equals `accepted` as this README says for
  the format; the judgement of it by the case's options names nothing. Where the case holds
  `written`, the port's writer for the format, given the value read, writes exactly that text. A
  format that answers whether answers `true` or `false` through every read, as `accepted` states.
- **A value.** The reader makes the port's value from `value`, as this README says, and writes it:
  the text is exactly `written`, or the writer refuses. A writer's refusal is held to the verdict
  alone: it is the port's own error, which need not carry the reason as data, and the reader fails
  the case only where the value is written.

What a read's refusal carries, by this contract, is its reason and its index, or its constraint, and
the value of a format whose refusals carry one. A refusal holds nothing of the input, in every port,
and is safe to log. Its message states the reason, the index, counted in the caller's own text, and
a length or a count. No message, field or cause holds a character or an octet of the input, quoted
or otherwise: no field returns the text, and no refusal keeps a host's error as its cause. An
argument the caller gave, a limit, an index or a code point, is outside the rule. A caller that
shows its text quotes it itself, with ltr8-unicode-units' quotation. The words of a message are each
port's own, and no case states them. Raising anything else, a refusal
of another type or reason, or any abnormal end, fails the case. A case passes when all of this
holds. Where this README allows a port another answer, a rule that names the port's entry in the
hub's `docs/differences.md` and allows that and nothing wider, a reader holds the port to the rule.

## Capabilities

A capability is a question some cases ask that a port may be unable to ask. A case's content marks
each capability it asks, and there are four kinds:

- `octets`: a case holding `octets`. Reading octets is optional for a port.
- `lone_surrogates`: a case holding a text written as an array of code points, anywhere.
- a writer's reason, named as the reason is: a `value` case refused for that reason. A port whose
  value cannot hold what the writer refuses for that reason lacks it.
- a capability of the hub's own, which its README states in one sentence: what in a case's content
  marks it, and what a port lacks that cannot ask it.

The hub's README lists each capability a case of its suite marks, under the heading
`## The capabilities`, in a table of one row a capability: its name in backquotes, then the number
of cases it marks. A port declares each capability it lacks, and the hub's `docs/differences.md`
states each port's declarations. A reader is given its port's declarations. It skips exactly the
cases a declaration marks, and judges every other. A declaration that marks no case of the suite
fails the reader, and so does a skip that no declaration marks. No other case is skipped.

## A limit

A limit is a refusal that no option moves (`docs/limits.md` of ltr8-io-standards): its receiver
must store the value another way, or use another reader. The case format has no kind of refusal for
it.

- The hub's README lists its limits under `## The limits`, outside this contract. A table of
  `Refusal`, `Reads`, `What it holds` and `Bound` has a row for each: the reason or constraint in
  backquotes, and the formats it applies to. A hub with no limit says `No refusal of this library
  is a limit.` in its place. A second table, of `` `max_length` of ``, `Default` and `Ceiling`,
  gives the ceiling of each format that holds a `max_length`, eight times its default.
- A case refused for a limit states its refusal as any other: a `reason`, or a `constraint`.
- A reader maps the list onto its port's kind of refusal, and the cases need no other key.
- The hub's checker holds the list to the suite: each reason or constraint is one of each format
  the row reads, and a case of each format is refused with it; each ceiling is eight times its
  default; and each format with a `max_length` has a row.

## Families

A family's name says the format it asks and what it aims at. A family whose answers rest on a
choice the library makes where its standard leaves one open, or on a place where the library
departs from its standard, is named `choice-…`, and its row in this README's table names the
document that makes the choice. Where such a choice is met within a family of the standard's
answers, this README lists it instead, under the heading `## The choices`, in a table of one row a
choice whose last cell names, each in backquotes, the ids of the cases that rest on it; the hub's
checker holds each id to the suite. Every other answer is the standard's.

A case on which a port and the standard, or the suite's own derivation, disagree is not in the
suite. It is in `../disputed/`, laid out as a family's file, each case holding after its other keys
a `dispute`: a string saying what each side answers and the clause of the standard. No reader reads
that directory; it waits for the owner's ruling, and then moves into the suite or out of the hub.

## When the suite and a reader disagree

A reader fails, as a fault of the suite and not as a case, on anything this README does not
describe:

- in the README: no line stating the version, or a version the reader does not read;
- in the directory: an entry whose name ends in `.json` that is not a regular file; no file; no
  case in any file;
- in a file: a byte that is neither printable ASCII nor a line feed, or a byte order mark; a breach
  of strict JSON, where the reader's parser can tell; `null`; a `family` that is not the file's
  name;
- a key this README does not name, in a file, a case or a refusal; a key it requires that is
  missing; a case holding two of `input`, `octets` and `value`, or two of `refused`, `accepted` and
  `written` where one is allowed;
- a value of the wrong kind: a number that is no integer, a string holding a lone surrogate, an
  array of code points holding none where a text is, an `octets` that is no lower-case base16;
- a format, an option, a reason or a constraint this README does not list for the format;
- an id not of the form `FAMILY.NAME` of its file's family, or an id that appears twice.

A fault in a file fails the reader. Whether it goes on to judge that file's well-formed cases is
its own choice; it judges every other file.

## What a reader reports

A reader reports how many files it read, how many cases it ran, how many passed, how many it
skipped for each capability its port declares, each fault with its file, and, for each case that
failed, its id and what differed: the expected and the actual verdict, reason, index, constraint,
value or text, and the entry point that answered so. It passes only when no case failed and the
suite held no fault.
<!-- common: end -->

## This hub's sections

Everything below is proposed, and awaits the owner, but where it quotes a ruling: the formats, the
values, the reasons and their indexes, the options and the choices are the first corpus's proposal
for the surface, made as cases, so that a ruling the other way names the cases it changes. The
project's open decisions are its first issue.

## The formats

Three formats, one for each type a field is read as: "field_type (one of "dictionary", "list", or
"item")" (RFC 9651, section 4.2).

| Format | Reads | Writes |
| ------ | ----- | ------ |
| `list` | a List, section 4.2.1 | section 4.1.1 |
| `dictionary` | a Dictionary, section 4.2.2 | section 4.1.2 |
| `item` | an Item, section 4.2.3 | section 4.1.3 |

Each reads an `input`, or `octets`, and every accepted case holds `written`, the text section 4.1
writes for the value read. Each writes a `value`. A text is one field value: a field sent as
several lines is read as their join, each line after the first preceded by `, `, as RFC 9110
section 5.3 joins them ("For consistency, use comma SP."). Joining the lines is the caller's; the
library reads one text.

Section 4.2's first step turns the text into ASCII, and a character beyond U+007F is refused
there, before any other fault. Reading `octets` is optional (`octets`, below): an octet beyond
0x7F is refused the same way, at its own index, so `octets` cases hold octets that are no UTF-8,
whose refusal is the same in every port.

## The values

A value is JSON as follows. Every text in it, a String, a Token, a Display String or a key, is a
text value of the contract, an array of code points where it holds a lone surrogate.

| Bare item | Stated as | What a port compares |
| --------- | --------- | -------------------- |
| Integer | `{"integer": "-42"}`: its decimal digits, a string, with no leading zero and no `-0` | the integer |
| Decimal | `{"decimal": "-1.5"}`: digits, a point and digits, a string, with no leading zero but one before the point, no trailing zero but one after it, and no `-0.0` | the number, exactly |
| String | `{"string": "a b"}` | the text |
| Token | `{"token": "foo/bar"}` | the text |
| Byte Sequence | `{"byte_sequence": "4d616e"}`: its octets in lower-case base16 | the octets |
| Boolean | `{"boolean": true}` | the boolean |
| Date | `{"date": "1659578233"}`: its seconds from 1970-01-01T00:00:00Z, as an Integer is stated | the integer |
| Display String | `{"display_string": "f\u00fc"}` | the text |

An Item is `{"bare_item": BARE, "parameters": PARAMETERS}`. An Inner List is
`{"inner_list": [ITEM, ...], "parameters": PARAMETERS}`. Parameters are an array of
`{"key": TEXT, "value": BARE}`, in order. A `list` value is an array of members, each an Item or an
Inner List; a `dictionary` value is an array of `{"key": TEXT, "value": MEMBER}`, in order; an
`item` value is an Item. An Integer and a Date are strings because a value that writes refuses an
Integer beyond 15 digits, and the contract holds no integer beyond 2^53 - 1.

An ordered map holds a key once. A key given again in the text keeps its first place and takes the
later value: `a=1, b=2, a=3` is `[a: 3, b: 2]`. Section 4.2.2: "If dictionary already contains a
key this_key (comparing character for character), overwrite its value with member." Parameters are
read the same way (section 4.2.3.2). A port compares the order too.

A value read always holds a Decimal of at most three places. A value written may hold more, and is
written rounded (section 4.1.5): "If input_decimal has more than three significant digits to the
right of the decimal point, round it to three decimal places, rounding the final digit to the
nearest value, or to the even value if it is equidistant." Each `value` case is made by a port as
its own value; a port whose Decimal is rounded when it is made writes the same text.

## The reasons

A refusal of a text carries a reason and an index, and nothing of the input. RFC 9651 states
neither: these are the library's. A reason names the type whose step refused, so that a log that
holds no text still says what was wrong. The index follows the family's rule
(`docs/project-model.md` of ltr8-io-standards, Where a refusal points): the first character the
grammar does not admit, or the end of the text where more was wanted; a bound on a run is refused at
the first character past it; and a fault of a whole part, of no one character, at the part's
start. The steps are section 4.2's, from the left, and the first step that fails gives the
refusal.

| Reason | Where section 4.2 fails | Index |
| ------ | ----------------------- | ----- |
| `NOT_ASCII` | step 1: a character beyond U+007F, anywhere | that character, before every other reason |
| `TRAILING_TEXT` | step 7: text left after an Item and its spaces | the first character left |
| `SEPARATOR` | 4.2.1 and 4.2.2: neither a comma nor the end after a member and its OWS | that character |
| `TRAILING_COMMA` | 4.2.1 and 4.2.2: the end after a comma and its OWS | the end |
| `KEY` | 4.2.3.3: no `lcalpha` or `*` where a key begins | that character, or the end |
| `BARE_ITEM` | 4.2.3.1: no first character of a bare item, or the end | that character, or the end |
| `INNER_LIST_SEPARATOR` | 4.2.1.2: neither SP nor `)` after an Item of an Inner List | that character |
| `INNER_LIST_UNCLOSED` | 4.2.1.2: the end within an Inner List | the end |
| `NUMBER_DIGIT` | 4.2.4: no digit after the sign, or at the start; a Date too | that character, or the end |
| `INTEGER_DIGITS` | 4.2.4: a 16th digit before any point; a Date's too | the 16th digit |
| `DECIMAL_INTEGER_DIGITS` | 4.2.4: a point after more than 12 digits | the point |
| `DECIMAL_FRACTION_DIGITS` | 4.2.4: a fourth digit after the point | the fourth digit |
| `DECIMAL_NO_FRACTION` | 4.2.4: a point and no digit after it | the character after the point, or the end |
| `STRING_CHARACTER` | 4.2.5: a character outside `%x20-7E` | that character |
| `STRING_ESCAPE` | 4.2.5: a backslash before anything but `"` or `\`, or at the end | the character after the backslash, or the end (a choice, below) |
| `STRING_UNCLOSED` | 4.2.5: the end before the closing `"` | the end |
| `BYTE_SEQUENCE_UNCLOSED` | 4.2.7: no `:` after the opening one | the end |
| `BYTE_SEQUENCE_CHARACTER` | 4.2.7: a character outside the base64 alphabet and `=` | that character |
| `BYTE_SEQUENCE_LENGTH` | 4.2.7, as ltr8-bytes reads it: a content of 4n+1 characters not ending in `=`, judged over the whole content before `BYTE_SEQUENCE_PADDING`, so that `:=TWFu:` is `BYTE_SEQUENCE_LENGTH` | the content's first character (a choice, below) |
| `BYTE_SEQUENCE_PADDING` | 4.2.7, as ltr8-bytes reads it: a `=` where none may stand, or a character after complete padding | that character |
| `BOOLEAN_VALUE` | 4.2.8: neither `0` nor `1` after `?` | that character, or the end |
| `DATE_DECIMAL` | 4.2.9: a point after a Date's digits | the point (a choice, below) |
| `DISPLAY_STRING_QUOTE` | 4.2.10: no `"` after `%` | that character, or the end |
| `DISPLAY_STRING_CHARACTER` | 4.2.10: a character outside `%x20-7E` | that character |
| `DISPLAY_STRING_ESCAPE` | 4.2.10: a `%` not followed by two lower-case hexadecimal digits | the first of the two that is not one, or the end (two choices, below) |
| `DISPLAY_STRING_UTF8` | 4.2.10: octets that are no UTF-8, judged at the closing `"` | the `%` or the character of the first octet of the first ill-formed sequence |
| `DISPLAY_STRING_UNCLOSED` | 4.2.10: the end before the closing `"` | the end |

A Byte Sequence is judged in three steps: first whether a `:` closes it, then its alphabet over the
whole content, then its base64 as ltr8-bytes reads it under `allow_missing_padding`. Bits after
the last octet are not judged, and padding may be absent, as section 4.2.7 advises ("parsers
SHOULD NOT fail when "=" padding is not present"), but a `=` after complete padding is refused.

UTF-8 is judged by the Unicode Standard's Table 3-7 (section 3.9), as ltr8-unicode-units judges it,
and a Display String's refusal points at the first octet of the first sequence that table refuses:
the same octet as Python's `UnicodeDecodeError.start`.

A writer's refusal carries a reason, and no index: it holds nothing of the value. Its reasons are
held to the verdict alone, by the contract, and each is a capability.

| Reason | What section 4.1 refuses |
| ------ | ------------------------ |
| `KEY` | a key that is not `lcalpha` or `*` followed by `lcalpha`, digits, `_`, `-`, `.` and `*` (4.1.1.3) |
| `INTEGER_RANGE` | an Integer beyond 999,999,999,999,999 either way (4.1.4) |
| `DECIMAL_RANGE` | a Decimal with more than 12 digits before the point, once rounded to three places (4.1.5) |
| `STRING_CHARACTER` | a String with a character outside `%x20-7E` (4.1.6) |
| `TOKEN` | a Token that is empty, or does not begin with a letter or `*`, or holds a character outside `tchar`, `:` and `/` (4.1.7) |
| `DATE_RANGE` | a Date beyond 999,999,999,999,999 seconds either way (4.1.10) |
| `DISPLAY_STRING_SCALAR` | a Display String holding a lone surrogate, which has no UTF-8 (4.1.11) |

A writer refuses the first fault section 4.1 meets: of a Dictionary member, its key, then its
value, then its parameters; of each parameter, its key and then its value.

## The imports

Where a part is read by another ltr8 library, the case states this library's reason and index as
the map from that library's refusal gives them. For each import, this section names every setting
the library gives it, the range of the text handed to it, and its length. A port in any language
hands the same range under the same settings. `../tools/imports.py` reads each part so, maps the
refusal, and stops the writer where that differs from section 4.2 read step by step, or where the
import refuses for something no row of the map names: the map is held, case by case.

**ltr8-number** (ltr8-io/ltr8-number#71 and #72), for an Integer or a Decimal.

- The settings: `allow_leading_zeros` set, `refuse_exponent` set, `max_integer_digits` 15,
  `max_decimal_integer_digits` 12 and `max_fraction_digits` 3. No other is set.
- The call: `scan`, handed the text from the bare item's first character, the `-` or a digit, to
  the text's end, as a range of the whole text, so that its end and its index count from the
  text's start. `scan` holds no length. Where it ends, the value is read by its `int64` read, or by
  its `decimal` read where the range holds a point, of the range from the bare item's start to the
  scan's end, under the same settings. Those reads hold `max_length`, 128 unless set; the bounds
  admit no range of more than 17 characters, so it is left unset.
- A long run: a scan refuses at the first character past a bound, whatever follows it. A run of
  600 digits is `INTEGER_DIGITS` at its sixteenth digit, and a fraction of 600 digits
  `DECIMAL_FRACTION_DIGITS` at its fourth (`imports.long-*`).

A refusal of `scan` is `CHARACTER` or `END` at an index `i` of the text. The rows are read in
order, and the first that holds gives the reason: `1..4` holds the second row and the third, and
is `DECIMAL_NO_FRACTION`.

| Row | ltr8-number refuses | And | This library's reason, at `i` |
| --- | ------------------- | --- | ----------------------------- |
| 1 | `END` or `CHARACTER` | `text[i-1]` is `-` | `NUMBER_DIGIT` |
| 2 | `END` or `CHARACTER` | `text[i-1]` is `.` | `DECIMAL_NO_FRACTION` |
| 3 | `CHARACTER` | `text[i]` is `.` | `DECIMAL_INTEGER_DIGITS` |
| 4 | `CHARACTER` | `text[i]` is a digit and `text[i-4]` is `.` | `DECIMAL_FRACTION_DIGITS` |
| 5 | `CHARACTER` | `text[i]` is a digit | `INTEGER_DIGITS` |

No other refusal of `scan` is met: a bare item begins with `-` or a digit, and the settings read
no exponent.

**ltr8-datetime** (ltr8-io/ltr8-datetime#58, and its pull request 60 for `max_digits`), for a
Date, by its format `epoch-seconds`.

- The settings, RFC 9651's as that hub's README names them: `allow_leading_zeros` set,
  `max_digits` 15, `min` -999999999999999 and `max` 999999999999999. Without
  `allow_leading_zeros`, `@007` is refused `DIGIT` at 1, which the map turns into
  `INTEGER_DIGITS`, where this library reads `@7`; with the default range, `@253402300800` is
  refused for `max`, where this library reads it.
- The range: after the `@`, the `-` if there is one, and the digits after it, but no more of them
  than the first sixteen. The reader refuses the sixteenth digit whatever follows it, so the
  digits after it decide nothing. The library sets the reader's `max_length` to 17, the longest
  range it hands.
- A long run: the reader's own `max_length`, 64 unless set and 512 at most, refuses a longer text
  for `max_length`, with no index and no row of the map. Handed no more than sixteen digits, the
  reader never meets it: `@` and 600 zeros is `INTEGER_DIGITS` at the sixteenth digit, 16
  (`imports.long-date.*`, at 64, 65, 128, 129, 512, 513 and 600 digits, signed and not, of zeros
  and not).

Its refusal `DIGIT` at `i` is `INTEGER_DIGITS` where `text[i]` is a digit, past the bound, and
`NUMBER_DIGIT` where it is none, or the range's end: no digit after the `@` or the `-`. A point
after the run is this library's `DATE_DECIMAL`. No other refusal is met: the range never passes
17, and fifteen digits never pass `min` or `max`.

**ltr8-bytes** (ltr8-io/ltr8-bytes#55), for a Byte Sequence.

- The settings: the encoding `base64`, of RFC 4648 section 4, and `allow_missing_padding` set.
  `max_length`, `min_length` and `length` are left unset.
- The range: the content between the colons, after this library has found the closing `:` and
  judged the alphabet. Its index counts from the content's start, and this library adds the
  content's place in the text.
- Its length: `max_length` counts octets, 16 MiB unless set. RFC 9651's least Byte Sequence,
  16,384 octets, is 21,850 characters written, and the longest text this library reads, 262,144
  characters, holds at most 196,606 octets: neither reaches it
  (`choice-length-limit.byte-sequence.*`).

Its `LENGTH`, with no index, is `BYTE_SEQUENCE_LENGTH` at the content's first character; `PADDING`
and `TRAILING` at `i` are `BYTE_SEQUENCE_PADDING` at `i` counted from the text's start. Its
`CHARACTER` is never met, since this library judges the alphabet first, nor is `max_length`.

The `imports` family holds the texts of those issues' tables as fields, and the long runs.
ltr8-io/ltr8-bytes#55 is not ruled in its points: the rows of The choices that rest on one name
it.

A Decimal written is held to ltr8-number's writer of an exact decimal to places, with
`max_fraction_digits` 3, `min_fraction_digits` 1, `rounding` `half_even` and
`max_integer_digits` 12 (ltr8-io/ltr8-number#72): its refusal for `max_integer_digits` is
`DECIMAL_RANGE`.

## The options

| Option | Of | What it holds |
| ------ | -- | ------------- |
| `max_length` | every format | the most code points the text may hold: 32,768 where a case sets none, at least 1, at most 262,144 |
| `min_length` | every format | the fewest code points the text may hold: 0 where a case sets none, at most `max_length` |

Each is a constraint on the text's length, judged before the text is read, with no index. A
length counts code points, and of `octets`, each well-formed character one and each maximal subpart
of an ill-formed sequence one. Options outside those bounds build no parser.

The default is 32,768 code points, the power of two above the longest field RFC 9651's least
sizes ask alone: a Byte Sequence of 16,384 octets, 21,850 characters written. The ceiling is eight
times it, by the family's rule. RFC 9651's least sizes are these, each in the `minimums` family at
the least and one past, and each read under the default:

| What | RFC 9651 |
| ---- | -------- |
| A List | "Parsers MUST support Lists containing at least 1024 members." (3.1) |
| An Inner List | "Parsers MUST support Inner Lists containing at least 256 members." (3.1.1) |
| Parameters | "Parsers MUST support at least 256 parameters on an Item or Inner List, and support parameter keys with at least 64 characters." (3.1.2) |
| A Dictionary | "Parsers MUST support Dictionaries containing at least 1024 key/value pairs and keys with at least 64 characters." (3.2) |
| A String | "Parsers MUST support Strings (after any decoding) with at least 1024 characters." (3.3.3) |
| A Token | "Parsers MUST support Tokens with at least 512 characters." (3.3.4) |
| A Byte Sequence | "Parsers MUST support Byte Sequences with at least 16384 octets after decoding." (3.3.5) |
| A Date | "Parsers MUST support Dates whose values include all days in years 1 to 9999 (i.e., -62,135,596,800 to 253,402,214,400 delta seconds from 1970-01-01T00:00:00Z)." (3.3.7) |

**The default length: the facts.** RFC 9651 section 3.2: "Parsers MUST support Dictionaries
containing at least 1024 key/value pairs and keys with at least 64 characters." Its Appendix B:
"Implementations are allowed to limit the size of different structures, subject to the minimums
defined for each type." Its section 6: "Most HTTP implementations limit the sizes of individual
fields as well as the overall header or trailer section size to mitigate such attacks." It sets no
least size of a whole field. Read together, the least such Dictionary, 1,024 members each of a key
of 64 characters, is 66,559 characters with `,` between its members and its values Boolean true,
67,582 as section 4.1 writes it with `, `, and 69,630 with each value `1`. The default of 32,768
refuses all three for `max_length`, and the ceiling of 262,144 reads them
(`choice-length-limit.least-dictionary.*`). Read apart, every least size fits under 32,768, the
longest a Byte Sequence at 21,850 characters. Which reading RFC 9651 asks, the sizes together or
apart, is not settled here: the default stands as proposed, and the owner decides (The choices,
`default-length`). No structure is bounded but by the text's length (a choice, below).

**A 0, and a figure below it.** Proposed, as ltr8-datetime's README states it: a 0 is a figure a
caller sets, and no option left out. A `max_length` of 0 makes no parser, and a `min_length` of 0
is the reading with none set. A port whose options are fields with a zero value tells the two
apart, as with a pointer in Go. ltr8-number allows its Go another answer instead, a `max_length` of
0 read as one not set, by an entry of its `docs/differences.md`; this hub has no such entry. A port
whose type for an option cannot hold a figure a case states, as an unsigned integer cannot hold
-1, cannot be given it, and that is its refusal: its reader passes those cases, as cases run and
not skipped, and asserts their number. Two cases state a figure below 0,
`choice-length-limit.options.2` and `choice-length-limit.options.4`, and one a `max_length` of 0,
`choice-length-limit.options.1`.

## The limits

No refusal of this library is a limit.

| `max_length` of | Default | Ceiling |
| --------------- | ------- | ------- |
| `list`, `dictionary`, `item` | 32,768 | 262,144 |

## The capabilities

No capability is this hub's own. The suite marks these:

| Capability | Cases | A port lacks it that |
| ---------- | ----: | -------------------- |
| `octets` | 48 | reads no octets |
| `lone_surrogates` | 163 | holds no lone surrogate in a string |
| `KEY` | 422 | cannot make a value its writer refuses for `KEY` |
| `INTEGER_RANGE` | 23 | cannot make a value its writer refuses for `INTEGER_RANGE` |
| `DECIMAL_RANGE` | 37 | cannot make a value its writer refuses for `DECIMAL_RANGE` |
| `STRING_CHARACTER` | 75 | cannot make a value its writer refuses for `STRING_CHARACTER` |
| `TOKEN` | 176 | cannot make a value its writer refuses for `TOKEN` |
| `DATE_RANGE` | 16 | cannot make a value its writer refuses for `DATE_RANGE` |
| `DISPLAY_STRING_SCALAR` | 20 | cannot make a value its writer refuses for `DISPLAY_STRING_SCALAR` |

## The working group's tests

The HTTP working group's tests (https://github.com/httpwg/structured-field-tests) are carried byte
for byte in `../structured-field-tests/`, at the commit its `SOURCES.txt` names, with their
licence; `../tools/check.py` holds each file to its digest. Each test is one case, in a family
named `httpwg-` and the file's name, its id the family, the test's place in the file from 1, and
its name in lower case with each run of other characters a `-`. A test that must fail is given this
library's reason and index. A test that can fail is answered as a choice below decides it. A test
of serialisation is a `value` case. An id's name is cut at 60 characters; the file and the place
in it name the test, whose full name is in the carried file. The case format has no key for it, so
the case holds the name only as its id does. A test whose value is read is held to its `expected`
value and its `canonical` text, or to its own text where it states none.

A test's `expected` is converted as its README describes: a JSON number with a point or an
exponent is a Decimal of its digits as written, and one without an Integer; a `binary` is base32,
stated here in base16.

| File | Tests | Must fail | Can fail | Family |
| ---- | ----: | --------: | -------: | ------ |
| `binary.json` | 17 | 10 | 4 | [`httpwg-binary`](httpwg-binary.json) |
| `boolean.json` | 12 | 10 | 0 | [`httpwg-boolean`](httpwg-boolean.json) |
| `date.json` | 17 | 7 | 2 | [`httpwg-date`](httpwg-date.json) |
| `dictionary.json` | 26 | 7 | 0 | [`httpwg-dictionary`](httpwg-dictionary.json) |
| `display-string.json` | 27 | 17 | 1 | [`httpwg-display-string`](httpwg-display-string.json) |
| `examples.json` | 21 | 0 | 0 | [`httpwg-examples`](httpwg-examples.json) |
| `item.json` | 5 | 3 | 0 | [`httpwg-item`](httpwg-item.json) |
| `key-generated.json` | 640 | 474 | 0 | [`httpwg-key-generated`](httpwg-key-generated.json) |
| `large-generated.json` | 11 | 0 | 0 | [`httpwg-large-generated`](httpwg-large-generated.json) |
| `list.json` | 11 | 3 | 0 | [`httpwg-list`](httpwg-list.json) |
| `listlist.json` | 12 | 7 | 0 | [`httpwg-listlist`](httpwg-listlist.json) |
| `number-generated.json` | 193 | 4 | 0 | [`httpwg-number-generated`](httpwg-number-generated.json) |
| `number.json` | 44 | 23 | 0 | [`httpwg-number`](httpwg-number.json) |
| `param-dict.json` | 15 | 6 | 0 | [`httpwg-param-dict`](httpwg-param-dict.json) |
| `param-list.json` | 21 | 11 | 0 | [`httpwg-param-list`](httpwg-param-list.json) |
| `param-listlist.json` | 3 | 0 | 0 | [`httpwg-param-listlist`](httpwg-param-listlist.json) |
| `string-generated.json` | 256 | 161 | 0 | [`httpwg-string-generated`](httpwg-string-generated.json) |
| `string.json` | 14 | 8 | 1 | [`httpwg-string`](httpwg-string.json) |
| `token-generated.json` | 256 | 122 | 0 | [`httpwg-token-generated`](httpwg-token-generated.json) |
| `token.json` | 6 | 0 | 0 | [`httpwg-token`](httpwg-token.json) |
| `serialisation-tests/key-generated.json` | 380 | 380 | 0 | [`httpwg-serialisation-key-generated`](httpwg-serialisation-key-generated.json) |
| `serialisation-tests/number.json` | 17 | 5 | 0 | [`httpwg-serialisation-number`](httpwg-serialisation-number.json) |
| `serialisation-tests/string-generated.json` | 33 | 33 | 0 | [`httpwg-serialisation-string-generated`](httpwg-serialisation-string-generated.json) |
| `serialisation-tests/token-generated.json` | 125 | 125 | 0 | [`httpwg-serialisation-token-generated`](httpwg-serialisation-token-generated.json) |
| All | 2,162 | 1,416 | 8 | |

## The choices

Each choice is a reading neither RFC 9651, the family's rules nor a ruling settles. The cases that
rest on it are those whose answer changes when it is made the other way, which `../tools/steps.py`
reads too; `../tools/check.py` holds each row to them.

| Choice | The library | The other way | Cases |
| ------ | ----------- | ------------- | ----- |
| `escape-at-following` | An escape refused points at the character after its `\` or `%`, the first the grammar does not admit, or at the end | At the `\` or the `%`, as ltr8-http's `QUOTED_PAIR` points at its backslash | 473 cases: `httpwg-display-string.3.non-ascii-display-string-uppercase-escaping` `httpwg-display-string.18.bad-display-string-escaping` `httpwg-display-string.21.bad-display-string-utf-8-invalid-hex` `httpwg-display-string.26.truncated-display-string-escape-zero-digits` `httpwg-string-generated.93.0x5c-in-string` `httpwg-string-generated.129.escaped-0x00-in-string` `httpwg-string-generated.130.escaped-0x01-in-string` `httpwg-string-generated.131.escaped-0x02-in-string` `httpwg-string-generated.132.escaped-0x03-in-string` `httpwg-string-generated.133.escaped-0x04-in-string` `httpwg-string-generated.134.escaped-0x05-in-string` `httpwg-string-generated.135.escaped-0x06-in-string` `httpwg-string-generated.136.escaped-0x07-in-string` `httpwg-string-generated.137.escaped-0x08-in-string` `httpwg-string-generated.138.escaped-0x09-in-string` `httpwg-string-generated.139.escaped-0x0a-in-string` `httpwg-string-generated.140.escaped-0x0b-in-string` `httpwg-string-generated.141.escaped-0x0c-in-string` `httpwg-string-generated.142.escaped-0x0d-in-string` `httpwg-string-generated.143.escaped-0x0e-in-string` `httpwg-string-generated.144.escaped-0x0f-in-string` `httpwg-string-generated.145.escaped-0x10-in-string` `httpwg-string-generated.146.escaped-0x11-in-string` `httpwg-string-generated.147.escaped-0x12-in-string` `httpwg-string-generated.148.escaped-0x13-in-string` `httpwg-string-generated.149.escaped-0x14-in-string` `httpwg-string-generated.150.escaped-0x15-in-string` `httpwg-string-generated.151.escaped-0x16-in-string` `httpwg-string-generated.152.escaped-0x17-in-string` `httpwg-string-generated.153.escaped-0x18-in-string` `httpwg-string-generated.154.escaped-0x19-in-string` `httpwg-string-generated.155.escaped-0x1a-in-string` `httpwg-string-generated.156.escaped-0x1b-in-string` `httpwg-string-generated.157.escaped-0x1c-in-string` `httpwg-string-generated.158.escaped-0x1d-in-string` `httpwg-string-generated.159.escaped-0x1e-in-string` `httpwg-string-generated.160.escaped-0x1f-in-string` `httpwg-string-generated.161.escaped-0x20-in-string` `httpwg-string-generated.162.escaped-0x21-in-string` `httpwg-string-generated.164.escaped-0x23-in-string` `httpwg-string-generated.165.escaped-0x24-in-string` `httpwg-string-generated.166.escaped-0x25-in-string` `httpwg-string-generated.167.escaped-0x26-in-string` `httpwg-string-generated.168.escaped-0x27-in-string` `httpwg-string-generated.169.escaped-0x28-in-string` `httpwg-string-generated.170.escaped-0x29-in-string` `httpwg-string-generated.171.escaped-0x2a-in-string` `httpwg-string-generated.172.escaped-0x2b-in-string` `httpwg-string-generated.173.escaped-0x2c-in-string` `httpwg-string-generated.174.escaped-0x2d-in-string` `httpwg-string-generated.175.escaped-0x2e-in-string` `httpwg-string-generated.176.escaped-0x2f-in-string` `httpwg-string-generated.177.escaped-0x30-in-string` `httpwg-string-generated.178.escaped-0x31-in-string` `httpwg-string-generated.179.escaped-0x32-in-string` `httpwg-string-generated.180.escaped-0x33-in-string` `httpwg-string-generated.181.escaped-0x34-in-string` `httpwg-string-generated.182.escaped-0x35-in-string` `httpwg-string-generated.183.escaped-0x36-in-string` `httpwg-string-generated.184.escaped-0x37-in-string` `httpwg-string-generated.185.escaped-0x38-in-string` `httpwg-string-generated.186.escaped-0x39-in-string` `httpwg-string-generated.187.escaped-0x3a-in-string` `httpwg-string-generated.188.escaped-0x3b-in-string` `httpwg-string-generated.189.escaped-0x3c-in-string` `httpwg-string-generated.190.escaped-0x3d-in-string` `httpwg-string-generated.191.escaped-0x3e-in-string` `httpwg-string-generated.192.escaped-0x3f-in-string` `httpwg-string-generated.193.escaped-0x40-in-string` `httpwg-string-generated.194.escaped-0x41-in-string` `httpwg-string-generated.195.escaped-0x42-in-string` `httpwg-string-generated.196.escaped-0x43-in-string` `httpwg-string-generated.197.escaped-0x44-in-string` `httpwg-string-generated.198.escaped-0x45-in-string` `httpwg-string-generated.199.escaped-0x46-in-string` `httpwg-string-generated.200.escaped-0x47-in-string` `httpwg-string-generated.201.escaped-0x48-in-string` `httpwg-string-generated.202.escaped-0x49-in-string` `httpwg-string-generated.203.escaped-0x4a-in-string` `httpwg-string-generated.204.escaped-0x4b-in-string` `httpwg-string-generated.205.escaped-0x4c-in-string` `httpwg-string-generated.206.escaped-0x4d-in-string` `httpwg-string-generated.207.escaped-0x4e-in-string` `httpwg-string-generated.208.escaped-0x4f-in-string` `httpwg-string-generated.209.escaped-0x50-in-string` `httpwg-string-generated.210.escaped-0x51-in-string` `httpwg-string-generated.211.escaped-0x52-in-string` `httpwg-string-generated.212.escaped-0x53-in-string` `httpwg-string-generated.213.escaped-0x54-in-string` `httpwg-string-generated.214.escaped-0x55-in-string` `httpwg-string-generated.215.escaped-0x56-in-string` `httpwg-string-generated.216.escaped-0x57-in-string` `httpwg-string-generated.217.escaped-0x58-in-string` `httpwg-string-generated.218.escaped-0x59-in-string` `httpwg-string-generated.219.escaped-0x5a-in-string` `httpwg-string-generated.220.escaped-0x5b-in-string` `httpwg-string-generated.222.escaped-0x5d-in-string` `httpwg-string-generated.223.escaped-0x5e-in-string` `httpwg-string-generated.224.escaped-0x5f-in-string` `httpwg-string-generated.225.escaped-0x60-in-string` `httpwg-string-generated.226.escaped-0x61-in-string` `httpwg-string-generated.227.escaped-0x62-in-string` `httpwg-string-generated.228.escaped-0x63-in-string` `httpwg-string-generated.229.escaped-0x64-in-string` `httpwg-string-generated.230.escaped-0x65-in-string` `httpwg-string-generated.231.escaped-0x66-in-string` `httpwg-string-generated.232.escaped-0x67-in-string` `httpwg-string-generated.233.escaped-0x68-in-string` `httpwg-string-generated.234.escaped-0x69-in-string` `httpwg-string-generated.235.escaped-0x6a-in-string` `httpwg-string-generated.236.escaped-0x6b-in-string` `httpwg-string-generated.237.escaped-0x6c-in-string` `httpwg-string-generated.238.escaped-0x6d-in-string` `httpwg-string-generated.239.escaped-0x6e-in-string` `httpwg-string-generated.240.escaped-0x6f-in-string` `httpwg-string-generated.241.escaped-0x70-in-string` `httpwg-string-generated.242.escaped-0x71-in-string` `httpwg-string-generated.243.escaped-0x72-in-string` `httpwg-string-generated.244.escaped-0x73-in-string` `httpwg-string-generated.245.escaped-0x74-in-string` `httpwg-string-generated.246.escaped-0x75-in-string` `httpwg-string-generated.247.escaped-0x76-in-string` `httpwg-string-generated.248.escaped-0x77-in-string` `httpwg-string-generated.249.escaped-0x78-in-string` `httpwg-string-generated.250.escaped-0x79-in-string` `httpwg-string-generated.251.escaped-0x7a-in-string` `httpwg-string-generated.252.escaped-0x7b-in-string` `httpwg-string-generated.253.escaped-0x7c-in-string` `httpwg-string-generated.254.escaped-0x7d-in-string` `httpwg-string-generated.255.escaped-0x7e-in-string` `httpwg-string-generated.256.escaped-0x7f-in-string` `httpwg-string.11.bad-string-quoting` `httpwg-string.13.abruptly-ending-string-quote` `strings.inside.item.93` `strings.inside.list.93` `strings.escaped.item.1` `strings.escaped.item.2` `strings.escaped.item.3` `strings.escaped.item.4` `strings.escaped.item.5` `strings.escaped.item.6` `strings.escaped.item.7` `strings.escaped.item.8` `strings.escaped.item.9` `strings.escaped.item.10` `strings.escaped.item.11` `strings.escaped.item.12` `strings.escaped.item.13` `strings.escaped.item.14` `strings.escaped.item.15` `strings.escaped.item.16` `strings.escaped.item.17` `strings.escaped.item.18` `strings.escaped.item.19` `strings.escaped.item.20` `strings.escaped.item.21` `strings.escaped.item.22` `strings.escaped.item.23` `strings.escaped.item.24` `strings.escaped.item.25` `strings.escaped.item.26` `strings.escaped.item.27` `strings.escaped.item.28` `strings.escaped.item.29` `strings.escaped.item.30` `strings.escaped.item.31` `strings.escaped.item.32` `strings.escaped.item.33` `strings.escaped.item.34` `strings.escaped.item.36` `strings.escaped.item.37` `strings.escaped.item.38` `strings.escaped.item.39` `strings.escaped.item.40` `strings.escaped.item.41` `strings.escaped.item.42` `strings.escaped.item.43` `strings.escaped.item.44` `strings.escaped.item.45` `strings.escaped.item.46` `strings.escaped.item.47` `strings.escaped.item.48` `strings.escaped.item.49` `strings.escaped.item.50` `strings.escaped.item.51` `strings.escaped.item.52` `strings.escaped.item.53` `strings.escaped.item.54` `strings.escaped.item.55` `strings.escaped.item.56` `strings.escaped.item.57` `strings.escaped.item.58` `strings.escaped.item.59` `strings.escaped.item.60` `strings.escaped.item.61` `strings.escaped.item.62` `strings.escaped.item.63` `strings.escaped.item.64` `strings.escaped.item.65` `strings.escaped.item.66` `strings.escaped.item.67` `strings.escaped.item.68` `strings.escaped.item.69` `strings.escaped.item.70` `strings.escaped.item.71` `strings.escaped.item.72` `strings.escaped.item.73` `strings.escaped.item.74` `strings.escaped.item.75` `strings.escaped.item.76` `strings.escaped.item.77` `strings.escaped.item.78` `strings.escaped.item.79` `strings.escaped.item.80` `strings.escaped.item.81` `strings.escaped.item.82` `strings.escaped.item.83` `strings.escaped.item.84` `strings.escaped.item.85` `strings.escaped.item.86` `strings.escaped.item.87` `strings.escaped.item.88` `strings.escaped.item.89` `strings.escaped.item.90` `strings.escaped.item.91` `strings.escaped.item.92` `strings.escaped.item.94` `strings.escaped.item.95` `strings.escaped.item.96` `strings.escaped.item.97` `strings.escaped.item.98` `strings.escaped.item.99` `strings.escaped.item.100` `strings.escaped.item.101` `strings.escaped.item.102` `strings.escaped.item.103` `strings.escaped.item.104` `strings.escaped.item.105` `strings.escaped.item.106` `strings.escaped.item.107` `strings.escaped.item.108` `strings.escaped.item.109` `strings.escaped.item.110` `strings.escaped.item.111` `strings.escaped.item.112` `strings.escaped.item.113` `strings.escaped.item.114` `strings.escaped.item.115` `strings.escaped.item.116` `strings.escaped.item.117` `strings.escaped.item.118` `strings.escaped.item.119` `strings.escaped.item.120` `strings.escaped.item.121` `strings.escaped.item.122` `strings.escaped.item.123` `strings.escaped.item.124` `strings.escaped.item.125` `strings.escaped.item.126` `strings.escaped.item.127` `strings.escaped.item.128` `strings.escaped.list.1` `strings.escaped.list.2` `strings.escaped.list.3` `strings.escaped.list.4` `strings.escaped.list.5` `strings.escaped.list.6` `strings.escaped.list.7` `strings.escaped.list.8` `strings.escaped.list.9` `strings.escaped.list.10` `strings.escaped.list.11` `strings.escaped.list.12` `strings.escaped.list.13` `strings.escaped.list.14` `strings.escaped.list.15` `strings.escaped.list.16` `strings.escaped.list.17` `strings.escaped.list.18` `strings.escaped.list.19` `strings.escaped.list.20` `strings.escaped.list.21` `strings.escaped.list.22` `strings.escaped.list.23` `strings.escaped.list.24` `strings.escaped.list.25` `strings.escaped.list.26` `strings.escaped.list.27` `strings.escaped.list.28` `strings.escaped.list.29` `strings.escaped.list.30` `strings.escaped.list.31` `strings.escaped.list.32` `strings.escaped.list.33` `strings.escaped.list.34` `strings.escaped.list.36` `strings.escaped.list.37` `strings.escaped.list.38` `strings.escaped.list.39` `strings.escaped.list.40` `strings.escaped.list.41` `strings.escaped.list.42` `strings.escaped.list.43` `strings.escaped.list.44` `strings.escaped.list.45` `strings.escaped.list.46` `strings.escaped.list.47` `strings.escaped.list.48` `strings.escaped.list.49` `strings.escaped.list.50` `strings.escaped.list.51` `strings.escaped.list.52` `strings.escaped.list.53` `strings.escaped.list.54` `strings.escaped.list.55` `strings.escaped.list.56` `strings.escaped.list.57` `strings.escaped.list.58` `strings.escaped.list.59` `strings.escaped.list.60` `strings.escaped.list.61` `strings.escaped.list.62` `strings.escaped.list.63` `strings.escaped.list.64` `strings.escaped.list.65` `strings.escaped.list.66` `strings.escaped.list.67` `strings.escaped.list.68` `strings.escaped.list.69` `strings.escaped.list.70` `strings.escaped.list.71` `strings.escaped.list.72` `strings.escaped.list.73` `strings.escaped.list.74` `strings.escaped.list.75` `strings.escaped.list.76` `strings.escaped.list.77` `strings.escaped.list.78` `strings.escaped.list.79` `strings.escaped.list.80` `strings.escaped.list.81` `strings.escaped.list.82` `strings.escaped.list.83` `strings.escaped.list.84` `strings.escaped.list.85` `strings.escaped.list.86` `strings.escaped.list.87` `strings.escaped.list.88` `strings.escaped.list.89` `strings.escaped.list.90` `strings.escaped.list.91` `strings.escaped.list.92` `strings.escaped.list.94` `strings.escaped.list.95` `strings.escaped.list.96` `strings.escaped.list.97` `strings.escaped.list.98` `strings.escaped.list.99` `strings.escaped.list.100` `strings.escaped.list.101` `strings.escaped.list.102` `strings.escaped.list.103` `strings.escaped.list.104` `strings.escaped.list.105` `strings.escaped.list.106` `strings.escaped.list.107` `strings.escaped.list.108` `strings.escaped.list.109` `strings.escaped.list.110` `strings.escaped.list.111` `strings.escaped.list.112` `strings.escaped.list.113` `strings.escaped.list.114` `strings.escaped.list.115` `strings.escaped.list.116` `strings.escaped.list.117` `strings.escaped.list.118` `strings.escaped.list.119` `strings.escaped.list.120` `strings.escaped.list.121` `strings.escaped.list.122` `strings.escaped.list.123` `strings.escaped.list.124` `strings.escaped.list.125` `strings.escaped.list.126` `strings.escaped.list.127` `strings.escaped.list.128` `strings.forms.item.3` `strings.forms.item.8` `strings.forms.item.14` `strings.forms.list.3` `strings.forms.list.8` `strings.forms.list.14` `display-strings.hexadecimal.1` `display-strings.hexadecimal.2` `display-strings.hexadecimal.3` `display-strings.hexadecimal.4` `display-strings.hexadecimal.5` `display-strings.hexadecimal.6` `display-strings.hexadecimal.7` `display-strings.hexadecimal.8` `display-strings.hexadecimal.9` `display-strings.hexadecimal.10` `display-strings.hexadecimal.11` `display-strings.hexadecimal.12` `display-strings.hexadecimal.13` `display-strings.hexadecimal.14` `display-strings.hexadecimal.15` `display-strings.hexadecimal.16` `display-strings.hexadecimal.17` `display-strings.hexadecimal.18` `display-strings.unescaped.x25` `display-strings.forms.item.6` `display-strings.forms.item.7` `display-strings.forms.item.8` `display-strings.forms.item.15` `display-strings.forms.item.19` `display-strings.forms.item.20` `display-strings.forms.item.21` `display-strings.forms.list.6` `display-strings.forms.list.7` `display-strings.forms.list.8` `display-strings.forms.list.15` `display-strings.forms.list.19` `display-strings.forms.list.20` `display-strings.forms.list.21` `first-fault.pair.6.1` `first-fault.pair.6.2` `first-fault.pair.6.3` `first-fault.pair.6.4` `first-fault.pair.6.5` `first-fault.pair.6.7` `first-fault.pair.6.8` `first-fault.pair.6.9` `first-fault.pair.6.10` `first-fault.pair.6.11` `first-fault.pair.6.12` `first-fault.pair.6.13` `first-fault.pair.6.14` `first-fault.pair.6.15` `first-fault.pair.6.16` `first-fault.pair.6.17` `first-fault.pair.6.18` `first-fault.pair.6.19` `first-fault.pair.6.20` `first-fault.pair.14.1` `first-fault.pair.14.2` `first-fault.pair.14.3` `first-fault.pair.14.4` `first-fault.pair.14.5` `first-fault.pair.14.6` `first-fault.pair.14.7` `first-fault.pair.14.8` `first-fault.pair.14.9` `first-fault.pair.14.10` `first-fault.pair.14.11` `first-fault.pair.14.12` `first-fault.pair.14.13` `first-fault.pair.14.15` `first-fault.pair.14.16` `first-fault.pair.14.17` `first-fault.pair.14.18` `first-fault.pair.14.19` `first-fault.pair.14.20` `first-fault.within.6` `first-fault.within.7` `first-fault.within.9` `first-fault.within.18` `sampled.changed.13` `sampled.changed.28` `sampled.changed.85` `sampled.changed.115` `sampled.changed.144` |
| `escape-character-first` | A Display String's `%` with one character left before the end is refused at that character where it is no lower-case hexadecimal digit, as each of the two is judged in turn: `%"%G` at 3 | Section 4.2.10 in its order: "Let octet_hex be the result of consuming two characters from input_string. If there are not two characters, fail parsing." So the end is refused first, before either is judged: `%"%G` at 4 | 5 cases: `httpwg-display-string.26.truncated-display-string-escape-zero-digits` `display-strings.forms.item.19` `display-strings.forms.item.20` `display-strings.forms.item.21` `first-fault.within.9` |
| `length-at-content-start` | `BYTE_SEQUENCE_LENGTH` points at the content's first character: a fault of the whole content. It rests on ltr8-io/ltr8-bytes#55, point 3, which awaits the owner: `LENGTH` names no index | At the opening `:` | 25 cases: `byte-sequences.padding.item.5` `byte-sequences.padding.item.21` `byte-sequences.padding.item.37` `byte-sequences.padding.list.5` `byte-sequences.padding.list.21` `byte-sequences.padding.list.37` `byte-sequences.misplaced.item.1` `byte-sequences.misplaced.item.2` `byte-sequences.misplaced.item.3` `byte-sequences.misplaced.item.4` `byte-sequences.misplaced.item.8` `byte-sequences.misplaced.item.9` `byte-sequences.misplaced.list.1` `byte-sequences.misplaced.list.2` `byte-sequences.misplaced.list.3` `byte-sequences.misplaced.list.4` `byte-sequences.misplaced.list.8` `byte-sequences.misplaced.list.9` `first-fault.within.3` `imports.base64.4` `imports.base64.5` `sampled.changed.107` `imports.long-base64.65` `imports.long-base64.129` `imports.long-base64.513` |
| `date-point-first` | A Date's digits are read, the 16th refused, and then a point after them is refused as `DATE_DECIMAL`, before any Decimal's bound | Section 4.2.9 in its order: a Decimal read first, so `@1.` is `DECIMAL_NO_FRACTION`, `@1.1234` `DECIMAL_FRACTION_DIGITS` and `@1234567890123.5` `DECIMAL_INTEGER_DIGITS` | 26 cases: `dates.item.17` `dates.item.19` `dates.item.21` `dates.item.22` `dates.item.29` `dates.list.17` `dates.list.19` `dates.list.21` `dates.list.22` `dates.list.29` `dates.inner.17` `dates.inner.19` `dates.inner.21` `dates.inner.22` `dates.inner.29` `dates.parameter.17` `dates.parameter.19` `dates.parameter.21` `dates.parameter.22` `dates.parameter.29` `dates.dictionary.17` `dates.dictionary.19` `dates.dictionary.21` `dates.dictionary.22` `dates.dictionary.29` `first-fault.within.14` |
| `missing-padding-read` | A Byte Sequence without its `=` padding, or with padding short of the quantum, is read (section 4.2.7: "SHOULD NOT fail"). It rests on ltr8-io/ltr8-bytes#55, point 1, the option `allow_missing_padding` and its reading of padding absent or short, which awaits the owner | Refused where the content is no whole number of quanta | 120 cases: `httpwg-binary.3.padding-at-beginning` `httpwg-binary.4.padding-in-middle` `httpwg-binary.5.unpadded` `httpwg-binary.6.partially-padded` `httpwg-binary.7.extra-padding` `byte-sequences.padding.item.2` `byte-sequences.padding.item.3` `byte-sequences.padding.item.4` `byte-sequences.padding.item.6` `byte-sequences.padding.item.7` `byte-sequences.padding.item.9` `byte-sequences.padding.item.10` `byte-sequences.padding.item.12` `byte-sequences.padding.item.13` `byte-sequences.padding.item.15` `byte-sequences.padding.item.16` `byte-sequences.padding.item.18` `byte-sequences.padding.item.19` `byte-sequences.padding.item.20` `byte-sequences.padding.item.22` `byte-sequences.padding.item.23` `byte-sequences.padding.item.25` `byte-sequences.padding.item.26` `byte-sequences.padding.item.28` `byte-sequences.padding.item.29` `byte-sequences.padding.item.31` `byte-sequences.padding.item.32` `byte-sequences.padding.item.34` `byte-sequences.padding.item.35` `byte-sequences.padding.item.36` `byte-sequences.padding.item.38` `byte-sequences.padding.item.39` `byte-sequences.padding.list.2` `byte-sequences.padding.list.3` `byte-sequences.padding.list.4` `byte-sequences.padding.list.6` `byte-sequences.padding.list.7` `byte-sequences.padding.list.9` `byte-sequences.padding.list.10` `byte-sequences.padding.list.12` `byte-sequences.padding.list.13` `byte-sequences.padding.list.15` `byte-sequences.padding.list.16` `byte-sequences.padding.list.18` `byte-sequences.padding.list.19` `byte-sequences.padding.list.20` `byte-sequences.padding.list.22` `byte-sequences.padding.list.23` `byte-sequences.padding.list.25` `byte-sequences.padding.list.26` `byte-sequences.padding.list.28` `byte-sequences.padding.list.29` `byte-sequences.padding.list.31` `byte-sequences.padding.list.32` `byte-sequences.padding.list.34` `byte-sequences.padding.list.35` `byte-sequences.padding.list.36` `byte-sequences.padding.list.38` `byte-sequences.padding.list.39` `byte-sequences.misplaced.item.5` `byte-sequences.misplaced.item.10` `byte-sequences.misplaced.item.11` `byte-sequences.misplaced.item.12` `byte-sequences.misplaced.list.5` `byte-sequences.misplaced.list.10` `byte-sequences.misplaced.list.11` `byte-sequences.misplaced.list.12` `byte-sequences.bits.item.4` `byte-sequences.bits.item.7` `byte-sequences.bits.list.4` `byte-sequences.bits.list.7` `first-fault.pair.9.1` `first-fault.pair.9.2` `first-fault.pair.9.3` `first-fault.pair.9.4` `first-fault.pair.9.5` `first-fault.pair.9.6` `first-fault.pair.9.7` `first-fault.pair.9.8` `first-fault.pair.9.10` `first-fault.pair.9.11` `first-fault.pair.9.12` `first-fault.pair.9.13` `first-fault.pair.9.14` `first-fault.pair.9.15` `first-fault.pair.9.16` `first-fault.pair.9.17` `first-fault.pair.9.18` `first-fault.pair.9.19` `first-fault.pair.9.20` `imports.base64.1` `imports.base64.2` `imports.base64.3` `imports.base64.6` `imports.base64.7` `imports.base64.8` `imports.base64.9` `imports.base64.10` `imports.base64.12` `imports.base64.13` `imports.base64.14` `imports.base64.15` `imports.base64.17` `imports.base64.18` `imports.base64.20` `imports.base64.21` `imports.base64.22` `imports.base64.24` `imports.base64.26` `imports.base64.27` `imports.base64.28` `sampled.changed.34` `sampled.changed.36` `sampled.changed.39` `sampled.changed.58` `sampled.changed.76` `sampled.changed.89` `sampled.changed.95` `sampled.changed.104` `sampled.changed.116` |
| `pad-bits-read` | Bits after a Byte Sequence's last octet are not judged (section 4.2.7: "SHOULD NOT fail"). It rests on ltr8-io/ltr8-bytes#55, point 2, which awaits the owner: under the option, bits beyond the last octet are read as with it off | Refused where they are not zero | 45 cases: `httpwg-binary.6.partially-padded` `httpwg-binary.14.non-zero-pad-bits` `byte-sequences.padding.item.9` `byte-sequences.padding.item.10` `byte-sequences.padding.item.11` `byte-sequences.padding.item.13` `byte-sequences.padding.item.14` `byte-sequences.padding.item.25` `byte-sequences.padding.item.26` `byte-sequences.padding.item.27` `byte-sequences.padding.item.29` `byte-sequences.padding.item.30` `byte-sequences.padding.list.9` `byte-sequences.padding.list.10` `byte-sequences.padding.list.11` `byte-sequences.padding.list.13` `byte-sequences.padding.list.14` `byte-sequences.padding.list.25` `byte-sequences.padding.list.26` `byte-sequences.padding.list.27` `byte-sequences.padding.list.29` `byte-sequences.padding.list.30` `byte-sequences.bits.item.1` `byte-sequences.bits.item.2` `byte-sequences.bits.item.3` `byte-sequences.bits.item.4` `byte-sequences.bits.item.5` `byte-sequences.bits.item.6` `byte-sequences.bits.item.7` `byte-sequences.bits.item.10` `byte-sequences.bits.list.1` `byte-sequences.bits.list.2` `byte-sequences.bits.list.3` `byte-sequences.bits.list.4` `byte-sequences.bits.list.5` `byte-sequences.bits.list.6` `byte-sequences.bits.list.7` `byte-sequences.bits.list.10` `imports.base64.10` `imports.base64.21` `imports.base64.22` `imports.base64.23` `imports.base64.28` `imports.base64.29` `sampled.changed.58` |
| `extra-padding-refused` | A `=` after complete padding is refused as `BYTE_SEQUENCE_PADDING`, as ltr8-bytes refuses it. It rests on ltr8-io/ltr8-bytes#55, point 2, which awaits the owner: under the option, more `=` than complete the quantum stay refused | Read, the extra `=` dropped | 22 cases: `httpwg-binary.7.extra-padding` `byte-sequences.padding.item.12` `byte-sequences.padding.item.15` `byte-sequences.padding.item.16` `byte-sequences.padding.item.28` `byte-sequences.padding.item.31` `byte-sequences.padding.item.32` `byte-sequences.padding.list.12` `byte-sequences.padding.list.15` `byte-sequences.padding.list.16` `byte-sequences.padding.list.28` `byte-sequences.padding.list.31` `byte-sequences.padding.list.32` `imports.base64.7` `imports.base64.8` `imports.base64.20` `imports.base64.26` `imports.base64.27` `sampled.changed.89` `sampled.changed.95` `sampled.changed.104` `sampled.changed.116` |
| `dates-to-fifteen-digits` | A Date is read to 999,999,999,999,999 seconds either way, the range of an Integer, with ltr8-datetime's bound of 15 digits | Refused outside the years 1 to 9999, the least range section 3.3.7 asks | 139 cases: `httpwg-date.9.syntactic-max-date-999-999-999-999-999` `httpwg-date.10.syntactic-min-date-999-999-999-999-999` `dates.item.6` `dates.item.8` `dates.item.32` `dates.item.33` `dates.list.6` `dates.list.8` `dates.list.32` `dates.list.33` `dates.inner.6` `dates.inner.8` `dates.inner.32` `dates.inner.33` `dates.parameter.6` `dates.parameter.8` `dates.parameter.32` `dates.parameter.33` `dates.dictionary.6` `dates.dictionary.8` `dates.dictionary.32` `dates.dictionary.33` `imports.date.5` `imports.date.6` `imports.date.7` `imports.date.8` `imports.date.13` `imports.date.14` `sampled.read.1` `sampled.read.2` `sampled.changed.2` `sampled.read.4` `sampled.changed.4` `sampled.read.8` `sampled.changed.8` `sampled.read.11` `sampled.read.12` `sampled.read.13` `sampled.read.16` `sampled.changed.16` `sampled.read.20` `sampled.read.23` `sampled.read.24` `sampled.read.25` `sampled.changed.25` `sampled.read.26` `sampled.read.28` `sampled.changed.28` `sampled.read.30` `sampled.changed.30` `sampled.read.34` `sampled.changed.34` `sampled.read.37` `sampled.changed.37` `sampled.read.38` `sampled.changed.38` `sampled.read.39` `sampled.changed.39` `sampled.read.40` `sampled.changed.40` `sampled.read.42` `sampled.read.46` `sampled.read.48` `sampled.read.49` `sampled.changed.49` `sampled.read.54` `sampled.read.55` `sampled.changed.55` `sampled.read.56` `sampled.changed.56` `sampled.read.57` `sampled.changed.57` `sampled.read.58` `sampled.changed.58` `sampled.read.60` `sampled.read.61` `sampled.changed.61` `sampled.read.63` `sampled.read.65` `sampled.read.66` `sampled.changed.66` `sampled.read.68` `sampled.read.69` `sampled.read.70` `sampled.changed.70` `sampled.read.76` `sampled.changed.76` `sampled.read.78` `sampled.changed.78` `sampled.read.79` `sampled.changed.79` `sampled.read.82` `sampled.changed.82` `sampled.read.83` `sampled.changed.83` `sampled.read.86` `sampled.changed.86` `sampled.read.88` `sampled.changed.88` `sampled.read.90` `sampled.read.93` `sampled.read.96` `sampled.read.97` `sampled.changed.97` `sampled.read.99` `sampled.changed.99` `sampled.read.100` `sampled.changed.100` `sampled.read.105` `sampled.changed.105` `sampled.read.113` `sampled.changed.113` `sampled.read.114` `sampled.changed.114` `sampled.read.118` `sampled.read.120` `sampled.read.121` `sampled.changed.121` `sampled.read.123` `sampled.changed.123` `sampled.read.126` `sampled.changed.126` `sampled.read.128` `sampled.read.130` `sampled.changed.130` `sampled.read.131` `sampled.read.132` `sampled.changed.132` `sampled.read.133` `sampled.read.136` `sampled.changed.136` `sampled.read.138` `sampled.changed.138` `sampled.read.140` `sampled.read.141` `sampled.changed.141` `sampled.read.142` `sampled.changed.142` `sampled.read.150` |
| `structures-unbounded` | No List, Inner List, Parameters, Dictionary, key, String, Token or Byte Sequence is bounded but by the text's length | Each refused one past RFC 9651's least size | 19 cases: `minimums.list.1025` `minimums.dictionary.1025` `minimums.string.1025` `minimums.inner-list.257` `minimums.parameters.257` `minimums.token.513` `minimums.member-key.65` `minimums.parameter-key.65` `minimums.byte-sequence.16385` `choice-length-limit.default.item.32767` `choice-length-limit.default.item.32768` `choice-length-limit.default.list.32767` `choice-length-limit.default.list.32768` `choice-length-limit.default.dictionary.32767` `choice-length-limit.default.dictionary.32768` `choice-length-limit.set.1024.1023` `choice-length-limit.set.1024.1024` `choice-length-limit.ceiling.262144` `choice-length-limit.byte-sequence.ceiling` |
| `lines-joined` | A field of several lines is read as their join with `, `, whether or not each line parses alone as the field | Section 4.2: "Parsers MAY fail when processing a field value spread across multiple field lines, when one of those lines does not parse as that field." Refused where a line alone does not parse. `httpwg-list.11`, lines `1`, an empty line and `42`, does not move: each line parses alone, the empty one as an empty List, and the join is refused either way | 3 cases: `httpwg-display-string.25.two-lines-display-string` `httpwg-string.14.two-lines-string` `rfc-examples.lines.string` |
| `empty-written` | An empty List or Dictionary is written as the empty text (section 4.1: "do not serialize the field at all") | Refused: the caller leaves the field out | 11 cases: `httpwg-dictionary.2.empty-dictionary` `httpwg-list.2.empty-list` `empty-fields.list.1` `empty-fields.list.2` `empty-fields.list.3` `empty-fields.dictionary.1` `empty-fields.dictionary.2` `empty-fields.dictionary.3` `writes.shape.4` `writes.shape.5` `choice-length-limit.least.0.0` |
| `default-length` | `max_length` is 32,768 where a case sets none. Every least size of RFC 9651 read apart fits, the longest a Byte Sequence at 21,850 characters; the least Dictionary with its least keys read together, 66,559 to 69,630 characters, does not (The options) | 16,384 or 65,536; or a default that reads the least Dictionary with its least keys together. The owner decides | 3 cases: `httpwg-large-generated.10.large-byte-sequence` `minimums.byte-sequence.16384` `minimums.byte-sequence.16385` |

## The families

Every answer is derived twice, and a case is written only where both agree: once by
`../tools/steps.py`, section 4.2 and section 4.1 step by step, with the options and the lengths
judged in `../tools/write_cases.py`; and once by `../tools/machine.py`, a machine of states whose
bare items are regular expressions judged by their parts, its values made by Python's own
conversions, which makes a parser from options and counts a text's length by code of its own: a
text's code points from its UTF-32, and octets' maximal subparts by expressions of Table 3-7. The
working group's tests are a third means where they speak, and the imports' maps a fourth. Texts and
their answers written by hand, `ANCHORS` in `../tools/write_cases.py`, with options and lengths
among them in `OPTION_ANCHORS`, are held before any family is made, so that a fault in both
derivations at once stops the writer; and the classes each family must hold, named apart from the
lists that make it, stop the writer where one is missing.

| Family | Cases | What it asks |
| ------ | ----: | ------------ |
| [`httpwg-binary`](httpwg-binary.json) | 17 | The working group's `binary.json` |
| [`httpwg-boolean`](httpwg-boolean.json) | 12 | The working group's `boolean.json` |
| [`httpwg-date`](httpwg-date.json) | 17 | The working group's `date.json` |
| [`httpwg-dictionary`](httpwg-dictionary.json) | 26 | The working group's `dictionary.json` |
| [`httpwg-display-string`](httpwg-display-string.json) | 27 | The working group's `display-string.json` |
| [`httpwg-examples`](httpwg-examples.json) | 21 | The working group's `examples.json` |
| [`httpwg-item`](httpwg-item.json) | 5 | The working group's `item.json` |
| [`httpwg-key-generated`](httpwg-key-generated.json) | 640 | The working group's `key-generated.json` |
| [`httpwg-large-generated`](httpwg-large-generated.json) | 11 | The working group's `large-generated.json` |
| [`httpwg-list`](httpwg-list.json) | 11 | The working group's `list.json` |
| [`httpwg-listlist`](httpwg-listlist.json) | 12 | The working group's `listlist.json` |
| [`httpwg-number-generated`](httpwg-number-generated.json) | 193 | The working group's `number-generated.json` |
| [`httpwg-number`](httpwg-number.json) | 44 | The working group's `number.json` |
| [`httpwg-param-dict`](httpwg-param-dict.json) | 15 | The working group's `param-dict.json` |
| [`httpwg-param-list`](httpwg-param-list.json) | 21 | The working group's `param-list.json` |
| [`httpwg-param-listlist`](httpwg-param-listlist.json) | 3 | The working group's `param-listlist.json` |
| [`httpwg-string-generated`](httpwg-string-generated.json) | 256 | The working group's `string-generated.json` |
| [`httpwg-string`](httpwg-string.json) | 14 | The working group's `string.json` |
| [`httpwg-token-generated`](httpwg-token-generated.json) | 256 | The working group's `token-generated.json` |
| [`httpwg-token`](httpwg-token.json) | 6 | The working group's `token.json` |
| [`httpwg-serialisation-key-generated`](httpwg-serialisation-key-generated.json) | 380 | The working group's `serialisation-tests/key-generated.json` |
| [`httpwg-serialisation-number`](httpwg-serialisation-number.json) | 17 | The working group's `serialisation-tests/number.json` |
| [`httpwg-serialisation-string-generated`](httpwg-serialisation-string-generated.json) | 33 | The working group's `serialisation-tests/string-generated.json` |
| [`httpwg-serialisation-token-generated`](httpwg-serialisation-token-generated.json) | 125 | The working group's `serialisation-tests/token-generated.json` |
| [`rfc-examples`](rfc-examples.json) | 24 | RFC 9651's examples |
| [`lists`](lists.json) | 32 | Lists and their separators |
| [`dictionaries`](dictionaries.json) | 44 | Dictionaries, a key given again, a member with no value |
| [`items`](items.json) | 16 | Items alone |
| [`inner-lists`](inner-lists.json) | 71 | Inner Lists, and where none may stand |
| [`parameters`](parameters.json) | 168 | Parameters on each kind of member |
| [`whitespace`](whitespace.json) | 364 | SP, OWS and other whitespace in each place |
| [`empty-fields`](empty-fields.json) | 24 | The empty text, and whitespace alone |
| [`integers`](integers.json) | 235 | Integers at their bounds, in each place |
| [`decimals`](decimals.json) | 180 | Decimals at their bounds, in each place |
| [`strings`](strings.json) | 596 | Every character in a String and after its `\` |
| [`tokens`](tokens.json) | 588 | Every character first and later in a Token |
| [`keys`](keys.json) | 568 | Every character first and later in a key |
| [`byte-sequences`](byte-sequences.json) | 430 | Every character, and the padding, of a Byte Sequence |
| [`booleans`](booleans.json) | 298 | Every character after `?` |
| [`dates`](dates.json) | 165 | Dates at their bounds, in each place |
| [`display-strings`](display-strings.json) | 520 | Every octet escaped, every character raw, UTF-8 of each kind |
| [`beyond-ascii`](beyond-ascii.json) | 596 | A character beyond ASCII in each place |
| [`no-utf8`](no-utf8.json) | 45 | Octets that are no UTF-8 |
| [`first-fault`](first-fault.json) | 400 | Two faults, the first refused |
| [`imports`](imports.json) | 199 | The imports' issues' tables, as fields |
| [`minimums`](minimums.json) | 18 | RFC 9651's least sizes, and one past |
| [`writes`](writes.json) | 186 | Values written, rounded and in order |
| [`write-refusals`](write-refusals.json) | 222 | Values the writer refuses, and the first of two faults |
| [`sampled`](sampled.json) | 450 | Values at random, written and read back, and texts changed |
| [`choice-length-limit`](choice-length-limit.json) | 58 | `max_length` and `min_length`; the choice is this README's, The options |
| Total | 8,659 | |

## The tools

Python 3.11 or later, and nothing outside its standard library. From `../tools/`:

```bash
python3 write_cases.py          # writes the families, and removes a file it does not write
python3 write_cases.py --check  # writes nothing; exits 1 on a file differing, missing or stray
python3 check.py                # the contract, the shapes, the tables, the digests, the choices
python3 ltr8cases.py plant --kind answer --out DIR && python3 check.py --cases DIR
ruff check --config ruff.toml . && ruff format --config ruff.toml --check .
```

The answers are the same under any `PYTHONHASHSEED`.
