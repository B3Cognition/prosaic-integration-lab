# Lab 0.9.24

The conversation benchmark now compares PostgreSQL and file-backed sessions
with the same scripted loopback provider. CI runs six eight-turn samples per
SDK and store combination. PostgreSQL uses a pinned image, disposable databases,
and restricted roles for the timed sessions. Timing is report-only.
[Benchmark guide](conversation-performance.md) · [Benchmark PR](https://github.com/B3Cognition/prosaic-integration-lab/pull/82)

The published SDK family is Core 0.5.1, Runtime 0.9.31, Harness 0.9.22, Runtime
PostgreSQL 0.3.0, and Harness PostgreSQL 0.4.6. The archived baseline uses
Runtime 0.9.28 and Harness 0.9.20 with the same Core and PostgreSQL adapters.
File-only reports use schema version 2. Combined reports use schema version
3 and group measurements by store and SDK family.

On GitHub's AMD64 Linux runner with PostgreSQL 16.15, the current SDKs had a
median eight-turn send time of 13.688 s with the file store and 14.883 s with
PostgreSQL. All 192 turns completed four context-pack reads and five scripted
provider requests with matching canonical snapshot sizes by turn.
[Hosted comparison](https://github.com/B3Cognition/prosaic-integration-lab/actions/runs/46301783975)

The [required acceptance matrix](release-gates.md) covers 14 lanes on AMD64 and
ARM64 with PostgreSQL 16 and 18. The release includes the qualified Lab wheel,
source archive, verification evidence, and Linux image digests.
[Release downloads](https://github.com/B3Cognition/prosaic-integration-lab/releases/tag/v0.9.24)
