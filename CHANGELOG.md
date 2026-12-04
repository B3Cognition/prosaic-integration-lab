# Changelog

## Unreleased

- Add the `provider-retry` blueprint: Runtime re-sends a rate-limited provider request with `provider_retries=2` without running a tool again, a `401` surfaces a typed `TurnResult.failure`, and the host decides separately whether a whole turn may be repeated.
- Let the scripted loopback provider return a chosen HTTP status with an optional `Retry-After` header.

## 0.9.26

- Check bare counts and percentages in the catalogue blueprint's value rule with `numbers="all"`.
- Name the declared schema field in the revision-review retry feedback with `schema_feedback: declared_paths`.
- Compare workflow-enforcement snapshots across two ephemeral loopback ports with `prosaic_harness.testing.stable_fingerprint`, while resume still checks the production fingerprint.
- Pin Lab source builds to the published Runtime 0.9.32 and Harness 0.9.23 wheels that provide these options.
- Qualify the Castle walkthrough with the published Castle adapter and worker. See the [0.9.26 release notes](docs/release-0.9.26.md).

## 0.9.25

- Make the reasoning receipt sanitization test deterministic when timing digits match the expected answer.
- See the [0.9.25 release notes](docs/release-0.9.25.md).

## 0.9.24

- Compare PostgreSQL and file-backed conversations in CI with the same scripted loopback provider.
- See the [0.9.24 release notes](docs/release-0.9.24.md).

## 0.9.23

- Track file-backed conversation latency across published SDK releases in CI with the scripted loopback provider.
- See the [0.9.23 release notes](docs/release-0.9.23.md).

## 0.9.22

- Pin Lab source builds to the published Runtime 0.9.31 and Harness 0.9.22 wheels.
- See the [0.9.22 release notes](docs/release-0.9.22.md).

## 0.9.21

- Add the experimental [bounded coordination blueprint](docs/bounded-coordination.md) for two independent Harness runs under one shared Runtime budget, with scoped evidence and receipt-only recovery.
- Exercise 48 synthetic cases and network-disabled replay from both the installed Lab wheel and the rebuilt source distribution. See the [0.9.21 release notes](docs/release-0.9.21.md).

## 0.9.20

