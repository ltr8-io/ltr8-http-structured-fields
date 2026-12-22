# ltr8-http-structured-fields

ltr8-http-structured-fields is to read and write the Structured Field Values of
[RFC 9651](https://www.rfc-editor.org/rfc/rfc9651): the Lists, Dictionaries and Items in which new
HTTP fields are defined. The grammar of a field itself, RFC 9110's `token`, `quoted-string` and
list rule, is not this library's: it is [ltr8-http](https://github.com/ltr8-io/ltr8-http)'s.

A structured field is one of three types at its top: a List, a Dictionary or an Item. A List and a
Dictionary hold Items and Inner Lists, and an Inner List holds Items. An Item is a bare item with
parameters, and a bare item is an Integer, a Decimal, a String, a Token, a Byte Sequence, a Boolean,
a Date or a Display String. `u=3, i` is a Dictionary of two members, as the `Priority` field
carries one.

ltr8-http-structured-fields is to be one library in several languages, every port answering alike.
This repository is the project's hub, and holds what the ports share and none of them owns: the
issues, the conformance suite and the versions, for every language. The documentation of the ltr8
libraries is published at https://ltr8.io.

The project is new. It has this hub and a Java port, whose first implementation is on its `main`,
not released, and passes every case of the suite. Which other languages it has, in what order,
and its first version await the owner, and so does each other port's repository. The open
decisions are an issue here. The conformance suite's first corpus is proposed: its README says
what it is held to.

The library is to import what other ltr8 libraries read, and not read it again: a number from
ltr8-number, a count of seconds from ltr8-datetime and base64 from ltr8-bytes, and a text's length
in code points from ltr8-unicode-units, as every ltr8 library counts it.
[`docs/surface.md`](docs/surface.md) says what is imported from which library, and what is decided
and what proposed.

## The ports

A port joins this table when its repository is made, on the owner's word, and the table names
what each has released. The Java has its first implementation on its `main`, not released. It
builds against ltr8-number, ltr8-datetime and ltr8-bytes at commits of their ports' `main`, which
no release holds yet, so it cannot be released before they are.

| Port | Repository | Package | Released | Minimum runtime |
| ---- | ---------- | ------- | -------- | --------------- |
| Java | [ltr8-http-structured-fields-java](https://github.com/ltr8-io/ltr8-http-structured-fields-java) | `io.ltr8:ltr8-http-structured-fields`, to be on Maven Central; module `io.ltr8.http.structuredfields` | nothing | Java 21 |

## Versions

The ports are to agree on `MAJOR.MINOR`, and the patch is each port's own. Every port at one
`MAJOR.MINOR` has the same surface and gives the answers of the conformance suite at that
`MAJOR.MINOR`, but for the differences [`docs/differences.md`](docs/differences.md) lists, and a
conformance run that passed between the commits released. A minor or major version changes what a
caller sees, and is released in every port together: a port with nothing to change still releases
the number. A patch is one port's, a fix that changes nothing of the surface and no answer the suite
asks for, and moves no other port's number. A prerelease is a port's own, spelled as its ecosystem
spells one, and claims no alignment with the other ports. The conformance suite at `MAJOR.MINOR` is
this repository at the tag `vMAJOR.MINOR.0`, and a patch moves no tag here.

No version is set. The first is the owner's to name, when the ports are ready.

## Conformance

The conformance suite is kept here, under [`conformance/`](conformance/README.md). It is what "the
ports agree" means. Its first corpus is proposed, and awaits the owner: its README says what it is
held to.

## No port is the reference

RFC 9651 is. A port is right where it answers as the RFC says, and two ports that disagree are
settled by reading the RFC, never by which was written first or which is published. The suite
finds the disagreement; it does not say who is wrong.

## Reporting a problem

A report about the project is filed at
[ltr8-io/ltr8-http-structured-fields/issues](https://github.com/ltr8-io/ltr8-http-structured-fields/issues).
A port's own repository, once there is one, takes no issues.

A useful report of a wrong answer holds the field's value, the question asked of it, what RFC 9651
says should happen, what each port you tried did, and the version of each with the runtime it ran
on. A value on which two ports disagree is a report even when you cannot tell which one is wrong. A
place where the documentation is wrong, or a proposal, is filed the same way.

## Contributing

The ports must answer alike, so a change is made by the project across every port at once, from an
issue here. Pull requests from third parties are not accepted, in this repository or in any port:
you contribute by filing an issue. [CONTRIBUTING.md](CONTRIBUTING.md) says what to file and what
happens to it.

## Licence

Copyright (c) 2026, [Litterat Pty Ltd](https://litterat.io).

Apache License 2.0; see [LICENSE](LICENSE).

The HTTP working group's tests in `conformance/structured-field-tests/` are carried unchanged, and
the families `conformance/cases/httpwg-*.json` are derived from them in modified form. Both are
under the working group's licence, in
[`conformance/structured-field-tests/LICENSE.md`](conformance/structured-field-tests/LICENSE.md),
whose notice goes with them; [NOTICE](NOTICE) says so.
