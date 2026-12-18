# Changelog

Notable changes to this project are documented in this file. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Contributors

- Verify shared installer harnesses against the existing source pin. Native Windows tests require a live prior executable during an update.
- Smoke-test the published installers by release tag on Linux and Windows.

## [26.0.0] - 2026-12-18

### Action required

- Use Rust 1.100.1 or later to build HTMLCut from source.
- Update Linux download URLs to the short musl archive names and refresh saved installers before updating. [Manual archives](docs/INSTALL.md#manual-archives)
- Use `sha256.sum` for archives and `installers.sha256` for installers. Release assets no longer include cargo-dist's `dist-manifest.json`.

### Changes

- Install HTMLCut on Linux ARM64. Both Linux release architectures use statically linked musl. [Installation](docs/INSTALL.md)
- The [quick install](README.md#install) leaves no installer file after success on macOS, Linux or Windows. Save the installer separately for offline uninstall.
- The installers show the exact executable and planned PATH changes on install and uninstall. [Installation](docs/INSTALL.md)

### Fixed

- On Windows, report that the archive SHA-256 matches its checksum entry. On all platforms, name the checksum file when verification fails.
- On Windows, the installer reports competing HTMLCut executables on the session or machine PATH. [Installation](docs/INSTALL.md#troubleshooting)
- On Windows, rerun uninstall to finish cleanup after a file removal failure. [Uninstall](docs/INSTALL.md#uninstall)
- On macOS and Linux, uninstall preserves duplicate startup entries and removes an installer-added final newline when safe. [Uninstall](docs/INSTALL.md#uninstall)
- Offline uninstall ignores inherited release pins. [Uninstall](docs/INSTALL.md#uninstall)

### Security

- Update the `url` dependency to 2.5.9 to address RUSTSEC-2026-0592.

### Contributors

- Use `nightly-2026-12-11` for fuzzing and `cargo-deny` 0.22.3 for dependency checks.

## [25.0.0] - 2026-11-16

- Original software, tooling and documentation use AGPL-3.0-only. Redistributors must provide matching Corresponding Source; existing MPL grants and third-party terms remain valid.
- Source downloads use `SOURCE.tar.gz` with locked vendored dependencies; scripts expecting `source.tar.gz` must switch. Archives include project notices.
- Source builds require Rust 1.100.0; development, CI and packaging use that compiler and updated Rust dependencies.
- Selector-error consumers must accept diagnostics without the error column or unsupported pseudo-class name; the selector and contract path remain.
- Contributions also grant the owner future commercial relicensing rights; separate commercial terms are not offered. See [contribution terms](PROJECT-NOTICE.md#contribution-terms).
- Add user-local CLI installers with verified downloads, updates, offline uninstall and explicit backed-up replacement of untracked executables; Help links match installer source.
- Native CI qualifies installer recovery against packaged binaries on all four targets; release packaging checks the Linux archive and includes installer checksums and attestations.
- Contributor tooling uses the current stable compiler, the 2026-11-16 fuzz nightly and updated pinned CI actions.

## [24.0.0] - 2026-10-23

### Added

- Typed `NodeSpec`, `PredicateSpec`, `Reading` and `Match` APIs for programmatic contracts, with a generated authoring schema. Use `Contract::compile` for typed specifications or `Contract::from_json` for closed JSON.

### Changed

- **Breaking Rust API:** replace `Source`, `Limits`, `PreparationPolicy`, `ExecutionPolicy` and `ExecutionContext` with `ParseOptions`, `ResultLimits` and the cloneable, thread-safe `Stop`. Pass the requested `ExportFormat` to extraction. Replace `Contract::quick`, `QuickQuery`, `QueryCardinality` and `DEFAULT_READING` with typed specifications and reading/cardinality enums; replace `Contract::export_schema`, `admit_export` and `produces_records` with `schema`, `supports` and explicit result export. Use `Stop::after` and `with_cancel` for deadlines and atomic cancellation instead of custom checkpoint callbacks; core supplies no default deadline. Documents and compiled contracts remain immutable and reusable with independent limits/stops.
- **Breaking CLI package and syntax:** install with `cargo install htmlcut`; the binary remains `htmlcut`. `run CONTRACT [FILE]` reads a path, `run --json TEXT [FILE]` accepts inline JSON, and contract `-` requires a distinct HTML source. Replace `--from-file` and positional inline JSON accordingly. Stdin conflict checks cover literal `-` operands only.
- **Breaking diagnostics:** replace `Error::new`/`ErrorFacts` construction and direct error/message field access with typed variants, `code()`, `ErrorCode::class()` and Display. Count `expected` facts are objects with `min` and optional `max`, replacing range strings; update structured-error consumers. Invalid encoding/base URL diagnostics carry their supplied label/value, and raw record-root refusals carry the root path. Contract type/shape errors precede cross-member checks and report member paths. Caught panic diagnostics include the panic message/location in one JSON stderr line.
- **Breaking output limits:** ceilings count emitted bytes in the requested format rather than requiring canonical JSON admission for raw output. Recalculate raw ceilings from string bytes plus LF per item; raw null needs zero bytes. Reading-byte limits still apply to the full transformed source before capture.
- **Breaking named output:** ordinary files use same-directory temporary files and rename, following existing file symlinks and refusing dangling symlinks/directories. Existing Unix permission bits are kept; new files follow umask. Ownership, ACLs and access labels are no longer preserved; special native authorization checks and descriptor-duplication guarantees are removed. Use stdout or arrange destination policy externally when required. Devices/nonregular targets are direct writes; hard links/open handles keep the old file. There is no fsync or hard cleanup guarantee after a kill signal.
- **Breaking timeout behavior:** `--timeout` is cooperative through compilation, chunked input and engine work; blocking I/O can exceed it and output writing is not interrupted. Use an external supervisor such as `timeout(1)` for a hard bound. Help/version print without a deadline. `schema` accepts only output routing; remove its timeout/output-limit options.
- **Release asset names:** archives are `htmlcut-<target>.tar.gz` or `.zip`, source is `source.tar.gz`, and checksums use per-archive `.sha256` files plus `sha256.sum`. Update scripts that depend on versioned asset/checksum names; the separately packaged source ZIP is no longer produced.
- macOS x86_64 binaries are no longer ad-hoc signed; arm64 binaries carry the linker's ad-hoc signature. No Developer ID signing is provided.
- **Contributor tooling:** development and CI use Rust 1.99.1; the minimum supported Rust version remains 1.88.0. Use plain Cargo, cargo-deny, cargo-fuzz and cargo-mutants instead of Python maintenance commands. Development builds use Cargo defaults for debug information and incremental compilation. Corpora are grouped by area and run through a shared unpublished helper plus core/CLI adapters; rerun the Rust fuzz-corpus example after case changes. Mutation survivors/timeouts still require human review.
- **Release process:** dispatch dist’s generated `Release` workflow to publish archives and attestations; tagging separately starts core-then-CLI registry publication using crates.io trusted publishing. Precise archive builds exclude development-only workspace binaries. Configure both trusted publishers and resolve initial publication of an unpublished crate name before tagging. Native CI tests release-built executables on the four release targets; it does not test the exact dist archives produced by the release workflow. Archive and registry publishing run independently; inspect both outcomes.

### Removed

- `htmlcut-runtime` is retired. Move embedding code to `htmlcut-core` and supply acquisition/output as needed; there is no replacement runtime facade or compatibility layer. Retirement publications for the old runtime and CLI package names remain separate maintainer actions.

## [23.0.0] - 2026-10-16

### Added

- The `htmlcut-runtime` crate provides typed extraction, outline and schema requests, local acquisition, opaque thread-safe prepared documents, cooperative cancellation, and shared export and delivery. `Computed` results expose values, structured outline facts or schema bytes; `Job::export` returns bytes and `Job::save` re-admits output policy for a later delivery. See the [Rust application API](https://github.com/resoltico/HTMLCut/blob/e763315d5a5ee3ade835a3f3cb785dad8d0da37e/crates/htmlcut-runtime/README.md).

### Changed

- **Breaking Rust API:** compilation, document preparation, extraction and outline use an explicit `ExecutionContext`; preparation and execution have separate policies. Documents retain no operation limits or live stop state and can be shared across workers with independent policies and cancellation. Update core calls to supply the context and appropriate policy; use `htmlcut-runtime` for application acquisition and delivery. Outline callers receive `OutlineReport` facts and use its canonical renderer. Library jobs are cooperative; hard process enforcement belongs to the CLI.
- **Breaking output admission:** canonical JSON and schema ceilings include the final LF. Raw output also requires complete canonical admission, including five bytes for optional null even when it emits no raw bytes. Raw record roots refuse before HTML acquisition with `unrepresentable_output` (exit 3); use JSON for records. Later export/Save operations apply their own output ceiling. `schema --max-output-bytes` sets the schema ceiling. Outline omission summaries use neutral wording instead of CLI flag names, changing those exact text bytes.
- **Breaking diagnostics:** `invalid_arguments` becomes `invalid_request`; the new `cancelled` diagnostic has no invented limit/bound facts and maps to CLI exit 130. Oversized selectors omit their unbounded text from error facts. `ErrorCode::exit_status` is removed; adapters classify the closed diagnostic enum. Runtime direct-stream disconnects are neutral outcomes; the CLI preserves silent BrokenPipe success.
- Help and version output now uses the default 10-second invocation deadline, so blocked output can fail with `limit_exceeded` (exit 4).
- **Contributor commands:** replace `./check.sh` with `python3 -m tools.htmlcut_maintenance check` and use the package's `install`, `qa fuzz`, `qa mutation` and `release` commands instead of the removed maintenance scripts. Tool and target facts are declared in TOML. Ordinary Cargo product tests use Rust/native helpers and do not require Python; maintenance commands retain their [platform prerequisites](https://github.com/resoltico/HTMLCut/blob/e763315d5a5ee3ade835a3f3cb785dad8d0da37e/CONTRIBUTING.md).
- Mutation uses pinned `cargo-nextest` by default with full enabled workspace binary tests, fail-fast scheduling and bounded per-worker test slots. Install that tool or select `--test-tool cargo`. With the default runner, doctests run only in a same-source Cargo baseline; `--test-tool cargo` runs them per mutant and continues through remaining test binaries after a failure using Cargo's aggregate status. Default-runner detection requires actual test-failure evidence; execution/setup failures, leaks, timeouts and incomplete cleanup do not become assertion catches. Caught verdicts still require review of the actual failure and its cause. Inherited `HTMLCUT_*` test/delivery controls are refused. See the [mutation scope and resource policy](https://github.com/resoltico/HTMLCut/blob/e763315d5a5ee3ade835a3f3cb785dad8d0da37e/docs/qa-resources.md#mutation-execution).
- Fuzz inputs increase from 4 KiB to 64 KiB including framing. Extraction inputs add a mode byte; replay existing artifacts with their matching source revision. Manifest targets execute sequentially, selected admission/semantic modes parse once, and exact generated frames are deduplicated with source aliases. Source enumeration and generated-input counts have separate bounds, and redirected seed files/directories refuse before source fingerprinting. Reports retain initialization versus post-initialization progress and source identity; these are invariant fuzz runs, not literal conformance replay.

### Removed

- The byte-frozen conformance policy and parallel Python product acceptance runners. Fixture changes receive semantic review; one strict literal corpus supplies the engine, runtime, CLI and unpacked-executable checks.

### Internal

- Shared corpus checks compare independent canonical JSON/raw/outline bytes, reject malformed fixture metadata and ambiguous oracles, and bound CLI child capture and cleanup. Authored realistic and binary-decoding cases, repaired-tree snapshots, and finite grammar, numeric, reading, carrier and delivery tables extend the detecting evidence without claiming every possible input combination.
- Resource monitoring separates cheap stop/exit observations from sampled disk scans, uses non-following entry metadata and reports scan/retry counts and wall time. Access-denied scans have bounded retries of the entire walk with retained failure facts; unresolved accounting and cleanup failures still refuse. Sampled limits are not filesystem quotas or process containment.
- Standard GitHub caches separate public Cargo downloads from exact-input installed tool binaries. Restored tools receive bounded version verification, and executable cache writers are restricted to trusted main sources. Project/mutant build trees, release artifacts, credentials and QA evidence are excluded.

## [22.0.0] - 2026-10-15

### Changed

- The minimum supported Rust version is 1.88.0, down from 1.98.1 in 21.0.0; development remains pinned to 1.99.0.
- Ordinary contributor build output stays in the checkout's `target/`; QA workers use disposable owned build roots. Development builds disable incremental compilation and retain line tables for workspace crates while dropping dependency debug information.
- macOS contributor QA requires Python 3.13+ for nonreaping process ownership and the system `/usr/bin/leaks` tool to verify native ACL allocation cleanup; the packaged CLI has neither runtime requirement.
- Linux contributor authorization tests require mounted `/proc`, POSIX ACL-capable temporary storage and a regular account without DAC permission bypass; see [the contributor prerequisites](https://github.com/resoltico/HTMLCut/blob/v22.0.0/CONTRIBUTING.md).
- Windows contributor QA requires native authorization and symbolic-link capabilities for independent policy, ownership and namespace controls; see [the contributor prerequisites](https://github.com/resoltico/HTMLCut/blob/v22.0.0/CONTRIBUTING.md).
- **Breaking contract and CLI:** one recursive, versionless JSON contract with one/optional/all counts, nested records, label-based where predicates, bounded compositional sibling ranges, value checks and named captures. Use outline/get/run with inline JSON or --from-file; the engine major version defines semantics. Records require at least one field; ineffective exclusions on attribute and URL readings are refused. Attribute predicates require the attribute even without a value check. Help and version have their conventional short forms, argument errors point to the guide, and inline contract-file paths point to --from-file. See [the language](https://github.com/resoltico/HTMLCut/blob/v22.0.0/docs/contract.md).
- **Breaking readings:** text retains block lines, table cells and preformatted content; text-content preserves descendant text while skipping inert template contents. Template contents are outside selection and outline reports their element count without expanding them. URL readings accept any attribute and honor the first document base. Input follows WHATWG encoding detection and refuses malformed bytes with an encoding and byte offset.
- **Breaking Rust API:** Contract, Document, Source, Limits, Value and Error expose the same engine. Input, retained tree nodes, per-source transformed reading bytes (`max_reading_bytes` / `--max-reading-bytes`, default 64 MiB), complete encoded output and cooperative time are operator policy. Tree admission counts transient construction depth and retained detached/template forests before freezing. Fixed depth and selector/regex grammar admission protect execution; callers supply required physical containment.
- **Breaking output and diagnostics:** a complete result atomically replaces -o output, including aliases of fully read inputs. Output follows symlinks, `-o -` is stdout, and pipes/devices are written directly. Missing destinations spelled with a trailing native separator or separator-dot refuse regular-file creation, including Windows backslash spellings; supply a filename. Local descriptor aliases retain the inherited cursor, append flag and access mode. Regular files must be writable; replacement preserves inspected owner/group, rwx, ACLs and applicable access labels, drops special privilege bits/capabilities, and follows umask/inherited policy for new files. Windows resource/central/trust/filter policies and unsupported access-policy queries explicitly refuse before result bytes rather than being discarded. Protected Windows SACL creation requires caller-assigned `SeSecurityPrivilege`; activation is scoped to private creation on the current thread and missing authority refuses before bytes. Unprotected present-null SACLs explicitly refuse before private result-file creation or result bytes because their inheritance cannot be faithfully reproduced by this publication path; use stdout or a destination with supported policy. Restrictive staging is established before a result file can be opened; identity/policy revalidation refuses detected changes. The final namespace race remains a caller concurrency boundary. Refusals carry configured operator bounds, contract paths, selectors, row indexes, counts/value previews and I/O details. Messages explain facts without Rust debug formatting, and missing-attribute expectations omit misleading counts. A closed stdout pipe is silent success; other transport failures can expose a prefix after publication begins. Named files remain atomic.

- Fields without `select` inherit their enclosing sibling range; explicit `:scope` without `until` reads only the anchor. Child ranges cannot consume neighboring parent records, and anchor-only readings avoid scanning irrelevant tails. Raw multiline scalars remain valid; LF-containing raw lists now refuse with `unrepresentable_output` (exit 3) and direct callers to JSON.
- Invocation deadlines now cover contract/snapshot acquisition and stream delivery through flush, and named staging through the atomic commit claim. Error reporting is best effort within a 50 ms grace; blocked stderr cannot defeat termination. An indivisible commit retains its actual outcome, and extraordinary blocked filesystem calls can leave reported staging residue.
- Named publication needs parent write/search permission, without requiring directory listing. Parent pinning retains handle identity and kernel alias resolution; Linux named publication requires kernel 3.6+ for `fstat` on an `O_PATH` directory handle.
- Command help follows each command's grammar. `schema` supports output and timeout; `run --from-file -` accepts contract stdin with a distinct explicit HTML source and rejects recognizable competing FD0 aliases. URL filenames point to the verified external acquisition recipe.
- Fuzz/mutation runs retain bounded evidence separately from disposable builds and prevent build configuration redirecting products into owner caches. Confirmed stopped build products are cleaned; uncertain cleanup retains their paths and fails the run. Parallel fuzz targets stop on the first failure; Windows cancellation targets the active process tree and retains products when cleanup is unconfirmed. Seed preparation refuses oversized inputs before building. Intermediate native CI packages are retained for seven days, separately from published release assets. Short test runs are explicit; sampled disk watchdogs are not filesystem quotas.

### Fixed

- Valid content-type metadata ending in `charset` parses normally through maintained html5ever 0.40.1 and the private admitted DOM; public-library quota refusals remain ordinary errors under `panic=abort`.
- Forbidden `data:`/`javascript:` document bases retain the valid caller fallback, while malformed attribute URLs report their actual cause. Foreign SVG selector names are documented with their parsed case.
- URL queries in document bases and attributes honor the effective document encoding, including percent-escaped numeric references for unmappable characters and stateful encodings. Paths, fragments and caller fallback URLs retain their standard UTF-8 handling.
- Schema rejects attribute/URL exclusions and trailing-newline field/reading spellings. It visibly retains compiler authority for exact integer tokens (`1`, versus refused `1.0`/`1e0`/`-0`), duplicates and compiled/global limits.

### Removed

- Markdown/resolved Markdown/inner HTML conversion and inferred survey surfaces, customized parser/selector carrier packages and their release verification lanes. Runtime parsing and matching use maintained upstream crates.

### Internal

- The library, CLI and each unpacked native package run one conformance corpus. Contract cases are frozen within a major release; checks reject changed or deleted existing cases. PR CI runs 250-execution fuzz preflights with seed initialization and mutation-loop progress checks; the separate 10,000-execution maintainer/release smoke remains required before release. Crate packages ship self-contained unit tests; discovered corpus cases run through library and binary integration tests. Sibling-index caches persist across scopes while relative caches remain scope-local. The gate checks Python and cargo-deny prerequisites before builds.
- Native package acceptance runs literal semantics, deadline/diagnostic and authorization controls plus positional performance checks against the shipped executable, retaining their proof before and after publication. Mutation review binds source inputs and verifies every planned outcome, including complete runs with survivors/timeouts; focused iteration remains distinct from a full review. Native permission fixtures restore their owned policy independently of the production functions under test. Tool installation uses isolated bounded compiler products, while pinned binary caches invalidate only for the selected tool's build inputs. Verified current-main mutation dispatches can save the selected tool before the campaign; PRs remain restore-only. Owner dependency and toolchain caches remain outside these allowances.

## [21.0.0] - 2026-10-12

### Changed

- **Breaking query contract:** query and semantics versions advance from 6 to 7. Update saved v20 queries to `"version":7` and revalidate their selection, count and guard assumptions; old versions are rejected without compatibility readers. The `version`/`select`/`read`/`match`/`fields`/`expect` query shape remains; see the [contract reference](https://github.com/resoltico/HTMLCut/blob/v21.0.0/docs/core.md).
- **Breaking Rust result contract:** extraction returns owned typed data and complete candidate, selection and field counts without retaining the source, query, DOM or encoded payload. Use the data/count accessors and perform encoding explicitly; successful core extraction, inspection or survey no longer establishes JSON encoding or delivery success. The CLI admits complete compact data JSON up to 64 MiB before its framing LF and inspection/survey JSON up to 16 KiB, refusing encoding overflow before publication; core typed results have no encoded-byte cap.
- **Breaking selector admission:** root, field, guard, exclusion and inspection selectors exceeding 64 parsed matching-depth units receive a compilation `ResourceLimit` before execution. Combined combinator and nested logical/relational paths count toward one bound, separately from syntax nesting and DOM depth. Revise excessive selectors; previously admitted long chains could abort a normal Rust consumer thread.
- **Breaking work accounting:** selector work is charged at core-owned navigation/predicate/traversal boundaries rather than fork-internal matcher calls, and core execution no longer charges JSON encoding. Reassess tightly configured `max_work` allowances; exact old work cutovers are not a compatibility promise. Logical counters do not provide OS CPU/RSS isolation; see [resource boundaries](https://github.com/resoltico/HTMLCut/blob/v21.0.0/docs/core.md#discovery-and-limits).
- macOS ARM64 and Intel packaged executables are explicitly signed ad hoc before archiving and strictly verified after extraction. This checks sealed-code integrity, supplies neither Developer ID authentication nor Apple notarization, and does not guarantee Gatekeeper acceptance of a quarantined download; see [platform guidance](https://github.com/resoltico/HTMLCut/blob/v21.0.0/docs/platform-support.md).
- `schema --help` lists the supported names directly from the core schema API. Inspection help/reference explain the existing minimum of three eligible same-tag direct siblings, optionally constrained by class signatures, and point smaller groups to `--select`/`--samples` and representative outer HTML. Survey eligibility and field inference have not been expanded.

### Removed

- **Breaking reproduction/API removal:** execution receipts, source/query/extraction identities, bundles, `replay`, their Rust APIs/CLI flags and the `htmlcut.extraction.receipt`/`htmlcut.bundle` schemas are removed; inspection and survey no longer return source digests. Update consumers that use `ExtractionResult` receipt/payload/snapshot accessors or removed error variants. Retain exact source, normalized query, explicit base/preparation policy, output and immutable executable as [ordinary files](https://github.com/resoltico/HTMLCut/blob/v21.0.0/docs/operations.md); v21 cannot replay old bundles, and ordinary-file reproduction establishes neither authenticity nor cross-version equivalence. There is no migration or compatibility layer.
- Contributor `cargo xtask`, custom coverage/mutation administration, source-shape gates, the copied API baseline and the devcontainer setup are removed. Use the native toolchain, direct Cargo commands and `./check.sh` documented in [CONTRIBUTING.md](CONTRIBUTING.md).

### Fixed

- **Breaking CSS matching fix:** ancestor/sibling matching rejects a failed intermediate compound before continuing traversal. Queries that relied on incorrect matches can now fail cardinality or guards, or return an explicitly permitted empty selection; review selectors and expected results.
- Malformed HTML formatting under low allocation limits now refuses before adoption bookkeeping, avoiding a parser panic and discarding the partial DOM.
- Selector `HeaderSlice` allocations retain an explicit tail pointer in production as in Miri, preserving pointer ownership with one additional stored pointer.
- **Breaking diagnostic fixes:** file-publication errors retain portable operation/problem facts for absent or denied parents, existing destinations, unsupported kinds and commit failures while preserving atomic create/replace and old-file protection. `IoProblem::AlreadyExists` / `already_exists` is added; update exhaustive Rust matches and schema/diagnostic consumers. Missing query version/select or command input is classified as `missing_required`, wrong version/select types as `invalid_value`, and present unsupported integer versions as `unsupported_version`, with fixed safe member paths. Supplied paths, values and OS error strings remain excluded.

### Internal

- The core owns DOM admission, selector accounting and filtered immutable serialization; scraper and SHA-2 runtime carriers are retired. Five narrow parser/selector/pointer carriers remain for demonstrated stopping, refusal and ownership safeguards; [full upstream adoption remains unresolved](https://github.com/resoltico/HTMLCut/blob/v21.0.0/docs/dependencies.md).
- Required verification retains direct fmt/clippy/tests/rustdoc/advisory/license checks, targeted Miri, immutable published-core API checks, bounded 1,000-run parser/relational smokes and native package/signature/I/O controls on all four targets. Release verification remains bound to exact-source main push CI and published-download checks; bounded smoke does not establish full GA assurance.
- Core/CLI and all five required carriers are published on crates.io under owner `resoltico`, with self-contained core examples and fixtures. A fresh registry-only locked installation of `htmlcut-cli =21.0.0` with Rust 1.98.1 verified the official dependency graph and strict extraction, refusal, Unicode and diagnostic controls on macOS ARM64. Published crate archives bind to source `9c81df6bb06572cd2f2186d6d9a9efb628e63203`; subsequent release-note corrections do not alter those immutable packages. See the [release protocol](https://github.com/resoltico/HTMLCut/blob/v21.0.0/docs/release-protocol.md).

## [20.0.0] - 2026-10-06

### Changed

- **Breaking query/Rust contract:** wire and semantics advance to 6 for 20.0.0. Queries use required `version`/`select` and direct `read`/`match`/`fields`/`expect`; role strings, strategy/projection wrappers and transform arrays are rejected. Fields are keyed and processed lexically; receipt aggregates/errors identify field names. Rewrite saved v5 queries and consuming Rust code, and recreate bundles. The closed USTAR transport remains version 1.
- **Breaking CLI:** use `--select`, `--all`/`--nth`, current reading names and `replay`. `inspect` surveys groups without a selector and samples combined identifiers/attribute names/structural text with `--select`; `outline`, `describe`, `run`, split identifier inspection and retired flags are removed. Required/optional/many field triples share the compiler; use JSON for min=0/bounded/nth fields.
- **Breaking default text/expectations:** `text` adds HTML structural boundaries and omits inert HTML/SVG payloads while preserving parsed pre characters and hidden/noscript content. Exact inline text expectations and discovery/table headers use this convention. Refresh exact-string guards/results; explicitly request `literal` for parsed concatenation or script JSON. Neither reading promises original source bytes or browser visibility.
- Rust results expose immutable typed data and one bounded canonical payload through accessors. Source/query identities and receipt generation are lazy; requested evidence uses the actual remaining execution work and cached hash state never grants free logical work. Callers request a receipt explicitly, and CLI delivery reuses payload bytes. Typed data plus encoding remains bounded duplication.

### Removed

- **Breaking byte-cutting loss:** selected source-boundary extraction, its literal/regex flags and Rust constructors, source reading and source-range receipts are removed. Full accepted UTF-8 source remains exact in snapshots/bundles. Use guarded caller byte/string code for exact arbitrary cutting; literal DOM/HTML is not an equivalent replacement.

### Fixed

- Maintainer artifact hygiene rejects paths resolving to the source checkout or its ancestors before marking, scanning or cleanup, including symlink and `..` aliases. Contributors using source-containing Cargo target/build overrides must choose dedicated artifact directories.

## [19.2.0] - 2026-10-05

### Added

- `outline` surveys repeated HTML sibling groups without requiring a selector. It reports complete group counts, bounded samples and table header/row-shape evidence; a selector appears only when verified to match exactly those nodes on the current snapshot. `--within CSS` narrows an ambiguous page to one explicit scope. The survey does not infer business fields or silently return an incomplete group inventory.
- Repeated `--exclude CSS` applies the existing subtree exclusion contract to inline flat readings, including Markdown. Repeated `--expect-text CSS TEXT` applies an exact original-DOM guard before data delivery, allowing inline checks of table headers and other page assumptions. Extraction wire and semantics remain at 5; existing v19 plans and bundles remain valid.

## [19.1.0] - 2026-10-05

### Added

- `inspect --identifiers` provides bounded exact `id` and class tokens with structural text previews for sampled matches. Complete match counts and explicit completeness flags remain; ordinary `inspect --css` output is unchanged. Extraction wire and semantics stay at 5, so existing v19 plans and bundles remain valid.
- Repeated `--field-exclude NAME CSS` excludes descendants from a declared inline record field, so common footnote removal no longer requires a plan file. It compiles to the existing plan contract.

## [19.0.0] - 2026-10-05

### Changed

- **Breaking extraction contract:** wire and semantics advance to 5. Plan and extraction identity domains advance to `/5`; old plans and bundles are rejected. Recreate saved plans and bundles for this release.
- **Breaking normalized text:** `normalized_text` and `normalize_whitespace` now insert a space at HTML block and `<br>` boundaries. Consumers comparing exact normalized strings should refresh expectations. Literal `dom_text` remains the default and retains its exact concatenation behavior.

### Added

- Inline record fields accept `NAME?` in `--field NAME CSS READ` for zero-or-one matches. An absent node returns `null`; multiple nodes or a missing requested attribute still fail the run.
- Plan shape failures report a bounded JSON path made only from declared member names and array indexes, without echoing supplied values.

### Fixed

- Clarified current licensing and contributor patent scope. Native package `NOTICE` provides the generated dependency and runtime attribution; the repository notice describes project scope. Licensing history remains in the release record and applicable legal notices.

## [18.0.0] - 2026-10-04

### Changed

- **Licensing:** original HTMLCut source from 18.0.0 uses MPL-2.0, with file-level source-distribution obligations and its scoped contributor patent grant. Earlier published MIT releases and third-party licenses retain their terms. See [LICENSE](LICENSE) and [NOTICE](NOTICE).

- **Breaking contracts:** extraction wire and semantics advance to 4, with plan/extraction identity domains `/4`. Current Rust records require an explicit `following_siblings` member; old wire formats and retired flags are rejected without converters.
- **Breaking CLI authoring:** `--read READ` replaces `--projection` and `--attribute`. Repeated `--field NAME CSS READ` declares single-valued record fields without a plan file. Normalized text and resolved URL readings are explicit; advanced cardinality, guards and exclusions remain in structured plans.
- **Breaking reading output:** Markdown preserves HTML emphasis/strong using fixed inline HTML tags and non-pre code using literal backtick spans. Consumers disabling inline HTML do not render emphasis. Pre blocks accept explicit bounded `language-*` labels and reject malformed or conflicting labels. Literal character references are escaped against a second decode.
- **Breaking explicit normalization:** `normalize_whitespace` collapses Unicode White_Space and drops unprotected edge whitespace. Original pre content remains protected; default literal text retains its contract.

### Added

- Explicit record scopes containing the anchor and 0–63 following element-sibling subtrees. Fields and selected-row guards share the scope and budget; `:scope` remains the anchor. Missing siblings or absorption of another root candidate fail before data publication.

## [17.0.0] - 2026-10-03

### Changed

- **Breaking contracts:** extraction plans, receipts and errors use wire version 3 and semantics 3. The Rust API represents scalar values and records explicitly, and shares `ValueProjection` between scalar extraction and fields. Define current plans and consumers; obsolete versions, variants and flags are rejected without compatibility or migration layers.
- **Breaking output shape:** successful CLI JSON is the bare requested string or record array plus one delivery LF. Raw output requires exactly one flat string. Execution evidence is a separate opt-in `--receipt` file; errors use a closed fixed-message family without digest-heavy envelopes or supplied-value/transport-chain disclosure.
- **Breaking reading format:** `markdown` replaces `document_text` with one CommonMark convention. Original ordered labels are literal escaped text inside bullets; all table rows/cells use nested lists. Preformatted payload keeps one framing LF, link/image metadata appears outside code, and selected fragments retain original context. LF/CR/NUL destinations that cannot be represented fail explicitly. Refresh exact-format expectations; this is not DOM/layout reconstruction or sanitization.
- **Breaking inspection:** `inspect` requires an explicit CSS selector and returns a complete count with bounded samples/completeness flags. Descriptors, handles, cursors, preview and proposals are removed.
- **Breaking replay:** `--bundle` writes a closed self-contained uncompressed USTAR container with current source, normalized plan and deterministic receipt. `run` recomputes and compares that evidence; old JSON saved runs and acquisition overrides are rejected. Original source/plan paths are unnecessary for replay.

### Added

- Row-contained named record fields with single, optional, all and nth selection, original-DOM predicates/guards, exact cardinality and complete counts. Null absence, empty strings and empty arrays remain distinct. Fields and serialization share work, bytes and cell allowances; failed fields identify numeric row/field positions without returning partial rows.

### Removed

- HTTP/HTTPS fetching, URL/environment acquisition, charset selection, transfer decoding and their owned transport forks. Supply caller-acquired strict UTF-8 files or intentional stdin; explicit base metadata still supports URL resolution. Source bytes retain accepted BOM, CRLF and NUL for identity/source slicing.

### Internal

- Remove the redundant prepared element index and duplicated Markdown filtering/code states. Keep lazy immutable preparation and fresh execution budgets; stream bounded JSON hashing and fence delivery without intermediate payload/delimiter copies.
- Extend current record/Markdown/bundle tests, independent CommonMark interpretation, live fuzz targets, full mutation discovery, native package controls and source-bound release verification. Public/synthetic evaluation records complete values, setup/optional evidence costs, randomized process/RSS samples and scoped parser reuse; named tokenizer counts are proxies, not billing or adoption claims.

## [16.0.0] - 2026-10-02

### Changed

- **Breaking wire and identity changes:** extraction documents and saved runs use wire version 2, with extraction semantics 2. Earlier contract versions are rejected without adapters. Update plan/run definitions and validators to the current [schemas](https://github.com/resoltico/HTMLCut/blob/v16.0.0/docs/schema.md); normalized-plan and extraction identities change, while unchanged accepted UTF-8 snapshot bytes retain their source identity.
- **Breaking Rust API changes:** fieldless plan variants are empty records, such as `Projection::DomText {}`. Update Rust constructors and patterns. Direct users of the bundled `htmlcut-scraper` matcher must pass its document and handle typed document-mismatch and work-limit errors; see [Core](https://github.com/resoltico/HTMLCut/blob/v16.0.0/docs/core.md).
- **Breaking `document_text` format changes:** tables, captions and cells use balanced frames with escaped literal delimiters, and preformatted closing fences have a separate framing newline that preserves payload trailing newlines. List exclusions preserve original source ordinals rather than renumbering survivors. Refresh consumers and exact-output expectations using the [structural format](https://github.com/resoltico/HTMLCut/blob/v16.0.0/docs/core.md); this convention is not general Markdown conversion.
- HTTPS uses platform certificate verification and its trust configuration rather than bundled certificate roots. Check deployments with custom trust settings. Representation bytes remain intact until the CLI performs strict charset decoding and bounded decompression; explicit caller encoding remains authoritative.
- Unsupported explicit encoding labels are configuration errors with exit class 2, rather than decoding failures with exit class 5. Update scripts that classify these failures; malformed source bytes still produce decoding failures.

### Added

- Closed, bounded diagnostic causes identify known option constraints, I/O roles, HTTP status and protocol/charset/compression/transport failures without exposing supplied values, paths, URLs, headers or transport error chains. Unknown lower-level failures remain generic; see [CLI diagnostics](https://github.com/resoltico/HTMLCut/blob/v16.0.0/docs/cli.md).

### Fixed

- Reject unknown members in fieldless projection, selection, transform, guard-read and saved-source objects through direct deserialization, plan validation and saved-run replay instead of silently dropping caller intent.
- Preserve inherited preformatted whitespace under normalization in both text projections, and original list/table context in selected structural fragments without importing surrounding payload. Restore explicit block boundaries in definition-list, details/summary and address content; foreign SVG/MathML table names do not invent HTML table frames.
- Reuse selector scratch across positional candidates within one selector/scope pass and charge inner sibling, ancestor, subtree, filter and projection-context work. Exhaustion rejects the evaluation instead of becoming a nonmatch or cached partial result. Workloads that previously escaped accounting may now return `resource_limit`; logical work bounds are not hard OS CPU/RAM isolation.
- Parse quoted HTTP parameters and quoted pairs correctly, applying duplicate charset metadata checks only when origin metadata controls decoding. Consume complete `100`/`103` informational responses before final metadata, capped at 32 informational responses and 64 KiB cumulative response headers per hop. Reject incomplete final/redirect headers and unsolicited `206` or `Content-Range` representations without publishing successful partial extraction results.
- Refuse nonregular source, plan and saved-run file paths without waiting for a FIFO writer, validating the opened handle even after path replacement. Regular-file symlinks remain accepted.
- Report nonempty standard-stream delivery failures, including read-only or invalid handles and disappearing pipe readers, while preserving Windows console Unicode and file-only/empty-raw operation with unused streams. Bytes already written to a pipe cannot be retracted.

### Internal

- Preserve allocation provenance when tagging and untagging `ArcUnion` pointers in the owned `htmlcut-servo-arc` fork, with strict-provenance Miri ownership checks.
- Extend scored coverage, mutation ownership and fuzzing to changed selector, context, protocol and allocation boundaries. Native packages run source-bound OS I/O, protocol and disposable TLS assertions, retain failure evidence, and exercise negative controls. Rust API compatibility checks use the published 15.0.0 baseline.

## [15.0.0] - 2026-10-01

### Changed

- **Breaking CLI change:** the supported commands are `extract`, `run`, `inspect`, `describe`, and `schema`. Old commands, request envelopes and aliases are rejected. Default extraction uses exactly one match, literal `dom_text`, and compact deterministic JSON; `--raw` emits one exact value without an added newline.
- **Breaking Rust API change:** `htmlcut-core` is the single execution contract, with immutable UTF-8 snapshots, reusable compiled plans, lazy bounded prepared documents, requested projections and one typed error family.
- Text extraction preserves the selected payload. Explicit `document_text` retains headings, links, image alternatives, lists, tables and preformatted text; hidden content remains included. Exclusions and whitespace/URL transforms are caller-declared rather than inferred.
- Source slicing is a separate byte-preserving strategy with half-open UTF-8 ranges. It does not prepare a DOM or automatically render/reparse its result. Inner/outer HTML remain parsed-DOM serialization.
- Acquisition belongs to the CLI: bounded HTTP(S) GET, strict charset/BOM decoding and file/stdin input. Saved runs separate acquisition from the plan; automatic URL persistence stores runtime environment-variable references rather than their values.
- Discovery is bounded and snapshot-bound. Descriptions and schemas are individually retrievable, shortened previews are visibly incomplete, and selector proposals require explicit adoption.
- Refresh the owned stack to selectors 0.41.0, servo_arc 0.5.0, html5ever 0.40.1, markup5ever 0.40.0 and tendril 0.5.1, preserving applicable resource/provenance safeguards and adapting scraper diagnostics. Update encoding_rs to 0.8.42 and the resolved dependency graph.
- Rust 1.98.1 remains the current stable compiler and minimum supported version. Maintainer Miri/coverage/fuzz uses nightly-2026-09-30. Update the CI install action to v2.87.22, Docker CLI helper to 29.8.2 and devcontainer CLI to 0.89.0.
- Owned forks are explicit workspace members. Freshness checks include their dependency tables and flat source layouts. Remove unused dependency integrations; distribution remains GitHub native/source archives with git/path Rust consumption, and unsupported Cargo registry publication is disabled.

### Added

- Strict selection/cardinality, required-attribute and exact/regex context guards. Guards evaluate the original DOM before exclusions/transforms, and any unmet assumption fails the entire extraction.
- Source, normalized-plan and extraction identities; opt-in field-selected audit evidence; immutable prepared-document reuse with fresh shared execution budgets.
- Complete-value fidelity fixtures, independent task-economics comparisons, adversarial/live/captured test methodology, and exact source-bound mutation/native release evidence.

### Fixed

- Advertise supported gzip transfer encoding for HTTP acquisition, including origins whose identity response is unavailable; decoding remains bounded and strict.
- Remove silent deletion caused by reference-link classes, policy IDs and unrelated captions. Technical identifiers, selected sections and image alternatives survive the explicit faithful projections.
- Preserve strict source/DOM/work/value/output bounds, parser/selector stop hooks, and atomic no-clobber/overwrite publication. Failed assumptions or artifact preparation do not emit successful partial results.
- Repair numeric SemVer classification and immutable-source release packaging/notes. Required main CI and complete mutation verification now bind publication to the exact merged source.
- Validate existing release asset bytes, checksums and metadata before publication or retry; matching published releases are verification-only. Serialize publication, reject stable downgrades, and bind native evidence to the canonical package/source before and after smoke testing.
- Reclaim freshness scratch after its subprocess completes; align workflow source refs, credential/cache handling and contributor bootstrap triggers. Update maintained documentation to the v15 contract.

## [14.0.0] - 2026-09-24

### Added

- Prepared documents support bounded element exploration in document order under one shared per-page work budget, snapshot-bound pagination, namespace-aware paths, safe attribute and text previews, and selector proposals proved unique on that snapshot; target resolution requires the path, element name, domain-separated descendant-text fingerprint, and any supplied semantic attributes to agree.

### Changed

- **Breaking for serialized core documents:** the core request specification is version `8`, extraction results are schema version `7`, and source-inspection results are schema version `6`. `wire::v2` preflights an identity envelope, rejects unknown fields, and uses fixed-width public numbers; readers and writers of earlier wire or core schema revisions must migrate their documents.
- The minimum supported Rust version is `1.98.1`, matching the pinned development toolchain; downstream builds and CI using Rust `1.98.0` or earlier must update.
- Attribute maps use lexical ordering in every build, and the bundled `htmlcut-scraper` fork no longer accepts its optional `deterministic` feature. Direct fork users must drop that feature; consumers comparing serialized HTML or structured attributes byte-for-byte should refresh expectations for the new ordering.
- The maintained parser dependencies move to `cssparser` 0.38, `phf` 0.14, and `web_atoms` 0.3. Direct users of the bundled `htmlcut-scraper` and `htmlcut-selectors` forks must adjust code that matches selector parse-error variants or relied on their removed token payloads.
- Local mutation campaigns use parallel disposable workers with isolated build roots, read-only non-Rust inputs, and free-space checks; maintainers may see an early refusal when a complete worker lane cannot fit the available scratch space. CI mutation shards retain result evidence while discarding rebuildable Cargo caches after evaluation.
- Contributor QA tools use pinned releases, a SHA-256-verified Nextest archive, Deny's published lockfile, and the exact Rust `1.98.1` and `nightly-2026-08-25` toolchains. Contributors who installed the earlier tool set should rerun the maintained installer.

### Removed

- **Breaking:** `htmlcut_core::wire::v1`, the public parsed-DOM facade, and the `document.parse` catalog operation are gone; use `wire::v2` for serialized documents and `prepare_document` for reusable parsed HTML.

### Fixed

- Interrupted isolated devcontainer validation reclaims its abandoned, unmounted Cargo, Rustup, and cache volumes before the next run.

### Internal

- Selector URL rewriting and DOM canonicalization use bounded detached selected subtrees instead of cloning the complete source document.
- The maintained benchmark compares one preparation and 50 compiled-plan executions with the 13.2.0 one-shot workflow and reports peak resident memory in bytes without a performance threshold.
- Maintainer checks cover the million-element exploration boundary, selector work accounting, detached-subtree cloning, Tendril strict-provenance handling, Miri, fuzz targets, focused mutation-strength fixtures, and warning-denied Rustdoc.
- The checked-in `htmlcut-core` semver baseline is refreshed from the published `v13.2.0` tag, so compatibility checks use the preceding normal release.
- Documentation metadata validation is code-owned after removal of repository-specific agent protocol files.

## [13.2.0] - 2026-08-30

### Added

- Added `scripts/verify-mutation-scope.sh`, which proves that the mutation configuration covers exactly Cargo's default runtime members and their non-test source files before workflow sharding begins.

### Changed

- Refreshed the checked-in `htmlcut-core` semver baseline from the public `v13.1.0` source and dependency graph, so future compatibility checks compare the next release against the API consumers can actually obtain.
- Every pull request now runs a generated diff-scoped mutation plan and a required `cargo-mutants pull-request summary` check; nonempty selections are partitioned across an exact shard plan, while changes without production Rust mutants record that outcome explicitly.
- Mutation shards now share one target-and-build cache identity, save it only from `main`, and bound planning and aggregation jobs to fifteen minutes.
- Local mutation runs now isolate cargo-mutants scratch data from reusable Cargo caches, retain stdout and stderr incrementally, and classify missed mutants, timeouts, and broken baselines from structured process exit statuses rather than platform-specific diagnostic text.

### Fixed

- Release preflight now verifies the managed artifact root of a new worktree and prescribes rebuilding it when a shared disposable-worktree cache exceeds the hygiene budget, so the required maintainer gate starts from a truthful artifact state.
- Mutation summaries now fail when planning fails and require the combined artifact outcomes to match the enumerated mutation corpus, preventing missing planning outputs or completed zero-outcome artifacts from producing a passing check.
- Removed the yanked indirect `chacha20 0.10.1` dependency from the locked parser test graph, restoring a clean dependency-security audit.

## [13.1.0] - 2026-08-27

### Added

- Added `scripts/mutation-shard-plan.sh` and `scripts/summarize-mutation-results.sh` as standalone maintainer operations for generating the complete artifact-safe 16-shard cargo-mutants plan, verifying the exact expected artifact identity set, rejecting incomplete outcomes, and rendering per-shard and aggregate result tables locally or in GitHub Actions.
- Added mutation-strength executable policy fixtures for CLI operation contracts, help examples, request-file conflicts, schema inventories, JSON wire defaults and round trips, extraction-versus-reading candidate ranking, reader-text cleanup, source limits and HTTP preflight, CSS and `srcset` URL rewriting, and delimiter extraction boundaries and progress.

### Changed

- Refreshed the checked-in `htmlcut-core` semver baseline to the public `v13.0.0` source, dependency graph, vendored selector stack, HTTP charset support, and Rust `1.98` floor, so compatibility checks now compare the next release against the latest published API.
- CLI operation, help, catalog, and schema surfaces now derive from a more explicit canonical contract model for input forms, selection and value modes, conditional output defaults, parameter requirements, cross-parameter constraints, notes, examples, and report command labels, with direct drift checks for every registered surface.
- Content inspection now expresses extraction and reading preferences through named score components and candidate-bias policies for title and primary-heading preservation, link and utility-chrome reduction, content completeness, readable density, stable selectors, ancestor promotion, and deterministic tie-breaking, making the recommendation theory independently testable without changing the public inspection schema.
- Reader-text rendering now exposes and directly verifies the policy boundaries for brief notices, terminal auxiliary sections, ordered and unordered list containers, duplicate heading removal, image-caption context, heading whitespace, table rows, compact utility widgets, and substantive text detection.
- HTTP source-loading policy now names and directly verifies advisory HEAD fallback versus terminal failure, declared content-length exceedance, decoded and preloaded byte limits, and the exact accepted-limit boundaries used by files, URLs, stdin, and in-memory input.
- Bundle-path bookkeeping now uses one component-aware lexical normalization model on Unix and Windows while preserving absolute roots, unresolved parent traversal, and canonicalized existing parents.
- Full mutation campaigns now derive matrix selectors, cache identities, artifact names, expected downloads, and summary rows from one generated shard plan instead of maintaining parallel shard facts in workflow YAML and aggregation logic.

### Fixed

- Scheduled and manually started mutation campaigns now use artifact-safe shard identities, preserve the complete `mutants.out` tree during workflow handoff, run download and exact verification even after shard failure, and reject missing, duplicated, unexpected, malformed, or incomplete shard evidence before aggregation.
- Diff-scoped local mutation runs now stage their input before artifact hygiene cleanup, so unified diffs stored in repository scratch remain available to cargo-mutants and are removed after execution.
- CSS URL, `srcset`, delimiter-pair, and delimiter-markup scanners now enforce bounded work, in-range character boundaries, and strictly advancing cursors, returning the original value or a closed diagnostic instead of allowing malformed traversal state to become an unbounded loop.
- Reader text no longer classifies a notice longer than 420 characters as brief because collection stopped at the same boundary, no longer treats whitespace-only rendering as substantive before a terminal auxiliary section, and searches image-caption context across three actual element ancestors rather than spending depth on non-element nodes.
- Mutation fixtures for local HTTP transport now use bounded waits and small injected limits, so suppressed requests produce immediate deterministic failures instead of campaign timeouts or parser-sized allocations.

## [13.0.0] - 2026-08-25

### Added

- Added `cargo xtask mutants`, a maintained cargo-mutants `27.1.0` gate for first-party HTMLCut runtime code. Pull requests receive focused checks for changed production Rust, while scheduled and manually started Linux campaigns publish complete mutation evidence for maintainers.
- Added durable mutation-run artifacts and a verified aggregate result for full campaigns, so maintainers can review survivor, timeout, and execution evidence separately from rebuildable Cargo compilation caches.
- Added direct public-contract coverage for full-document detection, protecting wrapped document output from future regressions.

### Changed

- Raised HTMLCut's published Rust floor and exact stable toolchain pin to Rust `1.98`/`1.98.0`, and refreshed the compatible Cargo graph, vendored selector stack, contributor QA tools, GitHub Actions pins, and contributor-container image digests.
- Kept the semver compatibility gate active on Rust `1.98` by pinning cargo-semver-checks to its upstream Rustdoc-v60-compatible revision until that support is published on crates.io.
- Refreshed the checked-in `htmlcut-core` semver baseline to `v12.0.1`, so compatibility checks compare against the current public release.
- Long command help now derives typed compatibility rules from the canonical CLI contract, covering match indexes, attributes, TLS CA bundles, output-file restrictions, structured output, and HTML value combinations; it also states explicit stdin, HEAD-first preflight, semantic whitespace, fragment HTML, and JSON failure routing.
- Source reports now define `bytes_read` as accepted UTF-8 bytes after decoding, retain both successful and failed source-loading actions in `load_steps`, and describe inspection root/tag counts as parser-normalized document structure.
- Invoking `htmlcut` without a command now produces a concise usage error and exits with code `2`, while explicit help commands remain successful.

### Fixed

- Contributor-container image pins now retain their multi-platform manifest indexes instead of an AMD64-only child manifest, so Apple-silicon hosts run the native arm64 environment rather than an emulated Linux image.
- Nightly Miri, coverage, and fuzzing preflights now reject a compiler below HTMLCut's published Rust floor before an expensive Cargo build fails, with the exact nightly-refresh repair command.
- Corrected cargo-mutants sharding to cover every zero-based partition and balanced the full campaign with round-robin distribution.
- URL-backed extraction and inspection now resolve relative links against the final redirected GET URL unless an explicit base override is supplied, redact redirected queries in visible metadata, and record GET success only after the response body is usable.
- HTTP sources now decode declared character sets such as `iso-8859-1` with strict byte and decoded-text limits, while local files and stdin remain UTF-8 inputs.
- Source inspection now recognizes bounded long-form opaque `div` shells anchored by meaningful titles and prose, so generated pages do not collapse to a small related-content card.
- First and satisfied nth slice extraction now keep complete earlier pairs when only a trailing later pair is incomplete; `--match single` and `--match all` remain strict.
- `selected-html` now renders its exact selected fragment in HTML output and wrapped bundle output.
- The executable now exits quietly when stdout closes in a normal pipeline, unsupported URI schemes are diagnosed as URL usage errors, selector errors show safe source locations in human output, and empty inspection text identifies parser-normalized structure.

## [12.0.1] - 2026-07-19

### Fixed

- Fixed downstream Cargo resolution of the public HTMLCut Git dependency. The frozen semver baseline now stores its vendored selector/parser manifests inertly, and `cargo xtask` materializes a complete temporary baseline only for semver checks, so downstream builds no longer emit duplicate-package warnings while compatibility checks retain the exact published dependency graph.

## [12.0.0] - 2026-07-19

### Added

- Added plain-text evidence to every CSS-selector selected match: `plain_text_output` preserves the original selected DOM value, and `comparison_plain_text_output` records the detached canonicalized value when applicable; structured output retains original evidence without embedding comparison-only data.

### Changed

- HTMLCut `12.0.0` advances `htmlcut.plan` to version 8, `htmlcut.result` to version 9, and `HTMLCUT_EXTRACTION_SEMANTICS_VERSION` to 4 for the expanded CSS evidence contract; older plan and result revisions are deliberately rejected at this major-version boundary.
- CSS consumers can now choose between semantic rendered `text` and literal descendant `plain_text`: rendered text retains HTML-aware structure, while plain text is available only for CSS selection and carries no markup-derived decoration. Canonicalized CSS projections retain their comparison value separately for either text form.
- Refreshed the maintained dependency graph to current Rust 1.97-compatible releases, including `clap 4.6.2`, `serde 1.0.229`, `thiserror 2.0.19`, and the `xtask` syntax-analysis dependency `syn 3.0.0`. The dependency policy now carries one exact `syn 2.0.119` exception for current upstream proc-macro consumers, with its convergence-based removal trigger recorded alongside the policy.

### Fixed

- Semver-baseline refresh now captures the published vendored selector/parser stack with the tagged `htmlcut-core` source and restores its exact fork identities in the baseline manifest, so compatibility checks compile against the API users actually receive instead of incompatible upstream registry substitutes.
- Maintainer-tool tests, including spawned integration binaries, now isolate their report roots, so retained operational evidence no longer contains fixture-only zero-step failures that can be mistaken for real gate runs.

## [11.0.1] - 2026-07-17

### Added
- Added a fail-closed Rust source-structure quality gate with role-owned cohesion budgets and internal dependency boundaries for every maintained first-party source and test file; `cargo xtask structure report` exposes the measured inventory and `cargo xtask structure check` enforces it independently or as part of the main maintainer and cross-platform Rust gates.

### Changed
- Maintainer gates now emit concise human progress by default or one `htmlcut.gate_run@1` JSON report with `--format json`; each completed run retains ordered command and internal-check evidence, separate stdout/stderr logs, durations, normalized Rust-style warnings, and bounded failure diagnostics under the managed artifact root.
- Artifact hygiene now inventories and budgets retained gate evidence, keeps the 20 most recent completed reports, and removes those rebuildable reports only through `cargo xtask hygiene clean --mode rebuildable`.
- Release closeout now requires the full maintainer gate after committing the refreshed semver baseline and before its direct `main` push, so the published closeout state is verified rather than relying on a conditional prose instruction that followed an earlier push command.
- Invalid CSS selector errors now validate the exact safe message and carry a closed, one-based source position plus an HTMLCut-owned parse-error class in both the diagnostic and error-detail carriers; the two copies must agree exactly.

### Fixed
- Quiet maintainer-command execution now preserves both output streams and reveals bounded diagnostics when a command fails instead of discarding the information needed to diagnose the gate.
- Cross-platform maintainer CI now excludes Unix-only artifact-permission regressions from Windows builds, keeping strict warnings-as-errors verification portable.

## [11.0.0] - 2026-07-15

### Added
- Added validator-grade `htmlcut.plan@7` and `htmlcut.result@7` JSON Schema exports for the DOM-canonicalization and evidence-boundary rules that standard JSON Schema can express; runtime validation continues to enforce cross-field equality and canonical digest invariants.

### Changed

## [10.3.1] - 2026-07-15

### Fixed

## [10.3.0] - 2026-07-15

### Changed
- Raised every shipped crate's published Rust floor and the pinned stable toolchain to Rust `1.97`/`1.97.0`; refreshed the Cargo graph, QA tools, and immutable GitHub Actions pins.
- Release closeout now says the quiet but required sequencing step explicitly: when the session itself changes maintainer tooling or release docs after publication, commit the refreshed `semver-baseline/htmlcut-core` snapshot first and rerun the full maintainer gate from that committed `main` tree, because `cargo xtask check` intentionally rejects a dirty checked-in semver baseline.
- Release publication now uses annotated tags pinned to the merged `origin/main` commit, and post-tag reruns derive their version and asset inventory from the immutable tagged manifest rather than from potentially newer `main` release tooling.

### Fixed
- `cargo xtask refresh-semver-baseline --git-ref ...` now rewrites the released workspace's vendored selector/parser dependency aliases back to registry coordinates before packaging the checked-in baseline snapshot, so post-release semver closeout works even though downstream git/path consumers intentionally ship the patched `htmlcut-*` crates instead of root-only patch overrides.

## [10.2.0] - 2026-05-19

### Changed
- HTMLCut now vendors the full downstream-safe selector/parser stack under `patches/rust/` (`scraper`, `selectors`, `html5ever`, `markup5ever`, `servo_arc`, and `tendril`) so git/path consumers inherit the same strict-provenance dependency graph that `htmlcut-core` verifies locally instead of relying on root-only `[patch.crates-io]` overrides that downstream Cargo builds do not see.
- The vendored runtime stack now trims upstream-only cargo surfaces that HTMLCut does not ship (`selectors` bench/shared-memory hooks and `servo_arc` Gecko refcount logging), so the maintained `--all-features` gate, doctests, and downstream consumers all verify the same supported dependency contract instead of accidentally exercising integration-only feature flags.
- Release preflight now states the missing but required maintainer step explicitly: if the version-bearing release surface changes after the first gate pass, rerun the full gate before cutting or pushing the release branch so the shipped candidate is the exact verified tree.

### Fixed
- `cargo xtask refresh-semver-baseline` now packages the published snapshot into an explicit temp-owned Cargo target/build root instead of assuming `snapshot/target/package`, so release closeout works correctly even when the released tree carries repo-owned Cargo artifact layout settings or the operator has ambient Cargo artifact overrides.
- The ordinary maintainer and cross-platform CI Rust gates no longer inject `CC=clang CXX=clang++` into every Cargo command, so Windows CI keeps using its native MSVC toolchain for normal builds while the dedicated LLVM-backed coverage and fuzz flows retain the explicit clang override they actually need.
- `cargo xtask miri` now proves both selector validation and delimiter slice extraction, including document-title parsing on the slice path, and `cargo xtask outdated-check` now rewrites the repo-owned vendored selector/parser dependencies back to registry coordinates inside its temporary workspace so dependency-freshness checks keep working after the downstream-safe stack moved out of root-only patch tables.
- `ParsedDocument` and `ParseDocumentResult` now preserve their historical unwind-safety contract explicitly, so the downstream-safe vendored parser stack does not force a semver-breaking change onto the public `parse_document` wrapper types.

## [10.1.0] - 2026-05-17

### Changed
- Tightened the maintainer release protocol so release PR merge handoff no longer relies on `gh pr merge --delete-branch` from a disposable checked-out release worktree, avoiding false local merge-failure reports after a successful remote merge and branch deletion.
- Promoted build-artifact hygiene to a first-class maintained system: Cargo now routes normal workspace artifacts outside the repo root through committed `build.target-dir` and `build.build-dir` ownership, `cargo xtask` gained `hygiene report|verify|clean` subcommands, the maintainer Rust gates now enforce repo-local artifact hygiene before and after the command plan, coverage now uses separate sibling managed roots instead of nesting inside the main Cargo trees, hygiene reports count unique artifact bytes without double-counting diagnostic aggregates, nested `cargo llvm-cov` worktrees are tagged and verified as managed coverage artifacts too, ambient caller Cargo env no longer overrides the repo-owned artifact layout truth, and the docs/devcontainer helpers now describe and honor the same artifact policy.
- HTMLCut now canonically vendors the unreleased `servo_arc 0.4.3` and `tendril 0.5.0` selector and parser-stack safety fixes inside `patches/rust`, `cargo xtask` gained a maintained strict-provenance `miri` command plus a selector-safety Miri proof inside the main `check` gate, and the contributor/devcontainer bootstrap now installs and validates the nightly `miri` and `rust-src` components as part of the repository-owned maintainer toolchain contract.
- The document text renderer now lives behind an explicit `document::text` subsystem with shared structural vocabularies plus a dedicated reader-cleanup policy layer, and the CLI now exposes in-memory HTML as a first-class `--input-html <HTML>` source instead of forcing literal-source workflows through stdin.
- `cargo xtask check` now treats the final coverage pass as the canonical maintained Rust package execution owner, so `xtask`, `htmlcut-core`, `htmlcut-cli`, and `htmlcut-tempdir` test targets run once under coverage instead of being replayed earlier in the gate and then rerun again for scoring.
- The coverage gate now distinguishes declarative Rust sources from executable modules by parsing tracked file shape, so module routers and constant vocabulary files remain part of the maintained source inventory without being falsely reported as missing executable coverage.
- `cargo xtask check` now mirrors the raw contributor-devcontainer validator automatically when the current branch differs from `origin/main` under the devcontainer gate's watched paths, so local maintainer verification catches contributor-container regressions before PR CI does while `./scripts/devcontainer-check.sh` remains the dedicated full host-side container proof.

### Fixed
- The shipped selector-validation and selector-execution path no longer relies on the known Miri provenance failures in upstream `servo_arc 0.4.3` and `tendril 0.5.0`, the maintained proof now runs under strict provenance, and `NOTICE` now reflects the local patched dependencies truthfully instead of listing `servo_arc` under the MPL-only Servo crates.
- Standalone release packaging now resolves compiled binaries from Cargo's canonical target directory instead of hardcoding repo-local `target/` paths, so the release smoke matrix stays in lockstep with the managed artifact-root contract, the Windows cross-platform Rust gate no longer trips over Unix-only hygiene test helpers, and the repo-owned `./scripts/xtask.sh` stable launcher now builds `xtask`, copies the host binary outside the mutable Cargo artifact roots, and runs that temporary copy so Windows does not deadlock on a live `xtask.exe` file lock.
- Text extraction for explicit selections no longer discards the selected root merely because its tag, role, or class looks like utility chrome, so `select` and `slice` now return readable text for intentionally selected fragments such as status or pricing blocks while preserving reader-cleanup behavior for descendants and whole-document review.
- The contributor devcontainer bootstrap no longer fails when one sourced shell helper inherits readonly `script_dir` or `repo_root` bindings from another, because the shared Rust tooling helper now keeps its internal path state namespaced instead of colliding with caller shell locals during release and CI validation, and the bootstrap now retries transient Rustup network failures instead of treating one dropped TLS connection as a hard gate failure.
- The contributor devcontainer maintainer gate now keeps `cargo xtask` on the same cache-root contract as the surrounding container shell: explicit `CARGO_TARGET_DIR` and `CARGO_BUILD_BUILD_DIR` overrides from the container entrypoint now win over the repo-default sibling artifact layout, so the strict-provenance Miri preflight no longer falls back to an unwritable sibling root during release and CI container runs.
- The contributor devcontainer release gate now survives single-ref and shallow CI checkouts cleanly: the watched-path probe falls back to `HEAD` when `origin/main` is absent locally, and the shared shell helpers no longer trip ShellCheck on their Cargo-metadata fallback path during the maintainer gate. The `xtask` command-execution proofs now run against isolated managed test artifact roots instead of assuming the repo's sibling cache root is writable, so contributor CI and local maintainer runs verify the same artifact-layout contract.

## [10.0.0] - 2026-05-14

### Changed
- Promoted the workspace and current unpublished contract line to `10.0.0` because the request and runtime boundary cleanups in this development line intentionally break the published `9.0.0` surface and therefore require a new major release identity.
- Bumped the request-side public contract to `htmlcut.extraction_definition@4` and core request spec version `7`, made persisted request identities explicit and mandatory, and rewrote slice request documents to carry a nested `request.extraction.pattern` object instead of the older flatter boundary layout.
- Refined release closeout guidance so overlapping Dependabot PRs that touch the same write set are consolidated through one maintainer-owned `main` update instead of churny sequential merges that immediately put sibling branches behind.
- Updated the workspace dependency graph to `assert_cmd 2.2.2` and `scraper 0.27.0` after the `9.0.0` publication, keeping post-release `main` aligned with the reviewed Dependabot payloads without leaving superseded bot branches open.
- Refreshed the checked-in `semver-baseline/htmlcut-core` snapshot from the published `v9.0.0` tag so future API comparisons use the actual released 9.0.0 surface and its recorded provenance.
- Reworked the CLI help and discovery presentation so long help stays grammar-first with examples after the option surface, and `catalog` / `schema` now group discovery filters under explicit filter headings instead of burying them under filesystem-output controls.

### Fixed
- Reusable request files now form one strict closed loop: emitted request files replay through the same maintained schema, legacy slice `include_start` / `include_end` booleans are rejected instead of being silently ignored, and request-file emission refuses URL inputs that would persist userinfo, query strings, or fragments.
- Exported request schemas are now feature-stable across `http-client` builds, no-HTTP builds reject URL execution at the capability boundary instead of at the schema boundary, and public display/result URLs only allow the explicit `?[redacted]` query marker in serialized artifacts.
- Help text, contract metadata, and CLI docs now describe bundle output truthfully: extraction bundles write `selection.json`, `selection.html`, `selection.txt`, and `report.json`, and each command family scopes `--overwrite` to the writable targets that command actually owns instead of claiming unrelated request-file or bundle surfaces.
- `inspect source` now demotes broad wrappers that preserve nearly all text while adding large heading-only shells, so wiki and documentation pages promote the real article body ahead of repository or page chrome in both extraction and reading suggestions.
- The getting-started guide now states that `inspect select` and `inspect slice` default to human-readable text previews and require `--output json` for structured preview reports, keeping the published quick-start flow aligned with the actual CLI surface.

## [9.0.0] - 2026-05-13

### Changed
- Promoted the workspace and published contract surface to `9.0.0` because this release makes intentional hard breaks across `htmlcut-core`, the CLI request/output vocabulary in pursuit of a cleaner public model.
- Hardened the core request/runtime contract around explicit validated boundary types: reusable extraction-definition files and exported schemas now flow through a dedicated `htmlcut_core::wire::v1` document layer, slice requests serialize named `boundary_retention` modes, slice HTML outputs distinguish `selected-html` from true `inner-html`, and runtime options now use validated non-zero byte/timeout wrappers plus an explicit TLS trust policy.
- Consolidated repository toolchain ownership so `rust-toolchain.toml` owns the exact stable pin, `[workspace.package] rust-version` carries the published compatibility floor, the contributor bootstrap scripts expose that toolchain contract canonically, and cross-platform CI now runs a shared `cargo xtask ci-rust-gate` plan instead of maintaining a second hard-coded Rust gate in GitHub Actions.
- Consolidated the full `htmlcut-core` example and extraction suites into the crate's in-library all-features test harness and taught the maintained Rust gates to verify that surface through `cargo test -p htmlcut-core --lib --all-features --locked`, eliminating pathological macOS startup/discovery overhead from standalone core test binaries.
- Reworked the CLI help and discovery surfaces so grammar comes first and operator guidance comes second: short `-h` output now stays concise, long `--help` output carries examples plus an explicit operator guide, `inspect` previews share the same value-mode vocabulary as final extraction, and `catalog` / `schema` text now use public contract-family labels instead of leaking internal Rust type or module spellings.
- Rewrote the root README in direct onboarding language, replaced metaphor-heavy reusable-request wording with literal command guidance, linked the storefront README to the complete `docs/README.md` documentation index, and tightened the docs contract so that index must keep covering every maintained Markdown document under `docs/`.

### Fixed
- Core URL handling now rejects non-HTTP schemes and credential-bearing userinfo at the typed boundary, redacts URL display values in diagnostics and serialized metadata, leaves `effective_base_url` absent until document parsing actually resolves it, and enforces local-file size limits on the same open handle that is read.
- Selector extraction no longer re-runs selectors after URL rewriting, HTML/CSS URL rewriting now covers supported HTML URL-bearing attributes plus CSS `url(...)` and quoted `@import` references, attribute extraction canonicalizes HTML attribute names, CLI JSON parse failures no longer guess the wrong command label from raw argv, and the rendered-whitespace contract is now named and documented truthfully.
- Maintainer tooling now parses workspace/toolchain TOML with typed deserializers, `xtask` uses a typed error surface, crates that do not require unsafe code now forbid it explicitly, and the contributor cargo-tool installer fails fast on missing macOS `pkgconf` / `openssl@3` prerequisites instead of aborting deep inside a native dependency build. The semver-baseline refresh path now also writes `semver-baseline/htmlcut-core/BASELINE.toml` so the checked-in API snapshot records its published Git ref and packaged crate version.
- The maintained Rust gate now runs the full `htmlcut-cli` package suite through package-level `cargo test` instead of `cargo nextest`, eliminating nondeterministic macOS hangs in CLI test enumeration while preserving the same strict package-level verification surface.
- CLI success paths now confirm written artifacts instead of ending in silent file-only success, `inspect source --output text` no longer drags DOM-path noise into selector and link previews, request-file previews honor the saved value mode instead of silently forcing `structured`, and preview parameter inventories now group value-shaping flags under extraction semantics instead of mislabeling them as selection controls.
- Plain-text rendering now resolves displayed link destinations to absolute URLs whenever an effective base is known, strips inline citation/backreference noise, and replaces hidden MathML fallback junk with cleaner reader text so live article extraction is more portable and readable.
- `inspect source` now promotes precise reading descendants over broader wrappers when the outer container mostly adds chrome links, which fixes real-world pages such as Wikipedia articles and GitHub wiki layouts where narrower content roots were being buried under shell selectors.
- Verbose stderr for successful extraction and inspection runs now includes selected-match context, effective-base reporting, and source-load stage traces at the first verbose level instead of a lone summary line.
- Bundle `report.json` artifacts now omit duplicate per-match `html` and `text` sidecar payloads because those bodies already live in `selection.html` and `selection.txt`, substantially shrinking forensic bundles without dropping the canonical extracted value or match metadata.
- Reader-text extraction now suppresses empty decorative list bullets and collapses immediately repeated adjacent headings, which cleans up duplicated mobile/desktop promo shells and empty marketing-card scaffolding on complex live product pages.

## [8.0.0] - 2026-05-05

### Fixed
- `inspect source` now reports truthful body-text character counts, samples headings and link previews across the ranked content-root candidates instead of relying on one candidate rank, and no longer lets `data-*` metadata or editability markers suppress real headings in rendered text.
- Bundled `selection.html` wrappers now inherit a discovered source language instead of hardcoding `lang="en"`, the maintainer gate now fails fast if `semver-baseline/htmlcut-core` is dirty, and the saved-request examples now distinguish request contracts from replayed output filenames so the CLI help/docs stop implying a mismatched `links.json` flow.
- CLI parse errors now preserve the actionable clap detail instead of truncating required-argument failures down to a pathless headline, `inspect select --output text` and `inspect slice --output text` now keep multiline preview structure so heading/list noise is visible before extraction, and the help/docs surfaces now teach that HTML output preserves the selected fragment rather than sanitizing it.
- Plain-text rendering now keeps table captions with their tables and drops more auxiliary footer chrome such as print-footers and support-bridge prompts from saved text output.
- `--output text`, `--output-file`, and bundled `selection.txt` artifacts now render HTML-valued extractions into readable plain text instead of dumping raw markup, so one extraction can produce both a faithful saved HTML fragment and a usable human text companion.
- Path-gated the `contributor-devcontainer` CI job so it fires only when devcontainer-relevant files actually change (`.devcontainer/`, the devcontainer lifecycle scripts, or `check.sh`); non-devcontainer PRs now skip the full Docker build-and-run cycle entirely, reducing typical PR wall-clock time significantly.
- Added a `devcontainer-changes` detection job that computes a git diff of the PR's changed files against the devcontainer trigger paths before the gate is evaluated; the aggregate `Check` required-status job now uses `if: always()` with explicit `${{ toJSON(needs.*.result) }}` failure detection so a correctly skipped `contributor-devcontainer` gate does not prevent `Check` from being reported or block merge — only a failed or cancelled gate prevents success.
- Raised the cross-platform Rust gate timeout budget to `150` minutes for Windows and `30` minutes for macOS so the Windows required-check lane can finish a cold `cargo nextest` build, dependency-policy check, and semver verification without expiring mid-run.
- Added a Windows Defender exclusion for the Cargo `target/` directory in `cross-platform-rust-gate` before any Cargo operations begin, eliminating antivirus scan overhead that otherwise scans every file write during compilation.
- Added a per-platform cache key (`cross-platform-${{ matrix.id }}`) to `Swatinem/rust-cache` in `cross-platform-rust-gate` so macOS and Windows build caches do not collide.
- Added `workflow_dispatch:` to the CI trigger so maintainers can manually rerun the aggregate `Check` against a branch when GitHub fails to attach the `pull_request` workflow on the initial PR open.
- Fixed Bash-4-only `mapfile` usage in `scripts/validate-devcontainer.sh` so the devcontainer validator runs correctly under stock macOS `/bin/bash` as well as GNU Bash installs.
- `./scripts/devcontainer-check.sh` now routes Cargo build artifacts into the contributor cache mount, mounts Git worktree metadata into release worktrees, and marks `/workspaces/htmlcut` as a safe Git directory before running `./check.sh`, so the non-root contributor container can complete the full maintainer gate in CI instead of failing on read-only target paths or Git ownership checks.
- CLI tests that exercise parentless output paths and bundle-path canonicalization now serialize working-directory changes through one shared guard and stage those writes inside tempdirs, so the contributor devcontainer gate no longer depends on the repository root being writable.
- `cargo xtask check` now fans the full Rust test gate out by package and discovered CLI test targets instead of invoking one workspace-wide `cargo nextest` inventory pass that can stall late in the maintainer gate on macOS.
- The maintainer release protocol now requires rerunning the full local gate from the `release/X.Y.Z` worktree before pushing any release-only follow-up fix discovered by CI, so the shipped release branch is revalidated on the exact branch payload instead of only on the original prep checkout.

### Changed
- Promoted the workspace to `8.0.0` because this slice intentionally breaks public `htmlcut-core` contracts: `ContractValueError` gains an explicit whitespace-rejection variant and `SchemaStability::Frozen` is removed from the live schema surface.
- The generic extraction contract now treats rendering as an output concern rather than a request sidecar: `ExtractionRequest` carries `output.rendering`, reusable extraction-definition files are now `htmlcut.extraction_definition@2`, and the generic request/result/report families advance to `htmlcut.extraction_request@5`, `htmlcut.extraction_result@6`, and `htmlcut.extraction_report@6`.
- `inspect source` now publishes two selector families instead of one ambiguous `content_candidates` list: `extraction_candidates` for cleaner saved fragments and `reading_candidates` for title-preserving review. The source-inspection schema families advance to `htmlcut.source_inspection_result@5` and `htmlcut.source_inspection_report@5`.
- The schema and operation registries now use static slice inventories instead of heap-backed lazy vectors, and `cargo xtask check` runs its preflight Rust test subsets through `cargo nextest` instead of mixing test runners inside one workspace gate.
- Raised the declared workspace dependency floors to `clap 4.6.1` and `schemars 1.2.1`, matching the maintained lockfile and the versions exercised by the current gate.
- HTMLCut-owned HTTPS loading now uses the bundled `webpki-roots` trust set instead of the `platform-verifier` stack, removing a transitive dependency split that the maintained dependency policy rejects.

### Fixed
- URL HEAD-first preflight no longer retries GET after a hard connection failure, now accepts `text/xhtml+xml` as HTML, and the docs/help surfaces describe the narrower fallback behavior accurately.
- Slice markup warnings now use a quote-aware markup scanner instead of raw character backtracking, selector validation preserves parser error details, whitespace-padded attribute names fail validation up front, and stream size limits stop at the configured byte cap.
- CLI output/request-file/bundle flows now preserve diagnostics when file writes fail, bundle reports resolve fresh artifact paths to canonical absolute locations, and request-file writes no longer duplicate an incomplete second overwrite-policy check at the write site. Bundle-path fallback resolution now also normalizes `.` and `..` segments consistently across platforms, including Windows temp directories.
- `meta refresh` URL rewriting no longer reformats separators, and source-load failure metadata no longer pays an unnecessary heap allocation hop.
- Plain-text HTML rendering now preserves heading delineation, inline link targets, and nested-list indentation, and opt-in URL rewriting keeps empty self-links unchanged instead of forcing them to resolve against the page URL. Inspection now ignores empty headings while preserving accordion or button-backed heading titles, and structured text output renders table rows plus compact label-value rows as readable plain text instead of flattening them into loose paragraphs.
- `inspect source` now suggests likely content-root selectors, prioritizes sampled headings and link previews from the strongest content candidate on noisy pages, hides placeholder `#` and `javascript:` anchors from plain-text output, and the CLI help surface now teaches that `--output none` requires `--bundle`.
- Content-candidate ranking now prefers stable structural selectors over brittle exact-path fallbacks, recognizes title-bearing wrappers without regressing inner-article pages, and plain text rendering drops more utility chrome on noisy pages while preserving nested heading wrappers such as `<h1><div><div>…`.

## [7.0.0] - 2026-05-01

### Changed
- Promoted the workspace to `7.0.0` after removing the public `htmlcut_core::cli_contract` namespace and making `htmlcut_cli::contract` the sole maintained Rust surface for CLI command contracts, help documents, and command/help discovery helpers.
- `htmlcut-core` now owns only the generic operation catalog and execution contracts; `htmlcut-cli` owns the CLI command/help contract registry, packaged release README generation, and the release smoke flow that exercises one real extraction-plus-request replay from the shipped archive.
- Added a first-class contributor devcontainer on Ubuntu `24.04`, with committed lifecycle scripts that repair named Rust/Cargo cache volumes, bootstrap the pinned Rust toolchains and maintainer QA commands on first create, validate the real devcontainer-client path, and document the container workflow as the preferred contributor path.
- The canonical Linux maintainer gate now runs through that committed contributor devcontainer via a host-side `./scripts/devcontainer-check.sh` entrypoint instead of a second host-native Linux Rust gate.

### Fixed
- The docs contract now honors the repository rule that the root `README.md` is not AFAD-managed, so the root README remains in the maintained docs set for links/examples without being forced to carry AFAD metadata the repository explicitly forbids.
- Operation-ID documentation lint no longer hardcodes the current operation family matrix just to recognize valid catalog entries, and the coverage/reporting docs now describe the curated tracked executable module set honestly instead of overstating the covered surface.
- `cargo xtask --help` now prints a fuzz-smoke example target that belongs to the maintained inventory, the help tests validate those example commands against the live parser surface, invalid fuzz-target errors now fail before tool-preflight checks on every runner, and the release-preflight guide plus docs-test fixtures no longer teach the removed root-README metadata contract.
- The contributor devcontainer validation and bootstrap scripts now emit explicit phase progress, including Rust toolchain and cargo QA tool installation milestones, and CI now reuses the same named contributor volumes across validation and the full maintainer gate while skipping raw-image help probes that `./scripts/devcontainer-check.sh` already proves, so release-time container checks do not pay two unrelated cold-bootstrap costs or duplicate raw contributor-image command compiles.
- Repo-root `cargo run -- ...` now resolves to the public `htmlcut` CLI, `xtask` prints readable non-clap failures without Rust debug quoting, and the help/docs surfaces teach the hard-break overwrite rule for request files, output files, and bundle directories.
- The repo-root `./check.sh` entrypoint now shows Cargo compile progress instead of hiding startup work behind `--quiet`, so first-run maintainer gates and the contributor devcontainer path are observable while they warm a fresh build cache.
- The root README now renders its storefront artwork from the tagged tree rather than loading it from the moving `main` branch, so historical tag views keep their own release-facing art.
- The release preflight guide now pushes `release/X.Y.Z` without `-u`, so the disposable release worktree does not need to mutate the shared repository config just to publish the release branch.
- HTMLCut now refuses to replace existing `--emit-request-file`, `--output-file`, or `--bundle` targets unless `--overwrite` is explicit, while keeping parent-directory creation automatic for fresh paths.
- Contributor-container validation no longer depends on Docker access from inside the contributor shell, so the Ubuntu `24.04` devcontainer now follows a cleaner host-Docker/container-Rust split without mounted-socket permission failures.
- Contributor cargo-tool bootstrap now reads Cargo install metadata before probing binaries, so already-correct QA tool installs are reused on later devcontainer starts instead of being rebuilt unnecessarily.
- CI now validates the committed contributor devcontainer as its own job before the aggregate `Check` result reports success, and that Linux job now runs the full maintainer gate through the committed container instead of duplicating a separate host-native Rust path.

## [6.0.0] - 2026-04-29

### Changed
- Structured CLI failures emitted on the JSON path now use a first-class `htmlcut.error_report` schema, and the published `htmlcut_cli` Rust surface now exports first-class `CliErrorCode` / `ErrorReportCode` types plus the error-report structs and schema constants alongside the existing command-report types.
- Source loading now exposes an explicit `--fetch-connect-timeout-ms` contract alongside the overall `--fetch-timeout-ms` budget instead of hiding a hardcoded 5-second connect ceiling under the total timeout flag.
- Operation catalog entries, CLI command contracts, and CLI help documents now derive from one canonical core-owned operation surface spec instead of three manually synchronized registries.
- The public schema registry now materializes JSON Schema documents through typed `SchemaExportError` results instead of aborting on serialization failures.
- Promoted the workspace to `6.0.0` to reflect the intentional `htmlcut-core` contract changes in diagnostic typing, and regex/default contract cleanup.

### Fixed
- Corrected byte-size rendering and CLI/docs unit labels to use IEC `KiB`/`MiB`/`GiB`, removed the no-op default regex `u` flag from the core pipeline, and refreshed the maintained docs around those public contracts.
- Selector extraction now rewrites URLs from one cloned parsed DOM instead of reparsing inner and outer HTML per selected match, the core/CLI catalog metadata gains live drift assertions for `rust_shape`/surface strings, and `cargo xtask check` now includes `cargo doc --workspace --no-deps` so broken public docs fail the maintainer gate.
- Ordered-list text extraction now preserves real list numbering including `start` / `reversed` / `li[value]` semantics, selector text extraction now preserves selected-node `img[alt]` and preformatted whitespace, slice extraction no longer parses a selected fragment just to emit `inner-html`, and JSON CLI error reports now carry typed code fields plus any captured `source_load_steps` trace.
- Core rendering no longer rescans or reallocates whole output buffers just to decide spacing or trim trailing blank lines, slice-match construction no longer relies on `expect(...)` panics for value/output invariants.
- File and URL source loaders now take typed inputs from the dispatcher instead of relying on runtime `unreachable!` checks, schema-catalog validation now reports unknown schema refs instead of panicking, HTTP URL loading now caps the connect phase separately inside the existing fetch timeout budget, and the macOS/Windows CI gate now runs dependency freshness, advisory, and policy checks alongside formatting, clippy, and tests.
- Invalid selector and slice requests now fail during request validation before any source I/O or document parsing, and delimiter-pattern compilation is reused across the later extraction phase instead of being rediscovered only after the source is loaded.
- The maintained `cargo xtask` entrypoint and every executable release helper script now explain themselves through `--help`, the canonical `scripts/release-targets.sh` registry is directly inspectable from the shell, and the runnable namespace core example now prints a compact JSON summary instead of exiting silently.
- CLI JSON/report/request rendering now returns structured internal errors instead of aborting on serialization, slice-preview range formatting no longer reasserts required metadata with `expect(...)`, and the exported operation/schema registries now avoid production drift panics by deriving metadata from their maintained owners instead of runtime assertion shims.
- The release preflight and closeout guides now recognize GitHub CLI's current Dependabot author identity surface (`app/dependabot` as well as `dependabot[bot]`), so post-release dependency hygiene matches the live GitHub metadata instead of a stale login spelling.
- Release packaging and smoke helpers now keep their temporary staging roots alive for the full script lifetime, so standalone macOS release builds no longer abort after writing the artifact during the release-target smoke gate.
- Maintained CI now retries Rustup toolchain and target installation in the Rust and release-target smoke jobs, so transient upstream DNS/download failures no longer derail an otherwise healthy release candidate.
- The maintainer release registry helpers now normalize canonical shell-script paths before they source `scripts/release-targets.sh` through Bash, so temporary release-doc validation repos and the Windows cross-platform gate use the same release-target registry behavior instead of diverging on native `D:\\...` paths.
- Release-helper shell failures now report captured stderr in `xtask`, and the maintained Windows release gate no longer depends on a duplicate temp-repo shell-smoke that overlapped the stronger canonical registry coverage already present in the release test suite.
- Release tooling now normalizes Windows-style script paths before Bash sources the canonical release registry or sibling shell helpers, and docs-contract inventory checks now normalize repo-relative Markdown paths to forward slashes so temporary validation repos and Windows CI enforce the same release/documentation contract as Unix.

## [5.0.0] - 2026-04-24

### Changed
- Tightened the public `htmlcut_cli::run` library contract to return `std::io::Result<i32>`, updated the binary and maintainer tooling to surface writer failures explicitly, and revised the maintained CLI-library docs so broken pipes and other output-sink failures are no longer treated as silent success cases.
- Replaced the maintainer gate's filesystem-first inventory lookups with one maintained Git-backed worktree inventory for Markdown docs, shell scripts, and tracked coverage sources, removed the local-only ignore rule for the repository-root `AGENTS.md`, and added canonical metadata so the agent entry protocol is validated like the rest of the maintainer docs surface.
- Split the checked-in libFuzzer targets into a finite default Cargo mode plus an explicit `fuzzing` harness mode, updated `cargo xtask check`, `cargo xtask fuzz-smoke`, and the public maintainer docs around that contract, and synchronized the docs metadata gate with the canonical AFAD protocol version instead of a stale hardcoded literal.
- Made the repository-root `AGENTS.md` and the `.codex/` maintainer protocol directory explicit Git-tracked surfaces while keeping them out of shipped source archives through canonical `.gitattributes` `export-ignore` rules, and documented that archive contract in the release publishing guide.
- Narrowed the public `htmlcut-core` surface so CLI help documents, command registries, and related contract types now live under the explicit `htmlcut_core::cli_contract` namespace instead of being re-exported from the crate root, and promoted the workspace to `5.0.0` to reflect those intentional breaking changes.
- Made built-in HTTP(S) loading an explicit `htmlcut-core/http-client` feature, kept the published CLI opted in by default, and added a default-feature-free core test gate so fetch-free embedders keep a small dependency graph and a verified failure mode for URL requests.

### Fixed
- Catalog, schema, and inspection output modes now use a dedicated text/json-only type instead of relying on parser filtering plus `unreachable!` panic guardrails for impossible `html`/`none` variants.
- Broad verification commands such as `cargo test --workspace --all-targets --locked` now stay finite even with the maintained fuzz package in the workspace, while live fuzz-smoke and explicit fuzz compile-smoke still exercise the real libFuzzer harnesses.
- HEAD-first URL loading now treats GET as authoritative whenever HEAD fails or returns a non-success status, so HTMLCut no longer rejects servers that serve the page correctly but send `403` or similar responses to `HEAD`.
- The docs-contract parser now reports malformed `htmlcut inspect` examples as normal lint errors instead of panicking inside `xtask`.

## [4.4.1] - 2026-04-23

### Changed
- Tightened the maintainer release protocol so post-merge and closeout sync steps use explicit `git fetch ...` plus `git merge --ff-only origin/main` instead of implicit `git pull`, documented the required `main` branch-ownership handoff when a disposable release worktree is used, and added explicit cleanup for stale `release-prep/X.Y.Z` branches after the shipped history absorbs them.
- Filled the remaining documentation gaps around workspace topology and publication metadata by adding dedicated maintained guides for the `htmlcut_cli` library surface and the internal `htmlcut_tempdir` helper crate, plus explicit release-doc coverage for GitHub build-provenance attestations alongside the downloadable asset inventory.
- Recut the root `htmlcut --help` experience around a single-sourced package banner, workflow-first guidance, and reusable-request examples, while promoting the polished `HTMLCut` display name across human-facing version, catalog, and schema text banners without changing the machine JSON `tool` field. Restored clap's `help` subcommand and limited `--version` to top-level use.
- Corrected the standalone-package release smoke script and the maintainer publishing protocol to verify the canonical `HTMLCut X.Y.Z` first version line, and added release-doc plus release-script regression tests so future help/version banner changes cannot silently break tag publication.

## [4.4.0] - 2026-04-23

### Changed
- Moved the checked-in `fuzz/` package into the main Cargo workspace, restored one shared `Cargo.lock`, and re-enabled root Cargo Dependabot updates now that the maintained libFuzzer targets no longer live behind a second lockfile and duplicate maintenance gates.
- Expanded the maintained `cargo deny` license allowlist to include `NCSA`, which keeps the first-class `libfuzzer-sys` workspace dependency enforceable by policy instead of having to hide fuzzing from the normal dependency gate.
- Localized the LLVM compiler requirement to the maintained `cargo xtask coverage` and `cargo xtask fuzz-smoke` flows, replacing the old repo-wide `CC=clang` override with explicit clang/clang++ preflight checks plus per-command toolchain injection where it is actually needed.
- Broke up the remaining core help-contract, slice-extraction, and oversized CLI contract-test god-files into focused modules so command help ownership, delimiter extraction, adapter compilation/projection/error mapping, and contract assertions no longer share multi-responsibility files.
- Broke up the remaining maintainer docs-contract runner, coverage gate, and CLI help-rendering god-files into focused modules so example parsing/runtime checks, coverage command/report/file tracking, and help caching/rendering no longer share single mixed-responsibility files.
- Broke the remaining `xtask` command-execution/preflight seam and oversized CLI preparation construction test into focused modules, so maintainer command launching, prerequisite detection, and raw-argv/builder/rendering assertions no longer live in mixed-responsibility files.
- Broke the remaining `xtask` gate-plan seam, CLI extraction-preparation seam, and CLI discovery rendering seam into focused modules, so gate assembly/path resolution/semver helpers, preview vs extraction preparation, and catalog vs schema text rendering no longer share mixed-responsibility files.
- Broke the remaining oversized CLI rendering, execution-path, request-file-builder, inspect, and parity test seams into focused modules, so rendering coverage, request-file loading/preparation, preview/error integration flows, and core-vs-CLI parity matrices no longer hide unrelated assertions inside a handful of monolithic test files.
- Replaced the generic CLI help-cache dispatchers and the empty `xtask::coverage` re-export shell with explicit façade accessors, so impossible `document.parse` help paths and zero-line module glue no longer survive inside the maintained public helper layer.
- Tightened the maintainer docs contract so `PATENTS.md` must stay aligned with the live `deny.toml` license allowlist, documented the actual docs-contract scope as “all maintained public Markdown except changelog,” and updated the release preflight guide to match the live GitHub conversation-resolution branch-protection rule.
- Default repository search now excludes the frozen `semver-baseline/` snapshot through `.ignore`, so normal symbol search stays on the maintained live tree unless a maintainer explicitly opts into baseline inspection.
- Added a maintained `cli_parse_error_surface` libFuzzer target plus balanced checked-in seeds so short fuzz-smoke runs cover the raw-argv error-format seam that previously drifted.

### Fixed
- Concrete fenced `htmlcut ...` examples in the maintained Markdown docs are now executed inside a fixture-backed temp sandbox instead of only being shell-split and clap-parsed, so broken request-file/output-file flows and other non-runnable examples now fail the docs contract.
- Missing-argument CLI parse failures no longer switch to JSON just because a positional token is literally named `inspect`; only the real parsed inspect command path or an explicit structured output request can opt those failures into JSON formatting.
- Root README quick-start examples now start from an explicit demo page, and the documented request-file/output-file CLI flows are covered by integration smoke so those concrete examples stay runnable instead of only parsing.
- The Windows standalone ZIP PowerShell packaging fallback now writes forward-slash archive entry names instead of backslash-separated members, so future published ZIPs unpack cleanly with standard ZIP tooling outside Windows as well as with `Expand-Archive`.
- The Windows standalone ZIP PowerShell packaging fallback now preloads both compression assemblies before it opens the archive, so the native Windows release-target smoke job no longer fails on missing `ZipArchiveMode` type resolution during packaging.
- Windows standalone packaging and smoke verification now normalize temporary paths through the runner's real temp root and prefer bash-native ZIP extractors before the PowerShell fallback, so the Windows CI smoke job no longer depends on raw `/tmp` handling or `Expand-Archive` path translation matching Git Bash's extracted-package lookup.
- Repaired the shared release-shell helpers so `scripts/publish-github-release.sh` and related maintainer scripts no longer trip over caller-owned `readonly` variables when they resolve the repo root, workspace version, or release tag; the `xtask` release test suite now includes a regression smoke that exercises those helpers under the same readonly naming pattern that broke the `v4.3.0` publication job.
- `cargo xtask refresh-semver-baseline --git-ref ...` now strips test-only `dev-dependencies` tables from the released snapshot before it repackages `htmlcut-core`, so workspace-local maintainer helpers like `htmlcut-tempdir` do not break post-release semver baseline refresh.
- `cargo xtask check` now resolves the `cargo deny` target list from the canonical release-target registry and `deny.toml` now mirrors that shipped matrix, while the one remaining Windows-only build-time `getrandom 0.3` duplicate is tracked as an exact documented exception instead of hiding behind an incomplete policy graph.
- CLI help rendering and operation-preparation error paths no longer panic on missing core-owned CLI contract entries; they now surface internal CLI-contract errors and fall back to stable error text instead of aborting the process.

## [4.3.0] - 2026-04-22

### Changed
- Pinned the repository toolchain and published compiler contract to Rust `1.95.0`, updated the workspace and fuzz manifests to match, and aligned maintainer docs plus CI/release automation around that exact compiler version instead of an open-ended `stable` channel.
- Removed the stale exact `tempfile = "=3.15.0"` workspace pin and then replaced `tempfile` entirely with a tiny internal `htmlcut-tempdir` helper, which keeps the workspace on current direct dependency floors without violating the duplicate-crate ban in `cargo deny`; the maintained lockfiles were refreshed accordingly.
- `cargo xtask check` now reads the exact pinned toolchain contract from `rust-toolchain.toml` and fails fast with one actionable preflight message when the pinned compiler is missing, when `clippy`/`rustfmt` components are absent, or when those tool binaries are still broken despite rustup claiming they are installed.
- Removed the fake stable-toolchain `llvm-tools-preview` requirement from the checked-in bootstrap surface, and routed release-tag validation through one canonical shell helper instead of re-implementing the same tag/version checks across workflows and release scripts.
- Tightened the standalone `fuzz/` package from compile-smoke only into a first-class maintained surface by giving it an explicit Rust floor and lint policy, splitting the shared fuzz drivers into focused modules, and extending `cargo xtask check` to run fuzz-specific `fmt`, `clippy`, `outdated`, and `audit` checks.
- Refreshed both maintained lockfiles to `rustls-webpki 0.103.13`, clearing the current RustSec advisory in the default URL-fetch stack instead of leaving the newly failing audit gate behind.
- `cargo xtask check` now runs the full `xtask` library test suite, so manifest policy, release-target registry helpers, and other maintainer invariants are enforced by the gate instead of compiling unused beside it.
- The maintainer docs-contract now validates release target triples, workflow runner mappings, macOS deployment floor, and release asset names in the maintained docs against the canonical `scripts/release-targets.sh` registry.
- Corrected the fuzzing docs to the real working `cargo +nightly fuzz run --fuzz-dir fuzz ...` form after live verification showed the previously documented `--manifest-path` usage did not work with `cargo-fuzz 0.13.1`.
- Reorganized the maintainer release documentation into an overview plus focused preflight, publishing, and closeout guides so the release process is easier to audit and keep in sync with the scripts and workflows.
- The release protocol now explicitly covers dirty primary checkouts that already contain real unpublished release-candidate work: move that state onto a named prep branch first, then create the clean `release/X.Y.Z` worktree from that captured commit instead of guessing from a dirty `main`.
- Rewrote the maintained docs in current-state language, removing release-note phrasing like "now" from stable behavior descriptions and standardizing on the canonical `extraction-definition` terminology.
- Re-verified the concrete README command examples against the live CLI surface and refreshed the behavior notes to match the verified output, diagnostics, and release-asset workflows.
- The core-owned CLI contract catalog now records the real default stdout override for `--value inner-html` and `--value outer-html`, so generated help, `htmlcut catalog`, and the maintained CLI docs match live extraction behavior instead of silently implying text output.
- Corrected the documented slice regex-flag surface so generated help, catalog text, and the maintained CLI guide now include `U`, and explain that `g` is accepted for compatibility but ignored.
- Refreshed the root README install and quick-start examples so the maintained release-install commands use the current release version, create the target install directory explicitly, verify checksums portably on macOS/Linux, and present the reusable request-file flow in runnable order.
- The coverage gate now derives its tracked module inventory from the live `htmlcut-core`, `htmlcut-cli`, and `xtask` source trees with an explicit declarative-only exclusion list, so future seam splits cannot silently fall outside the enforced 100% line-and-branch bar.
- Added `cargo xtask fuzz-smoke`, which stages each checked-in fuzz corpus into temporary scratch before running libFuzzer so short maintainer smoke campaigns no longer mutate the repository-owned seed corpora.
- `cargo xtask fuzz-smoke` now preflights nightly plus `cargo-fuzz` before it launches and forces the documented `CC=clang CXX=clang++` toolchain environment for fuzz-driver invocations on the maintained macOS path.
- Broke up the remaining `htmlcut-cli` parser and report god-files into focused `args`, `model`, and `prepare::reports` modules while preserving the public CLI contract and existing test matrix.
- Broke up the remaining `htmlcut-cli` request-building and inspection-rendering god-files into focused `prepare::build::{extraction,output,selection,source}`, `prepare::definition::{conflicts,loading}`, and `render::inspection::{preview,shared,source}` seams.
- Added focused regression tests for CLI suggestion recovery, core help-contract validation, result metadata accessors, schema-reference constructors, and xtask coverage inventory edge cases so the newly surfaced logic branches are asserted directly instead of being hidden behind broad integration coverage.
- `--max-bytes` parsing now uses exact decimal unit scaling and rejects values that do not resolve to a whole positive byte count instead of silently truncating fractional bytes.

## [4.2.1] - 2026-04-22

### Changed
- Reworked release assets into explicit, versioned source archives and platform packages: source snapshots are now published as `htmlcut-source-X.Y.Z.{zip,tar.gz}`, macOS/Linux packages are published as versioned `.tar.gz` archives, Windows is published as a versioned `.zip`, and the release now carries one `htmlcut-X.Y.Z-checksums.txt` manifest instead of per-asset checksum sidecars.
- Standalone release packages now include the platform binary together with `README.md`, `LICENSE`, `NOTICE`, and `PATENTS.md`, and the macOS/Linux package format preserves executable metadata through extraction instead of relying on a post-download `chmod`.
- The release workflow now follows a draft-first publication flow, generates provenance attestations for source archives, standalone packages, and the checksum manifest, and refuses to backfill missing assets into an already-published release.
- CI and release automation now smoke-test the extracted release packages themselves, so the required gate validates the actual shipped archives rather than only the compiled binary inside the build tree.
- Windows release ZIP creation and smoke verification moved onto native Windows ZIP handling and `Expand-Archive`-based verification, but the published archives still used backslash entry separators; a follow-up fix is required before those ZIPs are portable to non-Windows unzip tooling.
- Refreshed the README, platform-support doc, and maintainer release protocol to document binary-package install, clarify the maintained asset inventory, and explicitly distinguish HTMLCut-owned source archives from GitHub's auto-generated `Source code` links.

## [4.2.0] - 2026-04-20

### Added
- Added docs-contract lint to the maintainer gate so Markdown metadata/version drift and broken local links are caught automatically.
- Added docs-contract validation for concrete fenced `htmlcut ...` examples, so stale non-parsing command examples now fail the maintainer gate instead of surviving in Markdown.

### Changed
- The maintainer docs-contract now walks the maintained public Markdown tree recursively, skips hidden/internal/generated directories, requires retrieval `keywords` and `questions` in both frontmatter and HTML-comment metadata, and parses fenced concrete `htmlcut ...` examples with shell-compatible tokenization instead of a homegrown splitter.
- Broke up the remaining docs-contract and CLI-contract god-files into focused modules, and split the oversized CLI library test seams into thematic modules so contract behavior no longer hides inside multi-hundred-line monoliths.
- Broke up the remaining core request, source-loading, document-rendering, extraction-runtime, god-files into focused modules so canonical contracts, adapter execution, and stable-JSON logic no longer share giant mixed-owner files.
- Removed the undocumented `htmlcut analyze` alias so the CLI keeps one canonical command surface: `catalog`, `schema`, `inspect`, `select`, and `slice`.
- Removed the stale `scripts/qa-gate.sh` duplicate entrypoint; `./check.sh` and `cargo xtask check` remain the maintained gate surfaces.
- Request-definition failures now keep recovery guidance across missing files, unsupported schema revisions, and strategy mismatches, always pointing back to the maintained extraction-definition schema plus the matching catalog contract.
- Subcommand help now renders conditional output-default overrides from the same canonical core-owned CLI contract registry that already owns modes, notes, and examples.
- Root `htmlcut --help` examples and command-count wording now derive from maintained command/example data instead of a separate hardcoded help-only copy.
- `htmlcut-core` now also owns the canonical help documents for root discovery, non-operation commands, and CLI-visible operations, so `htmlcut-cli` renders help summaries and analysis prose from the same contract owner that already owns modes, notes, examples, and command paths.
- `htmlcut-cli` now parses the core-owned choice domains for match, value, output, pattern, whitespace, and fetch-preflight modes directly instead of keeping duplicate local enums that had to be mapped back into `htmlcut-core`.
- Broke up the remaining CLI preparation and execution god-files into focused submodules so request building, raw-arg heuristics, and output/request-file I/O no longer hide inside single multi-domain files.
- Contract-lint now renders the real clap help, catalog/schema text summaries, and representative recovery errors and fails if any of those user-facing surfaces mention operation IDs or schema names that are not registered in `htmlcut-core`.

### Fixed
- `cargo xtask check` now honors `CARGO_TARGET_DIR` consistently for the dist-binary smoke step and semver-check scratch cleanup, so clean `/tmp` gate runs no longer fail after a successful optimized build.

## [4.1.0] - 2026-04-19

### Added
- Added a core-owned `OperationCliContract` registry so operation command paths, mode inventories, defaults, parameter rules, notes, and examples now have one canonical owner in `htmlcut-core`.
- Added a typed `DiagnosticCode` registry in `htmlcut-core` and switched CLI error classification onto that canonical code owner.
- Added explicit contract-lint coverage for operation catalogs, CLI parser enums, command examples, and help/schema discovery examples, plus a checked-in `./check.sh` maintainer entrypoint that runs the full xtask gate.
- Added contract-lint coverage that parses the real clap surfaces and fails if command names or applied default values drift away from the canonical core-owned CLI contract.
- Added checked-in fuzz seed corpora for all maintained cargo-fuzz targets so local fuzz smoke runs start from known balanced cases instead of an empty corpus.
- Added structured `SourceMetadata.load_steps` traces for successful source loads, including visible HEAD-to-GET fallback reporting for URL inputs.
- Added exact `matched_start` and `matched_end` metadata to delimiter-pair matches so slice previews and structured outputs can show what was actually consumed.
- Added `--emit-request-file <PATH>` across `select`, `slice`, `inspect select`, and `inspect slice`, so inline request discovery can be promoted into a reusable normalized `ExtractionDefinition` without hand-authoring JSON.
- Added nearest-match and available-version suggestions for unknown catalog operation IDs and schema lookups.
- Added a dedicated `SLICE_SPLITS_MARKUP` warning when selected slice ranges appear to start or end inside HTML markup.

### Changed
- The release protocol now treats open Dependabot PRs as first-class release hygiene. Release-time pre-flight now requires explicitly identifying open Dependabot work, and after the public release is verified each Dependabot PR must be merged, closed, or consciously kept open with a stated reason; stale automation branches are no longer acceptable release leftovers.
- `htmlcut catalog`, CLI command-name normalization, and schema/help discovery examples now render from the same canonical core registries instead of duplicating operation IDs, schema names, mode strings, and default values in `htmlcut-cli`.
- `htmlcut catalog --output text` now renders every operation in detail instead of reserving the rich contract view for filtered single-operation output.
- `htmlcut catalog --output text` and `htmlcut schema --output text` now start with a short registry summary plus the exact follow-up JSON command to inspect one entry precisely.
- invalid `--request-file` definitions now produce self-recovery guidance that points directly at the extraction-definition schema and the matching catalog entry.
- request-file deserialization failures now report the failing JSON path instead of only surfacing a pathless serde error.
- successful `inspect` and extraction runs now surface source-load traces through verbose stderr, and `inspect source --output text` prints the same load trace inline.
- successful `catalog`, `schema`, extraction, and inspection runs now acknowledge `--output-file` writes in verbose stderr, and extraction/preview commands do the same for `--emit-request-file`.
- CLI execution now emits normal stderr diagnostics before the final successful file-write acknowledgement, so verbose output preserves real execution order.
- Refreshed the workspace lockfile to `rustls-webpki 0.103.12`, clearing the current RustSec advisories in the default URL-fetch stack.

### Fixed
- Failed URL inspections and extractions no longer drop the attempted HEAD/GET trace; the structured report and human stderr path now preserve the load steps that led to the failure.
- Human error output now replays preserved source-load traces instead of reducing URL load failures to a single line.

## [4.0.1] - 2026-04-14

### Changed
- Updated the pinned GitHub Actions SHAs for `Swatinem/rust-cache`, `taiki-e/install-action`, and `actions/upload-artifact`.
- Bumped `sha2` to `0.11.0` and refreshed both the workspace and fuzz lockfiles together.

### Fixed
- Stopped cargo Dependabot from opening incomplete PRs for this dual-lockfile repository; Cargo dependency refreshes are now maintainer-run so `Cargo.lock` and `fuzz/Cargo.lock` stay in sync with the maintained `--locked` fuzz gate.
- URL inputs using the default `head-first` preflight now fall back to GET when a server rejects HEAD or breaks the HEAD exchange, instead of failing before the real fetch can run.

## [4.0.0] - 2026-04-14

### Added
- Added a checked-in `fuzz/` package with libFuzzer targets for decoded HTML parsing, selector extraction, and delimiter-boundary extraction through public `htmlcut-core` surfaces.
- Added a first-class `htmlcut.extraction_definition@1` schema plus `htmlcut_core::ExtractionDefinition` for reusable serialized extraction runs.
- Added CLI support for `--request-file <PATH>` across `select`, `slice`, `inspect select`, and `inspect slice`.
- Added `--output-file <PATH>` so callers can write exactly the stdout payload to one file without bundle scaffolding.
- Added URL `HEAD` preflight with a `--fetch-preflight head-first|get-only` escape hatch for servers that do not tolerate HEAD.
- Added a runnable core example at `crates/htmlcut-core/examples/reusable_extraction_definition.rs`.
- Added a focused maintainer versioning policy doc plus a repo-root contributing guide so release, semver-baseline, fixture-update, and documentation-sync rules no longer depend on oral history.

### Changed
- Reduced the `htmlcut-core` crate-root surface to the stable high-level API and moved detailed request/result contract types behind `htmlcut_core::request` and `htmlcut_core::result` namespaces.
- Renamed the ambiguous `Html` extraction value mode to `InnerHtml` across Rust contracts, CLI parsing, catalog/schema output, and user-facing docs. The CLI spelling is now `--value inner-html`.
- Bumped the versioned request/result and CLI report schema revisions so the serialized contract change is explicit, and documented the structured-match metadata union emitted by extraction results.
- Taught `cargo xtask refresh-semver-baseline` to refresh the semver baseline from an explicit published Git ref instead of repackaging the live worktree, preventing unreleased API drift from contaminating future semver checks.
- Added an early coverage preflight that stops immediately when nightly or `llvm-tools-preview` is missing, and documented the 100% curated line-and-branch coverage policy as an intentional contract.
- Expanded URL rewriting to cover structured URL-bearing HTML attributes and tokens including `srcset`, `poster`, `action`, `formaction`, `ping`, and `meta refresh`.
- Expanded plain-text rendering for document-shaped HTML so inline `code`, blockquotes, and definition lists preserve more readable structure.
- Structured extraction values now carry collection context fields (`matchIndex`, `matchCount`, `candidateIndex`, `candidateCount`) alongside the surrounding report stats.
- `htmlcut --version` now prints the engine identity, schema profile, and repository metadata, and `--quiet` now suppresses non-fatal stderr diagnostics on successful runs.

### Fixed
- Corrected the pinned `Swatinem/rust-cache` workflow SHA so the pinned commit and `v2.9.1` comment now describe the same upstream action release.
- Fixed the `cargo xtask` semver-mode decision so release preparation follows the checked-in semver baseline rather than the presence of a release heading in `changelog.md`, which keeps the documented release flow and the gate aligned.

## [3.0.0] - 2026-04-05

### Changed
- Overhauled and rebuilt HTMLCut in Rust.

## [2.0.0] - 2026-03-18

### Changed
- Rebuilt HTMLCut around a stdout-first CLI contract: `htmlcut <input> --from ... --to ...`.
- Replaced the old write-files-by-default workflow with explicit output formats: `text`, `html`, and `json`.
- Added deterministic bundle output via `--bundle`, which writes `selection.html`, `selection.txt`, and `report.json`.
- Switched long option names to hyphenated forms such as `--base-url`, `--max-bytes`, and `--fetch-timeout-ms`.
- Made `--all` strict: a trailing unmatched start delimiter is now a hard extraction error instead of a silent partial success.
- Simplified the extraction engine to operate behind a bounded input-size guard rather than maintaining the previous streaming state machine.
- Rebuilt HTML-to-text rendering and relative-URL rewriting around `parse5` instead of a large handwritten entity/HTML formatter module.
- Upgraded the `parse5` integration to be document-aware, using full-document parsing for complete pages and `serializeOuter()` for `html`/`head`/`body` root fragments so structure is preserved during URL rewriting.
- Improved structural text rendering for lists and tables by using parsed HTML attributes and sectioning more faithfully: ordered lists now respect `start`, `reversed`, `type`, and `li[value]`, while tables now preserve captions, header rows, basic span structure, and aligned column output.
- Improved plain-text document readability by rendering `h1` and `h2` as underlined headings and by preserving block structure through wrapper-heavy markup instead of flattening nested headings, paragraphs, and lists into single walls of text.
- Improved agent-facing surfaces by adding `--format none` for file-only workflows and by exposing `documentTitle` in the JSON report and bundle report.

### Fixed
- Removed duplicate stderr lines on CLI usage failures where a wrapped `cause` had the same message as the top-level error.
- Stopped full-document text rendering from leaking `<head>` content into plain-text output.
- Stopped URL rewriting from collapsing complete HTML documents or special root fragments into flattened fragment output.

### Removed
- Removed SQLite history tracking and the warning-suppression layer that existed only to support it.
- Removed timestamped implicit output files and the old `--stdout`, `--json`, `--quiet`, `--track`, and `--history` workflow.
- Removed backwards compatibility with the `1.x` flag surface and file-writing behavior.

## [1.1.0] - 2026-03-05

### Added
- `--base` (`-b`) CLI option to manually override the base URL used when resolving relative links.
- `--stdout` (`-O`) CLI option to stream extracted text directly to stdout instead of writing files, enabling shell pipelines.
- `--json` CLI option to stream a structured JSON array of `{html, text}` objects to stdout, optimized for programmatic consumption by scripts and AI agents.
- `--quiet` (`-q`) CLI option to suppress all diagnostic log output, ensuring stdout contains only the data payload.

### Changed
- **Breaking:** Diagnostic output (`✓ Successfully extracted…`, `→ path/to/file`) is now written to **stderr** instead of stdout. Stdout is now strictly the data payload — reserved for `--stdout` / `--json` output. This follows standard Unix convention and means all diagnostic messages are invisible to pipes and tools like `jq` by default, without needing `--quiet`.
- Relative links (`href` and `src`) in extracted HTML and TXT outputs are now automatically resolved and expanded into absolute URLs based on the source location of the input or the `--base` override.

### Fixed
- Improved `toPlainText` output formatting by fixing a bug where blank lines between block elements wouldn't collapse properly if there were intermediate structural spaces in the HTML sequence.

## [1.0.0] - 2026-03-02

### Added
- Initial release.
