# Prosaic Castle pipeline patterns

Use the independent Prosaic Castle provider to retrieve the exact text behind a
past decision. A release handoff can cite the original reason for a dependency
choice, and a reviewed workflow can keep that evidence fixed across a pause.

The worker uses scoped, read-only LanceDB full-text search. Install
[Prosaic Castle 4.0.0](https://pypi.org/project/prosaic-castle/4.0.0/) in the worker
environment and the [Lab adapter 0.1.1](https://pypi.org/project/b3-prosaic-memory-castle/0.1.1/)
in the separate Lab host environment. The worker distribution owns the
`prosaic_castle` namespace and `prosaic-castle*` commands. It can coexist with
`cognitive-castle` in the same worker environment and read compatible existing
palaces. The walkthrough needs only the Prosaic Castle provider. SUE is a
separate pilot.
[Provider setup and compatibility](https://github.com/B3Cognition/prosaic-castle/blob/v4.0.0/PROSAIC_CASTLE.md)

## Try scoped recall with synthetic notes

Use Python 3.12 and a POSIX shell on macOS 12+ with native Apple Silicon
Python, or on Linux AMD64/ARM64 with glibc 2.28 or later. Run the commands
from the Integration Lab repository root. The [worker lock](../dependencies/castle-worker.lock)
pins the PyPI wheels and SHA-256 hashes for the worker and its dependencies.
On macOS, `mktemp` can return a path under the `/var` symlink. The `pwd -P`
step resolves the physical path for the worker and palace.

```sh
CASTLE_WORK="$(mktemp -d)"
CASTLE_WORK="$(cd "$CASTLE_WORK" && pwd -P)"
python3.12 -m venv "$CASTLE_WORK/worker"
WORKER_PY="$CASTLE_WORK/worker/bin/python"
"$WORKER_PY" -m pip --isolated install --index-url https://pypi.org/simple \
  --only-binary=:all: --require-hashes -r dependencies/castle-worker.lock
"$WORKER_PY" -m pip check
"$CASTLE_WORK/worker/bin/prosaic-castle" --version
```

The version check should print `Prosaic Castle 4.0.0`. Installation needs
internet access. Recall needs no model download, API key or database server.

## Freeze evidence before asking for approval

From the Lab root, complete [the Lab setup](quickstart.md#setup-once) to install
its checksum-pinned public SDKs and set `LAB_PY`. Use the same terminal for the
worker variables above. The [adapter lock](../dependencies/castle-adapter.lock)
pins the PyPI wheel and hash. Install it into the Lab host with `--no-deps`
to keep the SDK versions selected by Lab, then run the walkthrough.

```sh
"$LAB_PY" -m pip --isolated install --index-url https://pypi.org/simple \
  --only-binary=:all: --no-deps --require-hashes -r dependencies/castle-adapter.lock
"$LAB_PY" -m pip check
"$LAB_PY" -I examples/castle_memory_demo.py --enable --prosaic-castle \
  --worker-python "$WORKER_PY" --directory "$CASTLE_WORK/review-demo"
```

The demo retrieves “Atlas chose SQLite”, saves the exact source with its hash,
and pauses before any inference. It closes the worker, changes the note to
PostgreSQL, and resumes with memory disabled. Expect `status_before_review` to be
`waiting`, `status_after_resume` to be `completed`, and
`frozen_snapshot_preserved` to be `true`. The one model-shaped call goes to an
owned loopback fixture. The example uses a file-backed run store and synthetic
notes. The run directory remains available for inspection.

The [walkthrough CI](../.github/workflows/castle-walkthrough.yml) installs these
same locks in separate environments and runs the demo on native Linux AMD64
and ARM64.

When adapting the [example](../examples/castle_memory_demo.py), derive the
namespace and allowed wings from trusted application context. Treat search
hits as candidates and bind the selected record ID, revision and text hash
before saving the evidence. Keep the saved quote with the approved run revision
on resume. Start a new review to select updated evidence. An empty scoped
search and an unavailable provider are distinct statuses.
