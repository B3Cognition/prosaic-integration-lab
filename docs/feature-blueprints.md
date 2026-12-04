# Feature blueprints

Every capability added to a Lab release needs a copyable host example, an
installed-SDK acceptance test and a linked guide. The release checklist and
branch review must cover all three before publication. Blueprints use public
installed APIs; the Lab never supplies a second workflow or model engine.

## Next Lab release

This example uses the checksum-pinned Runtime 0.9.32 and Harness 0.9.23 wheels
already in the [active release manifest](../dependencies/releases.json).

| Capability | Copyable blueprint | What the installed test proves |
| --- | --- | --- |
| Provider-request retry and typed turn failures | `provider-retry` | A `429` with `Retry-After` after one tool call is re-sent once under `provider_retries=2` with the tool run once and the request and deadline budgets kept; a `401` is a typed failure that is never re-sent; a `429` that cannot be re-sent ends with its `retry_after_s`. Both provider wires. [Guide](../lab_runner/blueprints/provider_retry/README.md) |

## Lab 0.9.26 feature map

These examples use the checksum-pinned Runtime 0.9.32 and Harness 0.9.23
wheels in the [active release manifest](../dependencies/releases.json).

| Capability | Copyable blueprint | What the installed test proves |
| --- | --- | --- |
| Bare-number value checks | `rule-admission` | `numbers="all"` retries an invented count and percentage with only those figures echoed, and admits the grounded answer, on both provider wires. [Guide](rule-admission.md) |
| Declared schema paths in retry feedback | `revision-review` | `schema_feedback: declared_paths` names `$.findings[0].text` in the retry; without it the path stays `$.*[0].*`. [Guide](../lab_runner/blueprints/revision_review/README.md) |
| Stable test fingerprints | `workflow-enforcement` | `stable_fingerprint` is equal across two ephemeral loopback ports in YAML and native modes, while resume on the other port is refused by the production fingerprint. [Guide](workflow-enforcement.md) |

## Lab 0.9.21 feature map

| Capability | Copyable blueprint | What the installed test proves |
| --- | --- | --- |
| Bounded coordination | [`lab_runner/coordination_fixture.py`](../lab_runner/coordination_fixture.py) | 48 cases across Anthropic and OpenAI-compatible protocols and sequential and concurrent execution, with shared budget enforcement, scoped evidence, and network-disabled replay from both package paths. [Guide](bounded-coordination.md) |

## Lab 0.9.20 feature map

| Capability | Copyable blueprint | What the installed test proves |
| --- | --- | --- |
| Guarded recovery with bounded tool recovery | `guarded-recovery` | Both provider protocols preserve one required lookup, matching tool versions and resume without further dispatch. [Guide](guarded-recovery.md) |

## Lab 0.9.19 feature map

| Capability | Copyable blueprint | What the installed test proves |
| --- | --- | --- |
| Nemotron lookup correction | `nemotron-correction` | Correction-only wire grammar, one authorized read, grounded output and no-call resume. [Guide](nemotron-correction.md) |

## Lab 0.9.18 feature map

| Capability | Copyable blueprint | What the installed test proves |
| --- | --- | --- |
| Guarded recovery | `guarded-recovery` | One authorized lookup, two guard retries, bounded recovery receipts and resume refusal after options change. [Guide](guarded-recovery.md) |

## Lab 0.9.17 feature map

The checksum-pinned train is Core 0.5.1, Runtime 0.9.23, Harness 0.9.18,
Runtime recorder 0.3.0 and Harness store 0.4.5.

| Capability | Copyable blueprint | What the installed test proves |
| --- | --- | --- |
| Catalogue ontology | `catalogue-ontology` | Policy-scoped projection and the same authored workflow with or without an attachment. [Guide](catalogue-ontology.md) |
| Bounded delegation | `sub-agents` | Separate analyst and reviewer packs, typed observations and receipt-first recovery. [Guide](sub-agents.md) |
| MCP read tools | `mcp-client` | Host-approved alias dispatch, current authorization and offline receipt adoption on both provider wires. [Guide](mcp-client.md) |
| Parallel read tools | `parallel-tools` | Independent reads overlap within a bounded window, while guards and citations follow call order on both provider wires. [Guide](parallel-tools.md) |
| Safe tool events and captured citations | `tool-evidence` | Approved bounded display, typed results, captured selections, current permissions, durable reuse and fabricated-citation refusal on both provider protocols. [Guide](tool-evidence.md) |
| Sent reasoning-effort evidence | `sent-effort` | Actual HTTP/native controls and format, requested/default annotations, bounded retries/fallback, failure boundaries and durable file/PG no-call recovery without provider-compliance claims. [Guide](sent-reasoning-effort.md) |
| Accounting request metadata | `accounting-metadata` | Trusted run/variant labels reach prepare before dispatch, stay out of provider payloads, and remain frozen through file/PG resume and no-call receipt recovery. [Guide](accounting-request-metadata.md) |
| Per-call OpenAI-compatible headers | `request-headers` | Real HTTP receives `x-tokenproxy-no-cache: 1`; prompt bytes and artifact identity match the ordinary call; later calls do not inherit it; tool continuations retain it; unsupported transport refuses before dispatch |
| Workflow enforcement tags | `workflow-enforcement` | Content-versioned Guards inspect declared fresh accepted outputs; YAML/native and both wires prove bounded repair, cap1 refusal, human approval, version/freshness checks and file/PG no-call recovery. [Guide](workflow-enforcement.md) |
| Versioned cross-step review V1 | `revision-review` | Accepted first-review/revision dependencies limit findings to current flagged or changed IDs; bounded repair, human approval, version/freshness refusal and no-call recovery |
| Fee-format value enforcement v2 | `rule-admission` | Both synthetic wires retry invented `1.20 EUR`, `1.20 euros`, `120 cents`, then admit the supported EUR 0.40 answer; existing sign, tool and recovery checks remain |
| Effective conversation input caps | `conversation-caps` | Ordinary and interpreter caps are visible independently; real growing history stops at the tighter declared limit before another HTTP request |

