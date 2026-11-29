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
process and session. A scripted OpenAI-compatible provider binds to
loopback and returns four context-pack read requests and a final answer per turn.
The runner validates all four tool results and the five provider requests before
accepting a sample. The fixture supports two to eight turns under its fixed
session policy. The default runs eight turns and three samples per version.
The file-only run alternates between SDK families to reduce the effect of host
load changing during the benchmark. For a shorter check, pass
`--turns 2 --repetitions 1`.

## File and PostgreSQL comparison

Pass `--postgres` to run both stores for each SDK family. Use a disposable
loopback PostgreSQL server and provide an administrator DSN through
`PROSAIC_BENCHMARK_POSTGRES_DSN`. The following example uses the same PostgreSQL
16 image as CI.

```sh
(
  set -eu
  container=$(docker run --detach --rm --label org.prosaic.fixture=conversation-performance \
    --publish 127.0.0.1::5432 --env POSTGRES_PASSWORD=synthetic-only \
    postgres:16@sha256:ca0bd484cb98bf4b24eb1010e73fb3fcbd6714d240fbc1a10eea5b7dbecb641d)
  trap 'docker stop "$container" >/dev/null' EXIT
  for attempt in $(seq 1 30); do
    docker exec "$container" pg_isready -h 127.0.0.1 -U postgres >/dev/null && break
    sleep 1
  done
  docker exec "$container" pg_isready -h 127.0.0.1 -U postgres >/dev/null
  port=$(docker port "$container" 5432/tcp | cut -d: -f2)
  PROSAIC_BENCHMARK_POSTGRES_DSN="host=127.0.0.1 port=$port dbname=postgres user=postgres password=synthetic-only" \
    python3.12 scripts/conversation_performance.py --postgres \
      --output reports/conversation-performance-postgres.json
)
```

The runner creates and migrates a separate temporary database for each SDK
family, verifies `fsync` and `synchronous_commit`, and gives timed workers only
the credentials for their restricted session-store roles. Each sample starts a
new session. The order rotates across all four SDK and store combinations.
The runner verifies that its databases and roles are removed before publishing
the report. Both stores use the same provider responses and validate identical
tool pointers and request counts.

## Reading the report

The JSON report records the SDK wheel versions and checksums, manifest and
dependency lock digests, and the runner platform. Each turn includes latency,
canonical session snapshot size, provider requests, and successful tool calls. Only
`Conversation.send()` is timed. Setup and the snapshot read for size measurement
happen outside the timer. Summaries include the median for each turn and the
median total send time per session. The difference between the final and first
median latency divided by the number of turn intervals estimates how much
latency each additional turn adds over this workload.

File-only JSON retains schema version 2. Combined runs use schema version 3,
with a `store` on each sample and summaries indexed by store, then by SDK family.
The PostgreSQL server version and durability settings are recorded without the DSN.

The [Conversation performance workflow](../.github/workflows/conversation-performance.yml)
runs six samples per SDK family and store on pull requests and main-branch pushes that
touch a release manifest or benchmark inputs. It can also be run manually.
The job summary shows median latencies, and the `conversation-performance` JSON
artifact is retained for 90 days. Timing has no pass/fail threshold. The scripted
provider requires no credentials. The measurements describe one session at a
time with a local database and provider. A canonical snapshot size describes
the conversation payload and does not measure disk consumption.

## Local comparison

Four eight-turn samples per combination ran on arm64 macOS with Python
3.12.15 and PostgreSQL 16.15 in Docker. Both stores produced identical
canonical snapshot sizes at every turn. Each turn completed four context-pack
reads and five scripted provider requests.

| Runtime / Harness | File median send time per session | PostgreSQL median send time per session |
| --- | ---: | ---: |
| 0.9.28 / 0.9.20 | 53.270 s | 52.695 s |
| 0.9.31 / 0.9.22 | 11.967 s | 13.418 s |

## Earlier file-store measurements

On an arm64 macOS host with Python 3.12.15, six samples per SDK family produced
these medians. Both families finished turn eight with a
261,180-byte snapshot and completed five provider requests and four evidence
reads on every turn.

| Runtime / Harness | Turn 1 | Turn 4 | Turn 8 | Total send time per session |
| --- | ---: | ---: | ---: | ---: |
| 0.9.28 / 0.9.20 | 1.761 s | 5.964 s | 11.241 s | 52.937 s |
| 0.9.31 / 0.9.22 | 0.682 s | 1.363 s | 2.212 s | 11.737 s |
