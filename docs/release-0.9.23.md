# Lab 0.9.23

The Lab now benchmarks file-backed conversation latency in CI with the scripted
loopback provider. The workflow runs when the release manifests or benchmark
inputs change. It publishes per-turn and session medians and keeps the raw
measurements for 90 days. Timing has no release threshold.
[Benchmark guide](conversation-performance.md) · [Benchmark PR](https://github.com/B3Cognition/prosaic-integration-lab/pull/80)

The published SDK family is Core 0.5.1, Runtime 0.9.31, Harness 0.9.22, Runtime
PostgreSQL 0.3.0, and Harness PostgreSQL 0.4.6. The archived baseline uses Runtime
0.9.28 and Harness 0.9.20 with the same Core and PostgreSQL adapters.

In the first hosted run, median total send time for an eight-turn session
fell from 51.537 s to 11.517 s. All 96 turns completed four context-pack reads
and five scripted provider requests. This measures the file-backed workload
with synthetic model responses.
[CI benchmark and artifact](https://github.com/B3Cognition/prosaic-integration-lab/actions/runs/46287239107)

The [required acceptance matrix](release-gates.md) covers 14 lanes on AMD64 and
ARM64 with PostgreSQL 16 and 18. The release includes the qualified Lab wheel,
source archive, verification evidence, and Linux image digests.
[Release downloads](https://github.com/B3Cognition/prosaic-integration-lab/releases/tag/v0.9.23)
