# ltr8-http-structuredfields — the project hub

This repository is the hub of ltr8-http-structuredfields, to be one library in several languages
for the Structured Field Values of RFC 9651. It holds what the ports share and none of them owns,
and the project is managed from here: its issues, its conformance suite and its versions, for every
port. `README.md` is the account anyone arriving from a port reads, and its table is the record of
what is released. `CONTRIBUTING.md` is the rule for third parties. This file is how to work here,
and a session opened here needs nothing else.

A session here manages the ports. It keeps them answering alike, holds what they share, keeps the
issues of every port, and gives a port's work to a worker. It writes no port's code itself.

The documentation of the ltr8 libraries is published at https://ltr8.io. Another agent tracks
this repository for changes and updates the website from them, so what is on `main` here is the
website's source. The manager does not edit the website: what the website should say is written
here.

## Where things stand

The hub is made, and its first corpus is proposed in `conformance/cases/`, with the HTTP working
group's tests carried in `conformance/structured-field-tests/`. The Java port has its first
implementation on its `main`, not released, at `139e9da`: it reads every case of the suite at
`9b1b2bc`, 8,659, and declares no capability it lacks. It builds against ltr8-number, ltr8-datetime
and ltr8-bytes at commits of their ports' `main` (its `DEPENDENCY_PINS`), so it is released after
they are. Nothing is released. Where the Java had to choose under a point not ruled, its choice is
the writer's and awaits the owner, and `docs/surface.md` says which. The open decisions are this
hub's first issue: the languages and their order, where the Java comes from, the dependencies, the
default maximum length, the refusals, the types each port answers with, the suite, the first
version and the port repositories. Each is the owner's to rule. Until it is ruled, what is written
of it here and in `docs/` is a proposal and says so.

## The project

- **The standard.** RFC 9651, Structured Field Values for HTTP: the Lists, Dictionaries and Items
  in which new HTTP fields are defined, read by its section 4.2 and written by its section 4.1. RFC
  9110's field grammar is ltr8-http's, and not this library's.