- Pin Lab source builds to the published Runtime 0.9.28 and Harness PostgreSQL 0.4.6 wheels.
- Qualify guarded workflows with bounded tool recovery on both synthetic provider protocols, including the required tool receipt and resume without redispatch.
- Require default CLI confinement under the [scoped Bubblewrap deployment policy](docs/sandboxed-tools.md#qualify-the-linux-image) on the exact image used by each released stack job.
- See the [0.9.20 release notes](docs/release-0.9.20.md).

## 0.9.19

- Add the [Nemotron lookup correction blueprint](docs/nemotron-correction.md) and installed acceptance.
- See [release notes](docs/release-0.9.19.md).

## 0.9.18 — 2026-11-14

- Add the guarded recovery blueprint, with a checksum-pinned SDK profile and installed wheel and rebuilt-source acceptance.
- See the [release notes](docs/release-0.9.18.md).

## 0.9.17 — 2026-11-13

- Adopt the verified Core 0.5.1 and Harness 0.9.18 releases.
- Qualify the catalogue ontology blueprint with the released SDKs through
  both installed package paths. Keep the original RC lock for reproduction.
- See the [release notes](docs/release-0.9.17.md).

## 0.9.16 — 2026-11-12

- Add a copyable dependency analyst and reviewer with separate packs for authored YAML workflows and conversations.
- Add 24 bounded delegation cases per required PostgreSQL and architecture cell.
- See [release notes](docs/release-0.9.16.md).

## 0.9.15 — 2026-11-11

- Adopt Runtime 0.9.22 and Harness 0.9.16 for approved MCP reads.
- Add a copyable MCP blueprint and 24 required cases per hosted cell.
- See [release notes](docs/release-0.9.15.md).

## 0.9.14 — 2026-11-11

- Add a copyable parallel-read blueprint and 32 required cases across both provider wires.
- Adopt Runtime 0.9.21, Harness 0.9.15 and store 0.4.4 with existing lanes retained.
- See [release notes](docs/release-0.9.14.md).

## 0.9.13 — 2026-11-10

- Adopt safe tool events/citations with Runtime 0.9.20, Harness 0.9.14 and store 0.4.3.
- Add the copied tool-evidence host and 24-case dual-provider lane with owned PostgreSQL16/18.
- Recheck source/history revocation and retain original Core/recorder bytes.
- Keep acceptance scripts usable from a source archive without a preinstalled Lab package.
- See [release notes](docs/release-0.9.13.md); publication evidence accompanies the release.

## 0.9.12 — 2026-11-09

- Adopt Runtime 0.9.19, Harness 0.9.13 and Harness PostgreSQL 0.4.2; retain original Core 0.5.0 and recorder 0.3.0 bytes.
- Require all 12 context-pack cases in every released architecture/database cell, alongside existing acceptance, installed blueprint and reasoning gates.
- Cover per-node context, accepted-record sources, private validation inputs, bounded reads, revocation, recovery, capacity and restricted roles.
- Preserve prior SDK profiles and benchmark inputs; document migrations and synthetic qualification limits. See [release notes](docs/release-0.9.12.md).

## 0.9.11

- Adopt Runtime 0.9.18 and add the sent-effort blueprint; preserve the prior published train and original adapter bytes.

## 0.9.10

- Adopt exact published Runtime0.9.17 with trusted accounting run/variant labels and public capability; keep Core0.5.0/Harness0.9.12/adapter bytes.
- Add copyable accounting-metadata host, installed both-wire and file/PG recovery/failure/privacy tests with restricted runtime roles and exact-owned cleanup.
- Preserve prior profiles/manifests/freezes and all five earlier blueprint resources; advance only current provenance, with explicit accounting hash and reader compatibility notes.
- Require original qualified CI archives, all native/PG/reasoning/distribution/public-consumer and post-merge gates. No live inference.

## 0.9.9

- Adopt the published Harness0.9.12 workflow-rule API with exact public artifact lineage; retain Core0.5.0/Runtime0.9.16/adapters.
- Add a copyable workflow-enforcement V2 host, installed both-wire YAML/native acceptance and file/PG recovery while preserving Validator V1.
- Preserve prior manifests/public profile/freezes verbatim, update only active provenance, and document identity/explicit budget limits.
- Require all final native platform/PG, reasoning/distribution/public-consumer and post-merge proof; no live inference.

## 0.9.8 — 2026-11-07

- Adopt public Runtime 0.9.16 and Harness 0.9.11 with exact public hashes; retain Core 0.5.0 and unchanged PostgreSQL adapters.
- Ship copyable header, versioned cross-step review V1 and input-cap hosts. Require all three fixed fee formats on both wires in the guarded example.
- Require a blueprint, installed acceptance and linked guide for each added capability. Wheel/source include copy-out resources and provenance notices.
- Archive the old manifests/profile/freezes verbatim, retain closed historical families and preserve benchmark inputs. Value guard v2 needs explicit readmission from the old train; headers add no persistent identity fields.
- See [release scope and qualification](docs/release-0.9.8.md). Synthetic controls do not certify live providers.

See [published release notes and compatibility](docs/releases.md), including backfilled historical release notes. Documentation refreshed on 2026-11-07; package versions and release archives are unchanged.

## 0.9.6 — 2026-11-06

- Add a released-SDK rule-admission lane and a copyable catalogue-desk
  blueprint. The blueprint has tagged prose at all four stages, a `prose-only`
  rule, a two-file per-(file, stage) composition, a custom
  `loan_period_within_policy` guard and a `required_guards` floor in both forms.
- Pin fix, retry and fail; the rules fingerprint; coverage; and the byte-identical
  untagged guarantee with synthetic acceptance tests (3 strict expected
  failures track fee formats Runtime does not yet read), including regressions
  from an adversarial review and from two PR review rounds. The tests sit outside the default collection and
  need no credentials or live calls.
- Adopt published Core 0.5.0, Runtime 0.9.14 and Harness 0.9.9 in both active
  manifests, with exact source commits and verified public wheel hashes.
  Add a copyable Harness host and both-wire acceptance for policy preservation,
  tool repair, composed after-tool checks, durable failures and file-store recovery.
  The two reviewed value-guard gaps have independent passing Harness regressions.
- Preserve the preceding manifests, SDK provenance and memory freezes verbatim.
  Historical candidate manifests/builders remain available for reproduction;
  ordinary release qualification never rebuilds a candidate implicitly.
- Require all four rule-admission architecture/PostgreSQL cells alongside the
  four ordinary stack cells and both installed-reasoning jobs. See
  [release scope and qualification](docs/release-0.9.6.md).

## 0.9.5 — 2026-11-06

- Adopt checksum-pinned Prosaic 0.5.0, Runtime 0.9.13 and Harness 0.9.8 in both
  active SDK manifests, with Runtime recorder 0.3.0 and Harness store 0.4.1.
- Retain all nine real-stack gates, context assembly and installed native/unified
  examples for the exact new train; unknown or mixed trains remain rejected.
- Preserve former manifests, public benchmark provenance and memory freeze bytes
  as named snapshots. Corpus, agent prompts, scoring and historical evidence stay
  unchanged; current freezes bind the new SDK provenance.
- Update current installation guides and Explorer SDK badges. Verify omitted and
  explicit artifact effort against Runtime's explicit-effort precedence.
- See [release scope and qualification](docs/release-0.9.5.md).

## 0.9.4 — 2026-11-04

- Keep the compact constructive CRT prompt in all seven shared effort agents;
  add an explicit Gemma medium agent with the same complete JSON contract and
  no CRT procedure. Select it in the default Gemma example workflow.
- Document explicit prompt/profile selection, bounded native-control evidence,
  retained failed attempts and the limits of reused regression questions.
- In the retained studies, Qwen usable correct JSON improved from 9/18 to 15/18.
  The final Gemma comparison recovered three fenced answers (9/18 to 12/18
  usable correct JSON), with six caps for both it and fresh 0.9.3. These are
  task-specific observations, not general accuracy guarantees.
- Preserve effort metadata, native mappings, tools, Python implementation and
  both checksum-pinned SDK manifests. No SDK release or new live inference is
  required to qualify this package.

## 0.9.3 — 2026-11-03

- Remove the ambiguous hidden-reasoning prohibition from all seven packaged
  reasoning-effort agents while preserving their strict JSON output rules,
  effort metadata, provider mappings and both SDK manifests.
- Clarify that the wording cleanup does not establish an arithmetic accuracy
  improvement; native control verification and answer grading remain separate.

## 0.9.2 — 2026-11-03

- Add a separate checksum-pinned Runtime 0.9.12 reasoning lane with installed-SDK
  HTTP/Claude/Codex control checks on Linux AMD64 and ARM64, preserving the ordinary
  Lab release manifest and closed SDK provenance guards.
- Include seven neutral effort agents, API/native configurations, an answer
  schema and a one-call Harness workflow in the wheel and source archive.
- Add explicit bounded live runs with atomic shared batch reservations, private
  receipts, retained partial observations and conservative unknown outcomes.
  Separate fixture control verification, live observations and answer grading;
  keep Gemma's positive efforts binary and ultra Codex-only.
- Refresh current installation/ownership documentation and preserve historical
  Qwen/Gemma live evidence. No new live inference or SDK publication is required.

## 0.9.1 — 2026-11-02

- Start Observatory as an idle authenticated monitor, discover your captured
  Chat/API and standalone workflow runs automatically, and keep watching after
  completion. Make demos explicit, pin replay until Follow live, and distinguish
  disconnected, stale, unavailable, live and retained events.
- Restore manually authenticated Safari/browser sessions with the exact verified
  Lab principal. Explain why oMLX keys cannot authenticate Lab, serialize browser
  handshakes, and preserve workflow output visibility by capturing timing/counts
  without raw agent text. Identify recorder calls whose timing was not captured.
- Preserve real-model token usage in both Observatory views by translating the
  local oMLX provider's exact empty prefill heartbeat into an SSE comment. Keep
  real model conflicts, usage payloads and recorder accounting qualification intact.

## 0.9.0 — 2026-11-01

- Enable streaming by default in Lab conversations, native workflow bindings,
  chat and local example profiles; preserve explicit buffered opt-out and exact
  legacy binding identities for retained sessions and proposals.
- Restore authorized local-launcher connections after reload with a bounded
  same-origin session, validate manual credentials, and expose reconnect controls
  after authentication failure instead of leaving a nonworking Start button.

- Show actual streamed generation in both Observatory views: returning output
  packets, provisional text, arrival marks, a character curve, first-output wait
  and gaps, with pause/replay and separately qualified run-wide token totals.
- Bound owner-only output observations and preserve interrupted/truncated
  uncertainty. Support an explicit one-request launcher allowance while keeping
  ordinary per-turn reservations independent of cumulative session budgets.
- Allow bounded execution headroom for the full conversation recovery suite on
  shared CI runners and identify deadline failures in safe receipts.

## 0.8.0 — 2026-10-31

- Add the source/complete-archive execution Observatory: 3D Live and Inspect
  views, Blender-authored assets, owner-authorized message previews and bounded
  Runtime/Harness observations with separately qualified provider usage counts.
- Preserve unresolved workflow-start intent in the observations API, return
  proper static-resource 404s, and require complete source assets, licenses and
  texture/model provenance in distribution qualification.
- Preserve Runtime 0.9.8, Harness 0.9.4, both adapter pins and existing Explorer,
  execution, authorization, accounting and recovery behavior.

- Update SHA-pinned GitHub Actions to stable Node 24 releases, removing the
  deprecated action-runtime warnings while retaining the acceptance matrix,
  full checkout history, read-only permissions and artifact retention settings.

- Document the published Lab 0.7.0 artifacts, exact-source qualification and
  clean public-wheel/rebuilt-source verification with Runtime 0.9.8, including
  installed Explorer documentation, playback and bounded synthetic live controls.

## 0.7.0 — 2026-10-25

- Release Explorer and guided onboarding with the unchanged public Runtime 0.9.8
  SDK train. Bundle visual documentation, playback, fonts and styles for installed
  consumers, with no Node requirement at runtime.
- Preserve full checkout history during browser CI by disabling optional
  Playwright Git metadata capture, and require a full-history preflight.

- Keep chapter navigation and receipt inspection independent: changing chapters
  opens documentation, and polling preserves historical receipt selection after
  the current request completes without weakening lost-response recovery.

- Replace Explorer's IBM Plex fonts with locally bundled Instrument Sans and
  Geist Mono. Keep the chapter frame and Previous/Next controls within the
  window; scroll longer content inside and reset its position on navigation.

- Refine Explorer typography, graph selection and reading panels; add a
  persistent System/Light/Dark appearance switcher with system-change support
  and a working fallback when browser storage is restricted.

- Add Prosaic Explorer: bundled visual ecosystem documentation, eight safe
  playback scenarios and explicitly authorized single-agent unified-pool runs.
  Retain durable allowance, request identity, cancellation evidence and offline
  reconciliation without replaying partial work.
- Add the guided quickstart and first-workflow example, README integration map,
  clean installed-asset smoke and locked frontend/browser acceptance checks.
  Published 0.6.2 artifacts and SDK pins remain unchanged.

## 0.6.2 — 2026-10-25

- Make the unified benchmark's `--local-timeout` configurable within 1–300
  seconds, retaining the 180s default, fixed native/pool deadlines and existing
  grants/budgets. Record the selected deadline in plans, samples and reports.
- Preserve fractional timeout precision in human-readable report limitations.
- Document the audited Lab 0.6.1 / Runtime 0.9.8 240s study: 27/27 successes,
  unchanged Markdown/inputs, 27 controlled skips and zero provider-triggered
  fallbacks. The study used a disclosed private deadline-only driver because
  published Lab 0.6.1 fixes the local deadline at 180s.

## 0.6.1 — 2026-10-25

- Package the SDK payload auditor so the installed native/unified evaluation CLI
  works without repository scripts. Preserve the source audit command and strict
  tamper checks, and require all four installed fixture lanes in clean wheel and
  rebuilt-sdist qualification. SDK pins and historical release bytes are unchanged.
- Verify the published wheel and rebuilt public source archive in clean installs
  with Runtime 0.9.8: 51 standalone checks each, quota fallback/cooldowns and no
  partial-work replay, verified cleanup and zero live provider calls. See the
  [release verification](docs/verification/release-0.6.1-2026-10-25.md).

## 0.6.0 — 2026-10-24

- Record two released Runtime 0.9.8 live CLI studies: 54/54 successful assignments
  across Claude, Codex and local, with success/latency comparisons, controlled
  cooldown evidence and unchanged Markdown, inputs and 180s local deadlines.

- Adopt released Runtime 0.9.8 with native/unified pools, retaining the other four
  SDK pins. Require installed native/unified acceptance in public CI and preserve
  the pre-unified manifest and closed provenance profile for historical replay.

- Add opt-in unified Runtime candidate acceptance, CLI pool benchmarking and
  provider-shaped quota/no-replay tests, with explicit policies and private
  bounded allowances. Preserve released SDK pins and historical measurements.
- Add a disabled-by-default Castle memory provider with owner-bound FTS recall,
  frozen evidence across Harness review/resume, explicit unavailable-memory
  policy, installed-stack qualification and a beginner walkthrough. Castle
  remains an optional candidate; SUE and SOAR stay outside the provider path.

- Adopt the verified public Runtime 0.9.7 / Harness 0.9.4 train with Core 0.4.1
  and unchanged PostgreSQL adapter pins. Historical manifests/evidence retain
  their original versions.
- Add durable failure isolation and explicit receipt recovery, one-shot trusted
  host approval, and trajectory evaluation separating SDK observations from
  independently verified host outcomes.

- Add provider-neutral sandboxed CLI admission and actual OS canaries, bounded
  same-group cleanup witnesses, private receipt inspection and required Linux
  backend qualification. Explicitly refuse unsupported hard resource controls.

- Add provider-neutral typed evidence, bounded context/continuation, scoped
  memory, tool-error diagnostics, role qualification and bounded correction
  examples with a no-critic baseline. Consumers own evidence policy and model
  qualification; memory and correction stay opt-in and experimental.
- Fix the correction usage guard for complete numeric counts whose pricing
  status is unsupported. Unavailable counts stop work; role costs preserve
  known counts independently of pricing support. Policy v2 keeps historical
  evidence separate. Offline qualification does not establish model benefit.

- Add opt-in version-2 continuation planning: quoted slots guide context
  selection while shared Runtime admission enforces actual remaining allowance.
- Preserve fixed case/cumulative limits, version-1 defaults and no-inference
  receipt recovery. Memory efficacy remains unproven; offline qualification
  does not establish live model benefit.

## 0.5.0 — 2026-10-17

- Add opt-in agent-quality and controlled retrieval-memory evaluation commands,
  strict evidence checks, bounded allowances and immutable recovery/replay.
- Publish synthetic reference cases and qualified findings with explicit model
  limitations; memory remains experimental and is not enabled by default.
- Exercise both new examples in installed-wheel and rebuilt-sdist release gates.

- Conversation candidate host boundaries: authenticated closed HTTP contracts,
  retained-session creation/quota registry, explicit separate storage readiness,
  current grant checks and bounded history/usage projections.
- Deterministic conversation provider fixtures and pure twelve-request live
  conformance preflight with a shared allowance retaining unknown reservations.
- Actual installed SDK conversation journey, failed user correction retention,
  host-only workflow attachment, phase-aware selection/approval and zero-tool
  interpretation with a meaningfully registered consequential handler.
- Required conversation lane for PostgreSQL permissions, sealed capacities,
  retained quotas and exact-owned worker recovery. Lab target is 0.5.0;
  exact platform and local-model evidence is recorded in the verification ledger;
  publication and ordinary public-index adoption remain pending.
- Runnable optional local/hosted conformance command with nondurable diagnostic
  accounting, persistent bounded allowance and no external business effect.
- Explicit host-selected workflow tier and independent profile/model, call-ID,
  frozen-context and immutable-receipt checks in conversation conformance.
- Balanced preparation of accepted JSON context followed by strong-tier
  consumption on a fresh replica, with exact immutable artifact bindings and no
  shared workspace. Native acceptance now requires 54 cases; the combined
  conversation candidate requires 326 cases per platform/database cell.

## 0.4.0 — 2026-10-11

- Native provider transport faults before/after consequential tools and live SQL
  partition recovery with observed lease takeover and late-owner fencing.
- Populated native logical restoration of proposals, structured pauses, saved
  receipts and completed/uncertain tool evidence on a fresh replica.
- Deterministic default/balanced/strong tier routing, bounded opted-in local Qwen
  smoke, and required ordinary PyPI consumer adoption with dependency resolution.
- New acceptance collection contract of 230 cases per platform/database cell;
  actual qualification is recorded separately in the milestone ledger.
- Correct native recovery CLI application imports in SDK-only environments and
  public adoption isolation from mixed-case/system proxies, netrc and keyring.
- Measure capacity across two three-second fairness windows and 18 workflows,
  retaining the two-second latency SLO and all correctness/accounting gates.
- Qualify milestones 1 and 2 at source `8f60c58`: 920 required cases across four
  Linux/database cells, zero failures/test skips, 32+4 verified cleanups; 744
  source tests per cell and actual local Qwen tier routing passed.

## 0.3.0 — 2026-10-11

- Native workflow catalogue, proposal admission and execution through public
  Harness APIs, with private host bindings and structured human responses.
- Retained workflow bundles, owner-scoped idempotency and explicit schema v2→v3
  migration with recovery of states generated by the original Lab 0.2.0 release.
- Finite provider/tool budgets, durable effect journaling and conservative
  reconciliation of uncertain starts and effects.
- Runnable native HTTP demo and required native persistence, workflow recovery,
  legacy upgrade and bounded qualification lanes on both Linux architectures.
- Adopt the published `b3-prosaic` patch family with exact original wheel hashes
  and source commits, fresh-environment installation and public workflow builder
  examples. All four released-package native cells passed at source `59ea44b`:
  864 required cases, zero failures/errors/skips and 32+4 verified cleanups.
- Correct version reporting for both coherent B3 and legacy SDK installations.

## 0.2.0 — 2026-10-09

- Multiuser terminal traffic and separate accounting viewers; bounded open-loop
  stress profiles with independently reconciled calls and explicit SLO results.
- Trusted owner/tenant/billing binding, atomic idempotency, bounded HTTP/database
  admission and shared persistent reservation ceilings.
- Configurable OIDC/Keycloak introspection and Auth0 short-lived JWT verification,
  protected metrics, immutable non-root replicas and verified TLS ingress/drain.
- Explicit migrations, private backup/restore, uncertain-effect recovery and
  conservative retention copies that never delete unresolved evidence.
- Durable Lago outbox, fenced delivery and reconciliation against synthetic
  fixture charge rates, including duplicate/crash/conflict/unknown-evidence cases.
- Required release provenance and native AMD64/ARM64 PostgreSQL 16/18 gates:
  audit, identity, ingress and pinned Lago acceptance. No paid inference.

This is a bounded integration blueprint. Local/cloud identity deployment,
production certificates, HA/PITR/longer capacity qualification and customer
invoicing/payment collection require separate deployment acceptance.
