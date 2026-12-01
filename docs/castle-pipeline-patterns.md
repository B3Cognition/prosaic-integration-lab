# Prosaic Castle pipeline patterns

Use the independent Prosaic Castle provider to retrieve the exact text behind a
past decision. A release handoff can cite the original reason for a dependency
choice, and a reviewed workflow can keep that evidence fixed across a pause.

The worker uses scoped, read-only LanceDB full-text search. Install
`prosaic-castle` in the worker environment and `b3-prosaic-memory-castle`
in the separate Lab host environment. The worker distribution owns the
`prosaic_castle` namespace and `prosaic-castle*` commands. It can coexist with
`cognitive-castle` in the same worker environment and read compatible existing
palaces. The walkthrough needs only the Prosaic Castle provider. SUE is a
separate pilot.
[Provider setup and compatibility](https://github.com/B3Cognition/prosaic-castle/blob/95c29f52d50c1d31544cbc1ebb79963438d8ac66/PROSAIC_CASTLE.md)

## Try scoped recall with synthetic notes

Use Python 3.12 and a POSIX shell on macOS 12+ with native Apple Silicon
Python, or on Linux AMD64/ARM64 with glibc 2.28 or later. These are the platforms
with matching native dependencies for the walkthrough. The commands build
unpublished candidates from a pinned public source revision.
The builder compares the direct and sdist-rebuilt wheel payloads and records
their SHA-256 hashes in `qualification.json`. These builds have their own
hashes and provenance, separate from the historical Lab candidate manifest.
Use the physical workspace path returned by `pwd -P` for the worker and
palace. On macOS, `mktemp` can return a path under the `/var` symlink.

```sh
CASTLE_WORK="$(mktemp -d)"
CASTLE_WORK="$(cd "$CASTLE_WORK" && pwd -P)"
CASTLE_SRC="$CASTLE_WORK/prosaic-castle"
git init "$CASTLE_SRC"
git -C "$CASTLE_SRC" fetch --depth 1 https://github.com/B3Cognition/prosaic-castle.git 95c29f52d50c1d31544cbc1ebb79963438d8ac66
git -C "$CASTLE_SRC" switch --detach FETCH_HEAD

python3.12 -m venv "$CASTLE_WORK/build"
python3.12 -m venv "$CASTLE_WORK/worker"
BUILD_PY="$CASTLE_WORK/build/bin/python"
WORKER_PY="$CASTLE_WORK/worker/bin/python"
"$BUILD_PY" -m pip install build hatchling 'setuptools>=77' wheel
SOURCE_DATE_EPOCH=1700000000 "$BUILD_PY" "$CASTLE_SRC/scripts/ci_build_artifacts.py" \
  --project "$CASTLE_SRC" --output "$CASTLE_WORK/worker-artifacts"
SOURCE_DATE_EPOCH=1700000000 "$BUILD_PY" "$CASTLE_SRC/scripts/ci_build_artifacts.py" \
  --project "$CASTLE_SRC/adapters/prosaic" --output "$CASTLE_WORK/adapter-artifacts"
"$WORKER_PY" -m pip install 'lancedb==0.40.0' 'pyarrow==26.0.0' 'PyYAML==6.0.3' \
  "$CASTLE_WORK"/worker-artifacts/direct/*.whl
"$WORKER_PY" -m pip check
(cd "$CASTLE_WORK" && "$WORKER_PY" -I "$CASTLE_SRC/scripts/ci_installed_smoke.py" --component provider)
```

The smoke check opens a disposable palace, retrieves the approved note,
checks the exact text and SHA-256, and confirms that a wrong namespace,
disallowed wing, incomplete source and mismatched digest are refused.
Installation needs internet access. Recall needs no model download, API key
or database server.

## Freeze evidence before asking for approval

From the Lab root, complete [the Lab setup](quickstart.md#setup-once) to install
its checksum-pinned public SDKs and set `LAB_PY`. Use the same terminal for the
worker variables above. Then install the candidate adapter built from the same
source revision into the Lab host and run the walkthrough:

```sh
"$LAB_PY" -m pip install --no-deps "$CASTLE_WORK"/adapter-artifacts/direct/*.whl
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

When adapting the [example](../examples/castle_memory_demo.py), derive the
namespace and allowed wings from trusted application context. Treat search
hits as candidates and bind the selected record ID, revision and text hash
before saving the evidence. Keep the saved quote with the approved run revision
on resume. Start a new review to select updated evidence. An empty scoped
search and an unavailable provider are distinct statuses.
