# Architecture decision records

The decisions that shape this project, pulled out of `CHANGELOG.md` prose where they were
previously findable only by reading every release note in order. The index below is the count —
a number written out in words here would be one more thing to keep true by hand.

An ADR here records a decision that is **expensive to reverse** or that a reader would
otherwise mistake for an oversight. Routine choices stay in the changelog entry that made
them. Each record names the evidence it was decided on and the condition that would justify
revisiting it — a decision with no revisit condition is a belief, not a decision.

| # | Decision | Status |
|---|---|---|
| [0001](0001-single-file-stdlib-engine.md) | One stdlib-only file, vendored into each repo | Accepted (size question settled by 0014) |
| [0002](0002-error-versus-warning.md) | What may fail a build, and what may only warn | Accepted |
| [0003](0003-drift-baseline-shape.md) | Contract hash in the lock, member hashes in a sidecar | Accepted |
| [0004](0004-hand-rolled-frontmatter-parser.md) | A hand-rolled frontmatter parser, not a YAML library | Accepted |
| [0005](0005-committed-build-artifacts.md) | Build output is committed, then re-derived in CI | Accepted |
| [0006](0006-three-version-axes.md) | Three independent version numbers | Accepted |
| [0007](0007-v-model-gating-parked.md) | The V-model's right side is levelled; correspondence gating is parked | Superseded by [0019](0019-v-model-left-arm-adopted.md) |
| [0008](0008-command-registry-ssot.md) | One command registry; integration artifacts are generated | Accepted |
| [0009](0009-scan-scope-never-widens-itself.md) | The scan scope never widens itself | Accepted |
| [0010](0010-staleness-detection-in-the-action.md) | Staleness detection lives in the action, not the engine | Accepted |
| [0011](0011-python-floor-is-what-ci-runs.md) | The Python floor is the oldest version CI runs | Accepted |
| [0012](0012-internal-consistency-lint-rejected.md) | No internal-consistency lint | Rejected |
| [0013](0013-business-source-license.md) | Business Source License 1.1 | Superseded by [0066](0066-mit-license.md) |
| [0014](0014-engine-stays-one-file.md) | The engine stays one file, and gets no size gate | Accepted |
| [0015](0015-aggregate-layer-instead-of-implicit-dependency-coverage.md) | A requirement covered by its dependencies is a declared layer, not an inference | Accepted |
| [0016](0016-no-edge-case-marker.md) | No first-class edge-case marker, section, or heuristic | Rejected |
| [0017](0017-consolidated-context-section.md) | Consolidate Notes/Example/Current-implementation into one Context section | Accepted |
| [0018](0018-no-contract-acceptance-traceability-marker-yet.md) | No Contract-to-Acceptance traceability marker, yet | Rejected |
| [0019](0019-v-model-left-arm-adopted.md) | The V-model's left arm is adopted; its checks stay warn-only | Accepted (fan-out band superseded by 0023) |
| [0020](0020-redundancy-signal-below-the-fire-rate-bar.md) | An exact-duplicate signal ships below ADR-0016's fire-rate bar | Accepted |
| [0021](0021-corpus-grows-only-by-design.md) | The corpus grows only, and that asymmetry is intentional | Accepted |
| [0022](0022-no-minimum-requirement-size-check.md) | No minimum-size check; and no lint ships without both halves of its bar | Accepted |
| [0023](0023-fan-out-per-level-ceilings-no-floor.md) | `fan-out` gets per-level ceilings and no floor | Accepted (`system` ceiling superseded by 0024, restored by 0025) |
| [0024](0024-architecture-level-promoted-into-system.md) | The `architecture` level is promoted into `system`; `fan-out`'s `system` ceiling becomes fifty | Superseded by 0025 |
| [0025](0025-three-levels-restored-corpus-folded-to-two-hundred.md) | Three levels restored, the corpus folded from 644 to ~200, and the lean requirement form | Accepted |
| [0026](0026-gate-rule-registry-and-config-file.md) | The gate is a rule registry; thresholds come from a config file | Accepted (amended by 0054) |
| [0027](0027-retiring-a-requirement-supersedes-grow-only.md) | A requirement can be retired, and the engine removes only what it can prove | Accepted |
| [0028](0028-one-inbox-for-every-open-signal.md) | One inbox for every open signal, with origin as a tab | Superseded by 0070 |
| [0029](0029-action-alias-tracks-the-plugin-major.md) | The Action's major alias tracks the plugin's major | Accepted |
| [0030](0030-the-engine-drafts-the-pyramid.md) | The engine drafts the pyramid; the author corrects it | Accepted |
| [0031](0031-a-tagged-corpus-can-be-given-the-rungs.md) | A corpus that was already tagged can be given the rungs | Accepted |
| [0032](0032-the-eight-thousand-line-trigger-fired.md) | ADR-0014's line-count trigger fired; the audit is scheduled, not pre-empted | Accepted |
| [0033](0033-the-costed-audit-the-split-is-blocked-by-one-representation.md) | The costed audit: still one file, and the split is blocked by one representation | Accepted |
| [0034](0034-one-rendered-map-built-where-it-is-published.md) | One rendered map, built where it is published | Accepted (superseded in part by 0111) |
| [0035](0035-the-engine-is-a-package-behind-a-thin-cli.md) | The engine is a package behind a thin CLI | Accepted |
| [0036](0036-decomposition-builds-downward-the-system-rung-is-the-authors.md) | Decomposition builds downward; the system rung is the author's | Accepted |
| [0037](0037-the-command-surface-is-already-five-the-cut-is-one-mode-per-release.md) | The command surface is already five; the cut is one mode per release | Accepted |
| [0038](0038-the-retrofit-writes-the-whole-pyramid-in-inits-shape.md) | The retrofit writes the whole pyramid, in `init`'s shape | Accepted |
| [0039](0039-the-first-recorded-criterion-that-did-not-cover-its-clause.md) | The first recorded criterion that did not cover its clause | Accepted |
| [0040](0040-a-release-is-cut-from-the-plan.md) | A release is cut from the plan | Accepted (Decision 5 superseded in part by 0057, the choice of milestone by 0112) |
| [0041](0041-two-of-the-engines-four-design-findings-are-fixed.md) | Two of the engine's four design findings are fixed, two are kept | Accepted |
| [0042](0042-file-spread-counts-directories.md) | `file-spread` counts directories, not files | Accepted |
| [0043](0043-the-engine-is-served-over-mcp.md) | The engine is served over MCP | Accepted |
| [0044](0044-questions-leave-the-verdict-verb.md) | Questions leave the verdict verb: `ask` | Accepted |
| [0045](0045-new-is-deprecated.md) | `new` is deprecated; a requirement is written, not scaffolded | Accepted |
| [0046](0046-the-engine-has-a-line-budget.md) | The engine has a line budget, checked when a release is cut | Accepted (metric superseded by 0053) |
| [0047](0047-design-review-site-and-i18n-detector-leave-the-engine.md) | The design review, the site generator and the i18n detector leave the engine | Accepted (design review superseded by 0051) |
| [0048](0048-the-engines-floor-is-what-it-must-keep.md) | The engine's floor is what it must keep, measured by capability | Accepted (amended by 0053) |
| [0049](0049-a-bare-gate-says-only-what-is-broken.md) | A bare `gate` says only what is broken | Superseded by 0125 |
| [0050](0050-the-viewer-artifact-and-what-it-renders-are-two-capabilities.md) | The viewer artifact and what it renders are two capabilities | Accepted |
| [0051](0051-the-oop-design-review-returns-to-the-engine.md) | The OOP design review returns to the engine, with two writing rules | Superseded by 0126 for the design review |
| [0052](0052-the-line-budget-moves-to-the-measured-size.md) | The line budget moves once, to the measured size | Superseded by 0053 |
| [0053](0053-the-budget-measures-the-core-in-logical-lines.md) | The budget measures the core in logical lines, under a total-lines ceiling | Accepted (budget amended by 0060) |
| [0054](0054-invalid-input-cannot-produce-a-passing-verdict.md) | Invalid input cannot produce a passing verdict | Accepted |
| [0055](0055-map-detail-is-an-explicit-export-choice.md) | Map detail is an explicit export choice | Accepted |
| [0056](0056-the-design-review-line-limit-is-120-columns.md) | The design review's line limit is 120 columns | Accepted |
| [0057](0057-plan-input-the-engine-cannot-read-reaches-the-gate.md) | Plan input the engine cannot read reaches the gate | Accepted |
| [0058](0058-an-answered-question-is-closed-where-it-stands.md) | An answered question is closed where it stands | Accepted |
| [0059](0059-a-decision-question-is-linted-for-whoever-answers-it.md) | A decision question is linted for whoever answers it | Accepted |
| [0060](0060-the-core-budget-rises-once-for-the-question-checks.md) | The core budget rises once, for the question checks | Accepted |
| [0061](0061-the-core-budget-rises-for-release-spans.md) | The core budget rises for release commit spans | Accepted |
| [0062](0062-the-core-budget-rises-for-clipping-a-span.md) | The core budget rises for clipping a span | Accepted |
| [0063](0063-the-viewer-architecture-stays-whole.md) | ARCH-VIEWER-007 stays one capability, and its file-spread warning stands | Accepted |
| [0064](0064-the-level-axis-is-a-tree.md) | The level axis is a tree: one parent each, needs nested one deep | Accepted |
| [0065](0065-the-viewer-ships-no-demo-data.md) | The viewer ships no demo data; RM017 is retired with it | Accepted |
| [0066](0066-mit-license.md) | MIT, brought forward from the BSL change date | Superseded by 0069 |
| [0067](0067-the-core-budget-rises-for-adopt-dispatch.md) | The core budget rises for the adopt-path dispatch | Accepted |
| [0068](0068-the-skill-carries-the-engine.md) | The skill carries a generated copy of the engine, so an APM install has one | Accepted |
| [0069](0069-apache-2-license.md) | Apache 2.0, the same licence as the projects that ship this engine | Accepted |
| [0070](0070-questions-get-a-page-of-their-own.md) | Questions get a page of their own, and `clarify` rides in the map | Accepted |
| [0071](0071-clarify-reads-values-and-delegation.md) | `clarify` tells a value from a quantity and a handed-on clause from its own | Accepted |
| [0072](0072-retire-unbounded-quantity.md) | `clarify` retires `unbounded-quantity` | Accepted |
| [0073](0073-mcp-values-stay-values.md) | An MCP value stays a value, a message is checked before it is read, and a fan-out band is checked before it is used | Accepted |
| [0074](0074-a-baseline-is-checked-and-a-waiver-is-kept.md) | A baseline is checked before it is trusted, and a waiver is not recorded over a log that cannot keep it | Accepted |
| [0075](0075-clarify-retires-number-without-unit.md) | `clarify` retires `number-without-unit`, and a clause-against-case count is a guess | Accepted |
| [0076](0076-an-audit-is-a-recorded-session.md) | An audit is a recorded session: a fixed plan, one file of findings, a report with intervals | Superseded by 0109 |
| [0077](0077-a-repository-describes-its-own-trace-tags.md) | A repository describes its own trace tags, test files and requirement sources | Accepted |
| [0078](0078-clarify-vague-term-drops-quantity-words.md) | `clarify`'s `vague-term` drops the words that count or size | Accepted |
| [0079](0079-clarify-word-lists-are-per-repository.md) | `clarify`'s word lists are per repository | Accepted |
| [0080](0080-known-bugs-are-listed-by-module.md) | Known bugs are listed by module | Accepted |
| [0081](0081-what-a-first-bug-list-changed.md) | What a first bug list changed | Accepted |
| [0082](0082-a-bug-leaves-the-list-into-a-register.md) | A bug leaves the list into a register | Accepted |
| [0083](0083-a-bug-names-the-requirement-it-breaks.md) | A bug names the requirement it breaks | Accepted |
| [0084](0084-init-prints-what-an-assistant-reads.md) | `init` prints what an assistant reads, and Copilot is tested before it is changed for | Accepted |
| [0085](0085-drift-holds-on-an-existing-corpus.md) | Drift holds on an existing corpus | Accepted |
| [0086](0086-a-copied-engine-is-not-scanned.md) | A copied engine is not scanned | Accepted |
| [0087](0087-a-source-reads-from-the-repository.md) | A source reads from the code folder or from the repository | Accepted |
| [0088](0088-requirements-kept-as-rows.md) | Requirements kept as rows are read through a field map | Accepted |
| [0089](0089-c-and-cpp-definitions-key-member-drift.md) | C and C++ definitions key member drift | Accepted |
| [0090](0090-c-and-cpp-in-an-audit.md) | C and C++ in an audit: tests, draft signals, stated values | Accepted |
| [0091](0091-report-reads-an-audit.md) | The Report reads an audit, and the map carries the trace's reach | Accepted |
| [0092](0092-tests-that-cannot-fail.md) | The worklist and the map name tagged tests that cannot fail | Accepted |
| [0093](0093-cpp-tests-that-cannot-fail.md) | C and C++ tests that cannot fail are named too | Accepted |
| [0094](0094-js-and-ts-strings-are-not-tags.md) | JS and TS strings are not tags, and the line ceiling moves to 23,000 | Accepted |
| [0095](0095-the-design-candidates-are-cleared.md) | The design candidates are cleared, and the core grows by the names it gained | Accepted |
| [0096](0096-mcp-json-uses-relative-paths.md) | `.mcp.json` uses relative paths, with no client variable | Accepted |
| [0097](0097-design-thresholds-move-to-industry-defaults.md) | The design thresholds move: seven parameters, five levels, a file warned at 750 and told to split at 1000 | Accepted |
| [0098](0098-a-requirement-history-is-read-from-git.md) | A requirement's history is read from git, counted in contract revisions, and never stored | Accepted |
| [0099](0099-the-map-shows-the-history-when-asked.md) | The map shows a requirement's history when `sync --history` asks, in `_map.html` only | Accepted |
| [0100](0100-requirement-linked-mutation-testing-is-a-report-on-ask.md) | Requirement-linked mutation testing is a report on `ask` | Superseded by 0109 |
| [0101](0101-a-wipe-is-previewed-before-it-runs.md) | A wipe can be previewed, and a wipe that fails stops before drafting | Superseded by 0124 (point 5 by 0109) |
| [0102](0102-a-call-with-no-verb-says-what-to-run-next.md) | A call with no verb says what to run next, and help shows the everyday flags first | Accepted |
| [0103](0103-the-core-budget-moves-to-8000.md) | The core budget moves to 8,000 | Accepted |
| [0104](0104-no-native-backend.md) | The engine gets no native backend, and a test holds it to the standard library | Rejected |
| [0105](0105-release-spans-are-not-compared-for-freshness.md) | A release's span is left out of the map's freshness check | Accepted |
| [0106](0106-the-line-ceiling-moves-to-23500.md) | The line ceiling moves to 23,500 | Accepted |
| [0107](0107-a-draft-holds-no-placeholder-and-a-test-gets-none.md) | A draft holds no placeholder, and a test file gets no draft | Accepted |
| [0108](0108-clause-without-case-keeps-its-one-clause-gap.md) | `clause-without-case` keeps asking at a gap of one | Accepted |
| [0109](0109-v9-removes-the-flags-nobody-used.md) | v9.0.0 removes the flags nobody used | Accepted |
| [0110](0110-the-engine-is-published-to-pypi.md) | The engine is published to PyPI as `requirement-manager` | Accepted |
| [0111](0111-the-map-may-stay-out-of-git.md) | The map may stay out of git, and the member lock names its engine | Accepted |
| [0112](0112-a-milestone-that-is-not-ready-is-not-released.md) | A milestone that is not ready is not the next release | Accepted |
| [0113](0113-the-page-writes-what-a-person-answers.md) | The page writes what a person answers | Accepted |
| [0114](0114-a-question-has-to-earn-its-place.md) | A question has to earn its place | Accepted |
| [0115](0115-the-line-ceiling-moves-to-22500.md) | The line ceiling moves to 22,500 | Accepted |
| [0116](0116-a-requirement-can-carry-a-drawing.md) | A requirement can carry a drawing made on the page | Accepted |
| [0117](0117-the-line-ceiling-moves-to-23000.md) | The line ceiling moves to 23,000 | Accepted |
| [0118](0118-a-parent-does-not-share-its-childs-code.md) | A parent does not share its child's code | Accepted |
| [0119](0119-changed-shared-code-is-one-review-row.md) | Changed shared code is one review row | Accepted |
| [0120](0120-test-results-are-read-not-run.md) | Test results are read, not run | Accepted |
| [0121](0121-the-first-day-asks-for-nothing-twice.md) | The first day asks for nothing twice | Accepted |
| [0122](0122-one-plugin.md) | One plugin, `requirement-manager` | Accepted |
| [0123](0123-the-first-init-confirms-what-is-clear.md) | The first `init` confirms what is clear | Accepted; 0127 replaces which rules are confirmed |
| [0124](0124-init-has-one-form.md) | `init` has one form | Accepted |
| [0125](0125-gate-has-one-form.md) | `gate` has one form | Accepted |
| [0126](0126-the-design-review-is-a-skill-of-its-own.md) | The design review is a skill of its own | Accepted |
| [0127](0127-the-first-init-confirms-what-a-test-proves.md) | The first `init` confirms only what a test proves | Accepted |
| [0128](0128-the-line-ceiling-moves-to-21500.md) | The line ceiling moves to 21,500 | Superseded by 0129 |
| [0129](0129-the-line-ceiling-moves-to-23000.md) | The line ceiling moves to 23,000 | Accepted |
| [0130](0130-sync-keeps-the-baseline-of-changed-code.md) | `sync` keeps the baseline of changed code | Accepted |
| [0131](0131-the-gate-names-a-new-proof-gap.md) | The gate names a new gap in the proof | Accepted |

**Format.** Context → Decision → Consequences → Revisit when. Statuses are `Proposed` (awaiting the maintainer), `Accepted`,
`Rejected` (considered and deliberately not done), or `Superseded by NNNN`. A record is
never rewritten to match a later change: it gains a superseding record instead, because the
value of the file is the state of knowledge at the time the call was made.
