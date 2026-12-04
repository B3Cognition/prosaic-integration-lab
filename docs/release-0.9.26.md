# Lab 0.9.26

The [blueprint suite](feature-blueprints.md#lab-0926-feature-map) uses Runtime
0.9.32 and Harness 0.9.23. The rule-admission example checks bare counts and
percentages with `numbers="all"` on both synthetic provider protocols. The
revision-review example opts in to declared schema paths in retry feedback.
The workflow-enforcement example uses stable test fingerprints across
ephemeral ports and verifies that the production fingerprint still refuses
resume after a port change.

Lab requires Python 3.12 or newer. The
[release manifest](../dependencies/releases.json) pins Core 0.5.1, Runtime
0.9.32, Harness 0.9.23, Runtime PostgreSQL 0.3.0, and Harness PostgreSQL
0.4.6. Use those checksummed wheels to reproduce the acceptance suite. The
SDK audit also verifies the installed reference files shipped with Runtime
and Harness. This Lab release requires no database migration. Changing
`numbers` requires readmitting affected rule bindings. Changing
`schema_feedback` changes the workflow fingerprint and requires a new run.

The [Castle walkthrough](castle-quickstart.md) uses the published Castle
adapter and worker. Its CI runs on AMD64 and ARM64.

The [required acceptance matrix](release-gates.md) covers 450 synthetic
real-stack cases per cell across AMD64 and ARM64 with PostgreSQL 16 and 18.
Release downloads include the Lab wheel, source distribution, qualification
evidence, and verified Linux image digests.
[Release downloads](https://github.com/B3Cognition/prosaic-integration-lab/releases/tag/v0.9.26)
