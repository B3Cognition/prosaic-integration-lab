# Conversation performance benchmark

Compare two sets of published SDK wheels on a multi-turn context-pack workload
based on [Harness PR #40](https://github.com/B3Cognition/prosaic-harness/pull/40).
The [baseline manifest](../dependencies/releases-pre-runtime-0.9.31.json) pins
Runtime 0.9.28 and Harness 0.9.20. The [active manifest](../dependencies/releases.json)
selects the current SDK versions. Both sets run on the same host with shared
dependencies pinned by checksum.

Run the benchmark on Linux or macOS with Python 3.12 and access to PyPI.

```sh
python3.12 scripts/conversation_performance.py --output reports/conversation-performance.json
```

The command builds two temporary Python environments. Each sample starts a new
process and file-backed session. A scripted OpenAI-compatible provider binds to
loopback and returns four context-pack read requests and a final answer per turn.
The runner validates all four tool results and the five provider requests before
accepting a sample. The fixture supports two to eight turns under its fixed
session policy. The default runs eight turns and three samples per version.
The order alternates between versions to reduce the effect of host load changing
during the benchmark. For a shorter check, pass `--turns 2 --repetitions 1`.

The JSON report records the SDK wheel versions and checksums, manifest and
dependency lock digests, and the runner platform. Each turn includes latency,
canonical session snapshot size, provider requests, and successful tool calls. Only
`Conversation.send()` is timed. Setup and the snapshot read for size measurement
happen outside the timer. Summaries include the median for each turn and the
median total send time per session. The difference between the final and first
median latency divided by the number of turn intervals estimates how much
latency each additional turn adds over this workload.

The [Conversation performance workflow](../.github/workflows/conversation-performance.yml)
runs six samples per SDK family on pull requests and main-branch pushes that
touch a release manifest or benchmark inputs. It can also be run manually.
The job summary shows median latencies, and the `conversation-performance` JSON
artifact is retained for 90 days. Timing has no pass/fail threshold. The scripted
provider requires no credentials and results describe the file-backed SDK workload.

On an arm64 macOS host with Python 3.12.15, six samples per SDK family produced
these medians. Both families finished turn eight with a
261,180-byte snapshot and completed five provider requests and four evidence
reads on every turn.

| Runtime / Harness | Turn 1 | Turn 4 | Turn 8 | Total send time per session |
| --- | ---: | ---: | ---: | ---: |
| 0.9.28 / 0.9.20 | 1.761 s | 5.964 s | 11.241 s | 52.937 s |
| 0.9.31 / 0.9.22 | 0.682 s | 1.363 s | 2.212 s | 11.737 s |
