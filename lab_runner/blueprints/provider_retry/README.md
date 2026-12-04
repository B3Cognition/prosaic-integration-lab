# Provider-request retry and typed turn failures

Copy with `python -m lab_runner.blueprints copy provider-retry /private/project`.
Runtime 0.9.32 or later is required. Copying, importing `host.py` or building the
runtime makes no provider call. The default endpoint is an unused loopback port;
`python host.py --live` is an explicit one-turn opt-in after you configure your own
endpoint and model. The tests use a credential-free synthetic provider only.

## What it shows

A synthetic `pantry-helper` agent with one read-only tool, `find_shelf`. `ShelfLookup`
counts its executions so the host can see what ran.

`build_runtime(lookup, provider_retries=2)` lets Runtime re-send a failed provider
request inside the turn, at most twice per turn. Runtime re-sends only when the failure
is `retryable` (HTTP 429, 503 or 529, or a connection refused before any byte was sent)
and came before that request delivered output. The re-send carries the same bytes,
including tool results already in the turn, so no tool runs again. It waits
`max(Retry-After, backoff)` and starts only if the wait plus one second still fits the
turn deadline and `max_provider_requests` has room. Otherwise the turn ends at once
with the failure it had, `retry_after_s` included. `provider_retries=0` (the Runtime
default) turns this off.

Known limitation with Runtime 0.9.32: with a reported-token cap
(`RunPolicy(max_reported_tokens=...)`), a rejected request has no reported usage, so
Runtime ends the turn as `usage_unknown` (`budgetExceeded`, cause `budget`, with the
provider status and `retry_after_s` kept) before any re-send. This blueprint's policy
sets no such cap. A later Runtime counts a re-sent 429 or 529 as zero tokens and lists
`provider_retry_unbilled_usage_v1` in `ProsaicRuntime.capabilities`; this case changes
when the Lab adopts that release.

A failed turn carries `TurnResult.failure`, a `TurnFailure` with `code`, `cause`,
`provider_status`, `retry_after_s`, `transient`, `retryable` and `before_output`.
`retry_report(turn)` returns those fields with `provider_retries_used`,
`provider_retry_causes` and the turn's provider and tool attempt counts. It never
includes bodies, headers or tool results.

## `retryable` is not "run the turn again"

`failure.retryable` describes re-sending the one provider request that failed, which
Runtime does itself under `provider_retries`. It says nothing about running the whole
turn again. A turn that already ran a tool would run it again, so a whole-turn retry is
a separate host decision about tool effects. `may_repeat_turn(turn, tools_idempotent=False)`
is one such decision: only a `transient` failure, and only when no tool ran or the
host knows its tools are idempotent. Never repeat a turn whose failure is not
`transient`, such as an HTTP 401.

## Installed tests

`tests/blueprint_acceptance/test_provider_retry.py` copies this blueprint and runs it
against a scripted loopback provider on both the OpenAI-compatible and Anthropic wires:

| Case | Proves |
| --- | --- |
| `429` with `Retry-After: 1` after one tool call, then success, `provider_retries=2` | Three provider requests, the third identical to the failed second; the tool ran once; one re-send with cause `httpStatus`; the wait was honoured and the turn stayed within `max_provider_requests` and `timeout_s`. |
| `401` | A typed failure: `providerFailure`, `httpStatus`, status 401, not `transient`, not `retryable`; one request, no re-send, no tool run. |
| `429` with retries off, with no request budget left, or with `Retry-After` beyond the deadline | The turn ends at once with the typed `429` failure and its `retry_after_s`; no re-send; the host's whole-turn check refuses because the lookup already ran, unless the tools are idempotent. |
| `429` under `max_reported_tokens` | The Runtime 0.9.32 limitation above: `budgetExceeded` / `budget` with status 429 and `retry_after_s` kept, usage incomplete, no re-send, the tool ran once. |

See the Runtime guide's "What to retry and who retries it" section for the full
`cause` table.
