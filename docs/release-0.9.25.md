# Lab 0.9.25

The reasoning receipt test now exercises the timing collision deterministically.
It verifies two 423 ms durations and excludes those verified fields from the
leakage scan. The test still checks the receipt for the synthetic endpoint,
prompt, and answer, and verifies call allowance accounting.
[Reasoning test fix](https://github.com/B3Cognition/prosaic-integration-lab/pull/84)

Lab source builds use Core 0.5.1, Runtime 0.9.31, Harness 0.9.22, Runtime
PostgreSQL 0.3.0, and Harness PostgreSQL 0.4.6. The reasoning acceptance job
uses its separate checksum-pinned manifest with Runtime 0.9.23 and Harness
0.9.18. It runs scripted fixtures on AMD64 and ARM64.

The [required acceptance matrix](release-gates.md) covers 14 lanes on AMD64 and
ARM64 with PostgreSQL 16 and 18. The release includes the qualified Lab wheel,
source archive, verification evidence, and Linux image digests.
[Release downloads](https://github.com/B3Cognition/prosaic-integration-lab/releases/tag/v0.9.25)
