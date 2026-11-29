# Lab 0.9.22

Lab source builds use the published Runtime 0.9.31 and Harness 0.9.22
wheels. Runtime adds opt-in constrained correction for malformed tool calls.
Harness speeds up reads of context packs and conversation bindings.
[SDK adoption PR](https://github.com/B3Cognition/prosaic-integration-lab/pull/78)

The release manifest pins Core 0.5.1, Runtime PostgreSQL 0.3.0, and Harness
PostgreSQL 0.4.6 alongside the two updated wheels. For reproduction, the prior
Runtime 0.9.28 and Harness 0.9.20 family remains available in
`dependencies/releases-pre-runtime-0.9.31.json`.

The [required acceptance matrix](release-gates.md) covers 14 lanes on
AMD64 and ARM64 with PostgreSQL 16 and 18. The release includes the qualified
Lab wheel, source archive, verification evidence, and Linux image digests.
[Release downloads](https://github.com/B3Cognition/prosaic-integration-lab/releases/tag/v0.9.22)