```sh
python -m lab_runner.blueprints list
python -m lab_runner.blueprints copy sub-agents /private/my-delegation-host
python -m lab_runner.blueprints copy mcp-client /private/my-mcp-host
python -m lab_runner.blueprints copy parallel-tools /private/my-parallel-host
python -m lab_runner.blueprints copy tool-evidence /private/my-tool-host
python -m lab_runner.blueprints copy sent-effort /private/my-effort-host
python -m lab_runner.blueprints copy accounting-metadata /private/my-accounting-host
python -m lab_runner.blueprints copy workflow-enforcement /private/my-workflow-review
python -m lab_runner.blueprints copy request-headers /private/my-header-example
python -m lab_runner.blueprints copy revision-review /private/my-review-example
python -m lab_runner.blueprints copy conversation-caps /private/my-cap-example
python -m lab_runner.blueprints copy rule-admission /private/my-catalogue-example
python -m lab_runner.blueprints copy provider-retry /private/my-retry-example
```

The destination must not exist; copying never overwrites an application folder.
Both wheel and source archive carry the resources, including `.prosaic` files.
Copy into private application storage, then tailor the host policy and endpoint
configuration. Merely copying, inspecting or listing resources makes no model
calls. Header/review runners require explicit `--live` to execute a provider.
That option authorizes calls to the configured endpoint, so configure credentials
and budgets privately before using it. The cap CLI only inspects local bindings.

For credential-free demonstrations, obtain the matching Lab source archive and
install its exact locked dependencies and checksum-pinned SDK manifest, then run:

```sh
python -m pytest -q tests/blueprint_acceptance
```

The tests copy resources outside the package and use real public Core/Runtime/
Harness APIs with owned loopback provider fixtures. Installed qualification runs
with isolated Python on both Linux architectures; distribution checks repeat it
against wheel and rebuilt-source consumers. These are synthetic controls, not
live-provider certification or proof that a cache hint is honored by Tokenproxy.

The review policy and workflow originate in the Apache-2.0 Harness 0.9.11
[released example](https://github.com/B3Cognition/prosaic-harness/tree/v0.9.11/examples/revision-review).
Its validator uses a semantic V1 label plus the actual `checks.py` hash. The Lab
adapts its runner for isolated copy-out execution. It does not copy SDK engines.

Workflow enforcement V2 originates in the separate Harness 0.9.12 example and
retains V1 above. The SDK backlog tracks shipped capabilities and the next
follow-up, sub-agents. [Cerebro backlog](https://github.com/B3Cognition/prosaic-harness/blob/main/docs/cerebro-requests.md)

## Existing feature families

- [Reasoning-effort agents and API/native/workflow examples](reasoning-effort.md).
- [Native and unified profile pools](unified-runtime-pools.md), including bounded synthetic fallback and no replay after partial work.
- [Guarded conversations and catalogue tools](rule-admission.md), with file/PG recovery and explicit host guard registration.
- [Conversation, interpretation and recovery](conversations.md), with trusted host identity and explicit uncertain-call handling.
- [Conversation performance](conversation-performance.md), with a released-wheel comparison using the local provider fixture.
- [Sandboxed tools](sandboxed-tools.md), including the [Linux image policy and installed CLI witness](sandboxed-tools.md#qualify-the-linux-image).
- [Typed evidence](typed-handoffs.md) and [scoped memory](scoped-memory-context.md), each retaining its own verification limits.

Use each feature's guide and installed acceptance lane. New SDK versions do not
retroactively qualify historical snapshots or permit a partial upgrade of an
older Lab family. See [release scope](release-0.9.10.md) and
[release gates](release-gates.md).