- **A project of its own.** The owner, 2026-12-22, of a draft in Java that read RFC 9651 inside
  ltr8-http (ltr8-io/ltr8-http-java#28): "I agree it shouldn't. It re-implements various
  mini-parsers that could be imported from other ltr8-* and it is large enough to be its own
  project."
- **The name.** The project was created on 2026-12-22 as ltr8-http-structured-fields, on the
  owner's words: "\"ltr8-http-structured-fields\" agree.. any length restrictions on library names
  like maven central/pypi/etc?" It was renamed on 2026-12-23, on the owner's word: "close
  ltr8-http-java#28 and rename to ltr8-http-structuredfields". GitHub redirects the old names of
  the hub and of the Java port's repository. The Java's module and package,
  `io.ltr8.http.structuredfields`, are unchanged. No registry's length rule is reached.
- **The imports.** The owner, 2026-12-22: "In terms of the imports vs building your own.
  ltr8-number should have an option for accepting leading zeros.  and datetime should have a epoch
  seconds reader.  So its also a question of providing lenient options to parsers." So the library
  imports its reading of a number from ltr8-number, of a count of seconds from ltr8-datetime and of
  base64 from ltr8-bytes. `docs/surface.md`, What is imported, names each part and the issue at
  that library's hub that adds it.
- **The Date's digits.** The owner, 2026-12-22, recorded on ltr8-io/ltr8-datetime#58:
  "\"ltr8-datetime: a digit bound for the Date.\" agree.. don't put a dependency on ltr8-number
  though." So ltr8-datetime bounds a count's digits itself, and does not depend on ltr8-number.
  This library imports the Date's bound from ltr8-datetime, as it imports the Integer's and the
  Decimal's from ltr8-number (ltr8-io/ltr8-number#72). Once those are released, every bound on
  digits is the imported readers': the library finds a run and cuts what it hands, the Date's sign
  and at most sixteen digits, and decides no answer by a count of its own.
- **This hub, and its suite.** The owner, 2026-12-22, when the project was
  ltr8-http-structured-fields: "create a hub project for ltr8-http-structured-fields  and have it
  start on the corpus."
- **The Java port's repository.** The owner, 2026-12-22, under the name of then: "create the
  ltr8-io/ltr8-http-structured-fields-java. repo." So a Java port's repository exists. The words
  decide nothing else: not the other languages, nor any other point of the first issue.

Nothing else is decided. A quotation above is the owner's; what is drawn from it is this hub's
reading, and claims no more than the words.

## The ports

Each is its own repository, with its own `CLAUDE.md`, build, history and release steps. Its
issues are here. The Java has its first implementation on its `main`, not released.
Each other port's repository waits for the owner's word, and so do the other languages and their
order. A port's repository is `ltr8-io/ltr8-http-structuredfields-<language>`, and its row joins
this table when it is made.

| Port | Directory | Repository | Package |
| ---- | --------- | ---------- | ------- |
| Java | `../../java/ltr8-http-structuredfields-java` | `ltr8-io/ltr8-http-structuredfields-java` | `io.ltr8:ltr8-http-structuredfields`, Maven Central; module and package `io.ltr8.http.structuredfields`; nothing published |

## On this machine

The clones are sorted by kind, under one directory. This hub is `hubs/ltr8-http-structuredfields`
there, and a port is `<language>/ltr8-http-structuredfields-<language>`: from this directory,
`../../java/ltr8-http-structuredfields-java`. The other hubs are `../<hub>`, and their ports
`../../<language>/<hub>-<language>`. The standards repository, which manages the projects'
consistency, is `../../ltr8-io-standards`. A brief gives a worker or an assessor the absolute
directory of the port and of this hub.

## What is here, and what is not

| Here                                                           | In a port                                 |
| -------------------------------------------------------------- | ----------------------------------------- |
| `conformance/` — the suite that says the ports agree           | its own tests                             |
| `docs/surface.md` — each question's name in each language      | its public surface and its README         |
| `docs/differences.md` — where ports differ on purpose          | its design, in its `CLAUDE.md`            |
| `docs/adding-a-port.md`                                        | how its build does it                     |
| `docs/releasing.md` — the rules every release keeps            | its release steps and its registry        |
| `.claude/skills/port-work`, `.claude/skills/conformance`       | the checks before a pull request there    |
| the issues, for every port, with their labels and milestones   | none: its repository takes no issues      |
| `CONTRIBUTING.md` — the rule for third parties                 | a `CONTRIBUTING.md` that points here      |

`conformance/tools/ltr8cases.py` and `ruff.toml`, and the contract between the markers of
`conformance/cases/README.md`, are copies the standards repository's `conformance/tools/sync.py`
writes. They are changed there and synced, never edited here.

## The rules

These are the family's, and bind every port of this project.

- **No port is the reference.** RFC 9651 is. Two ports that differ are settled by reading the RFC,
  and the reading is quoted in the issue. Never by which port is older, or published, or in the
  majority.
- **A library's runtime dependencies are of the ltr8 family alone.** A port may depend at runtime
  on another ltr8 library, and on nothing outside the family. This library's are to be
  ltr8-unicode-units, ltr8-bytes, ltr8-number and ltr8-datetime, the last three at the versions
  that hold what it imports. ltr8-number's Rust depends on the `bigdecimal` crate, under the
  family's one exception for Rust, and a Rust port takes it with that library.
- **The value's type is the host's, where it has one.** A port uses its host language's built-in
  type for a value, preferably an immutable one, over defining a new type. It parses strictly
  itself, answers with the host's type, and adds what the type lacks as functions over it. Where
  the host has no such type, or its type cannot hold RFC 9651's value exactly, the port defines its
  own. Where the host's type holds the value but not all that the library makes of it, the port may
  answer with the host's type and lose the rest, so long as `docs/differences.md` states what is
  lost and how a caller keeps it. The ports agree in their answers, not in their types.
- **A parser refuses with a typed syntax exception** that carries a stable reason code and an
  index, and nothing returns null. The library has a sealed base for its refusals, named after its
  parser. A refusal holds nothing of the input: no quotation, no part of the text and no cause from
  the host, but a reason, an index and a length or count, so that it is safe to log. The reason and
  the index are the contract between ports; the message is each port's own. Beside the raising read
  a port may give a read that answers nothing where it refuses (an absent value, never a null a
  caller can mistake for a value) and a check that answers a boolean.
- **The ports give the same reason and index for the same text.** A difference on purpose is in
  `docs/differences.md`. Where a fault is of a whole part of the text and the grammar gives no
  exact position, the index is the part's start.
- **A limit is its own kind of refusal**, beside syntax and a constraint. A constraint is what a
  caller can move by an option, and a limit is what no option moves. A library with a limit has a
  limit kind, and a limit carries its figure as data.
- **Options are named by one rule.** A boolean option is off when unset, and off is the standard's
  reading. `allow_x` admits what the standard refuses, and `refuse_x` refuses what it admits. A
  choice between readings is a named value, and a bound or a set keeps the name of what it holds.
  An option that changes what the grammar reads gives a syntax refusal, with a reason and an index;
  one that judges the value read gives a constraint named for it. A bound on a run the grammar
  reads is refused as syntax, at the first character past it, and a bound on the text's length or
  on the value as a constraint. A host spells the name in its own case.
- **Every type of a variable length has a maximum length by default**, which a caller can raise to
  an upper bound of eight times it, counted in code points. This library's default awaits the
  owner.
- **No class of a Java port implements `Serializable`**, and none uses any other part of Java's
  serialization. An exception inherits it from `Throwable`; its serialized form is no part of what
  the library promises, and no test holds it. No class declares a `serialVersionUID`, and each
  build passes `-Xlint:-serial`.
- **What turns on Unicode follows the host's version.**
- **All work goes through a pull request**, here and in every port. Nothing is committed to `main`
  directly, and `main` is protected so that it takes only a pull request whose checks passed.
- **A pull request of code is assessed by an agent that did not write it.** The assessor is given
  the project and the pull request and nothing else: not the writer's session, and not the
  manager's brief or conclusions. Code is everything but prose: sources, tests, the build, the
  workflows, the scripts and the suite. A pull request of documentation alone, the Markdown files
  of a repository, needs no assessment.
- **The manager merges every pull request**, when its assessment is clean and CI is green for its
  head commit. A finding goes back to the writer, and the pull request is assessed again.
- **Only a release waits for the owner's word**: its version, its tag, and its publishing. A commit
  to a branch waits for nothing. Creating a repository and changing a repository's settings wait
  for the owner's word too, each time.
- **Merged branches are cleaned up after the issue is closed.** Once an issue is closed, the
  branches merged for it are deleted, on GitHub and in the local clones, here and in each port.
  The merge commit keeps a branch's history on `main`.
- **Publishing to a registry is the owner's own act**: a Central deployment published, an npm
  stage approved. No agent takes it.
- **A worker does not inherit a port's context from here.** A session in this directory loads this
  file, not the port's. A worker given a port's work is told, first, to read that port's
  `CLAUDE.md` in full, and is held to it. The `/port-work` skill is the brief.
- **A difference is deliberate only when it is written down**: an entry of `docs/differences.md`,
  and, where it changes an answer, a rule in the suite naming the entry. Both in one change.
- **What a part of another ltr8 library reads is that library's.** A change this library needs in
  a part it imports is raised as an issue at that library's hub, and settled there.
- **What a port publishes is permanent.** Read `docs/releasing.md` before any step of a release.

## Issues

- Issues live here only. Issues are switched off on every port's repository; a report about any
  port, or about the project, is filed at
  https://github.com/ltr8-io/ltr8-http-structuredfields/issues.
- An issue is labelled with the ports it affects, and links the pull request that fixes it in
  each. The labels, each with its description on GitHub:

  | Label              | Description                                            |
  | ------------------ | ------------------------------------------------------ |
  | `port: java`       | Affects the Java port                                  |
  | `port: typescript` | Affects the TypeScript port                            |
  | `port: python`     | Affects the Python port                                |
  | `port: go`         | Affects the Go port                                    |
  | `port: rust`       | Affects the Rust port                                  |
  | `all ports`        | Affects every port                                     |
  | `conformance`      | The conformance suite or a disagreement between ports  |
  | `hub`              | The hub itself: its documents, its process             |
  | `new port`         | A port to another language                             |

  The five `port:` labels exist before any port does, as every hub has them. A label names a
  language, and claims no port.
- `all ports` stands in place of the per-port labels. It means every port in the README's table
  when the fix is released, a port added meanwhile included.
- A milestone is a minor or major version, titled `MAJOR.MINOR.0`, made once the owner has agreed
  the version. There is none: no version is agreed. An issue that a patch of one port fixes is
  labelled with that port and sits in no milestone; it closes when that port releases the patch.
- An issue of code that names ports is closed when its fix is released in every port it names,
  not when a pull request merges: a consumer has the fix only once it is published. A port's
  commits and pull request name the issue as `Refs ltr8-io/ltr8-http-structuredfields#N`, never
  with a closing keyword (`Closes`, `Fixes`), which would close it at the merge.
- An issue of documentation or configuration is closed as soon as its change is done: on `main`
  in every repository it names, whatever its labels. A README, another document, a setting of a
  repository or of its CI waits for no release.
- An issue that names no port (`hub`, `conformance`) is closed when the change that settles it is
  on `main` here. A `new port` issue is closed when the port has released the project version.
- The outstanding work is the open issues and nothing else: no repository keeps a backlog file.

## A change, from issue to release

1. The issue here: the defect or the goal, with its reduction, labelled with the ports it affects,
   in the milestone of the project version that will ship it. A difference between ports quotes
   the RFC that settles it.
2. Where the defect is one of an answer, the case that shows it, added to the suite and to each
   port's own tests.
3. A pull request in each port affected, each made on a branch by a worker (`/port-work`), by
   that port's own `CLAUDE.md`. Each names the issue, and the issue links each.
4. Each pull request of code is assessed by an agent that did not write it (`/port-work`, The
   assessment). A finding goes back to the writer.
5. The manager merges each pull request whose assessment is clean and whose CI is green for its
   head commit, as a merge commit. The suite is run again on the merged `main` branches.
6. The release of a minor or major version in every port, each by that port's own Releasing section,
   on the owner's word for that version. A port with nothing to change releases it too. A patch is
   released in its port alone. `docs/releasing.md` is the rule.
7. `README.md`'s table names the version each port has released, and this repository is tagged
   `vMAJOR.MINOR.0`, for a minor or major version.
8. Each issue the release settles is closed, and the branches merged for it are deleted. An issue
   of documentation or configuration does not come this far: it is closed at step 5, when its
   last pull request is merged, and its branches are deleted then.

A change here goes the same way: a branch, a pull request, an assessment where it holds code, and
the manager's merge. A commit that settles an issue naming no port ends `Closes #N`; one for an
issue that names ports ends `Refs #N`.

## Versions

- The ports agree on `MAJOR.MINOR`, and the patch is each port's own. Every port at one
  `MAJOR.MINOR` has the same surface and gives the answers of the conformance suite at that
  `MAJOR.MINOR`, but for the differences `docs/differences.md` lists, and a conformance run passed
  between the commits released. The project version is that `MAJOR.MINOR`.
- A minor version, or a major one, changes what a caller sees: a feature, a member of a closed set,
  or an answer the suite asks for. It is released in every port together, and a port with nothing to
  change still releases the number. A minor version may add a member to a closed set, such as a
  reason, and every port says so where it lists the set.
- A patch is one port's: a fix to a defect against the suite, to the cost or to the build, or
  packaging its language alone needs that breaks no dependent. It changes nothing of the surface
  and no answer the suite asks for. It is released in that port alone and moves no other port's
  number.
- A Go port is tagged with a minor or major version only when every port is ready, and with a patch
  when it is ready itself. In Go the tag is the release.
- The conformance suite at `MAJOR.MINOR` is this repository at the tag `vMAJOR.MINOR.0`. The hub's
  patch stays 0, and a patch moves no hub tag.
- A prerelease is a port's own and carries no claim of alignment. Its spelling differs by
  ecosystem.
- A new port joins at the current `MAJOR.MINOR`, with a patch of its own: normally 0, and higher
  where its registry already holds that number. It does so once it passes the suite.
- No version is set, here or in any manifest, changelog heading or document. The first version is
  the owner's to name, and nothing names a version until the owner has agreed that it is ready to
  be released.

## Contributions

Pull requests from third parties are not accepted, here or in any port: a change is made by the
project across every port at once, from an issue here. `CONTRIBUTING.md` says so to third parties,
and GitHub's setting that restricts pull-request creation to collaborators enforces it.

## Commands

```bash
gh issue list                           # the outstanding work
git branch -r --merged origin/main      # in a repository: branches a closed issue leaves to delete
# the shared tools and the contract are the standards repository's copy
LTR8_HUBS=.. python3 ../../ltr8-io-standards/conformance/tools/sync.py \
    --check ltr8-http-structuredfields
```

The suite's commands, from `conformance/tools/`:

```bash
python3 write_cases.py --check   # the suite is as the writer writes it, with no stray file
python3 check.py                 # the contract, the shapes, the tables, the digests and the choices
ruff check --config ruff.toml . && ruff format --config ruff.toml --check .
```

## Working here

- **A change starts here and ends here.** The difference or the goal is an issue here; each
  port's change is that port's, by a worker; the suite is run on the branches before a merge, and
  again on the merged `main` branches.
- **What comes back from a worker is a claim.** Its result is verified by running it, and its
  code is read by an assessor who did not write it, before the manager merges.
- **A port's change that a consumer can see** is reported to the owner with the consumers known
  to import it.
- **`README.md`'s table is kept true**: a port's release changes it in the same change.
- **The owner's words are quoted exactly**, and claim only what they say. A proposal is marked as
  one until the owner rules on it.

## Conventions

- Prose says what is so now: present tense, no dates but those of a ruling, no "used to", no "no
  longer". A comment says why, never what. An edit deletes what it makes untrue.
- Markdown is wrapped at 100 characters, tables and URLs excepted.
- A port's reader of the suite calls its port's public surface and nothing else.
- Nothing here names a person, a credential, or a machine's own paths beyond the relative
  directories of the clones.
- Plain voice: short declarative sentences, no marketing, no emoji.
- No literal control character in any file, nor a BOM, NEL, LS or PS: an escape where one must be
  shown. Data files that are another body's are the one exception.
- Every repository carries the project's copyright line, `Copyright (c) 2026, Litterat Pty Ltd.`,
  in its `NOTICE` and in its README's Licence section, where the company's name links to
  https://litterat.io. Every README says the documentation is published at https://ltr8.io.
- Every repository carries the same `LICENSE`, the one every ltr8 project carries, committed
  `100644`.
- A commit's subject is a sentence saying what is now so. Its body says what changed, why, and what
  was run to verify it. It ends with the issue reference, then the co-author line.
- What is true is verified by running it before it is written down: a version from the registry
  or the build file, a link by following it, a figure from a run.
