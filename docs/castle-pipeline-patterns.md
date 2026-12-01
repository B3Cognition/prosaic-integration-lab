# Castle pipeline patterns

Use Castle when a pipeline needs the exact words behind a past decision. A
release handoff can cite the original reason for a dependency choice, and a
workflow with human review can keep that evidence fixed across a pause.

## Recall a decision from a pipeline

Run the [Castle recall example](https://github.com/B3Cognition/cognitive-castle/blob/a35e5e7a22e1d9bc718c153ac68e4f536afa4529/examples/memory_recall.py)
on macOS with Python 3.10 or later. These commands start from a pinned public
source revision:

```bash
git init cognitive-castle
cd cognitive-castle
git fetch --depth 1 https://github.com/B3Cognition/cognitive-castle.git a35e5e7a22e1d9bc718c153ac68e4f536afa4529
git switch --detach FETCH_HEAD
python3 -m venv .venv
.venv/bin/python -m pip install '.[memory]'
.venv/bin/python examples/memory_recall.py --castle "$PWD/.venv/bin/castle"
```

Installation needs internet access. The run uses synthetic text in a
temporary SQLite palace and needs no API key, model, Lab installation or
database server.

The script writes a project note, recalls it by a search term and verifies the
complete text against the source hash. The JSON result has `source_id`,
`sha256` and `quote` fields. The quote starts with “Atlas chose SQLite”.

For an existing pipeline, copy these parts of the example:

1. Select the palace and trusted host in the application launcher. Take
   authorization and project scope from the application context.
2. Call `castle memory recall --input -` with a query and a small limit.
   Treat returned previews as candidates and read the complete selected text
   through `castle memory read --input -` with its source ID and expected hash.
3. Keep the idea that a source *said* something separate from whether it
   still holds. Check the current repository or authoritative record when
   current truth affects the decision.

Handle an empty search separately from a worker error or access refusal. A
pipeline whose result requires evidence should stop before producing an
unsupported conclusion. A pipeline with optional memory can continue and report
the gap. The supervised SQLite memory commands currently require macOS.
[Castle unified memory and platform limits](https://github.com/B3Cognition/cognitive-castle/blob/develop/docs/unified-memory.md)

## Freeze evidence before asking for approval

When a run can pause, persist the exact selected quote, source ID and hash with
the run state before opening review. Resume with that saved evidence and the
approved run revision. A new search can produce different evidence and should
start a new review. Private workflow state can contain exact source text, so
limit public run status to fields the caller is authorized to see.

The [Lab review walkthrough](castle-quickstart.md) shows this using Harness and
a synthetic model response. It changes the source after the pause and resumes
with the original quote while memory is disabled. The full walkthrough still
requires the checksum-pinned candidate worker and adapter wheels from the
maintainer. The source-only recall example above can run independently.
