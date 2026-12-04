"""Opt-in provider-request retry and typed turn failures; printing or copying makes no provider call."""
from dataclasses import replace
from pathlib import Path

from prosaic import inspect_artifact
from prosaic_runtime import CustomTool, ProsaicArtifact, ProsaicRuntime, RunPolicy, RuntimeConfig

PROJECT = Path(__file__).resolve().parent
SHELVES = {'rice': 'B2', 'lentils': 'C4'}
# One turn's bounds. A re-sent provider request counts against both, like any other request.
POLICY = RunPolicy(allowed_tools=frozenset({'find_shelf'}), timeout_s=20, max_tool_rounds=2,
                   max_provider_requests=4, max_tool_calls=2)
FAILURE_FIELDS = ('code', 'cause', 'provider_status', 'retry_after_s', 'transient', 'retryable', 'before_output')


class ShelfLookup:
    """Read-only synthetic lookup. ``calls`` counts executions, so a host can see a re-send ran no tool."""

    def __init__(self, shelves=SHELVES):
        self.shelves, self.calls = dict(shelves), 0

    def __call__(self, arguments):
        self.calls += 1
        return {'item': arguments['item'], 'shelf': self.shelves.get(arguments['item'])}

    def tool(self):
        return CustomTool('find_shelf', 'Find the shelf that holds a pantry item.',
            {'type': 'object', 'required': ['item'], 'additionalProperties': False,
             'properties': {'item': {'type': 'string', 'maxLength': 64}}}, self, '1', max_result_bytes=1024)


def load_agent(project=PROJECT):
    value = inspect_artifact(Path(project), 'subagents/pantry-helper.md')
    if not value.get('ok'):
        raise ValueError('cannot inspect pantry agent')
    return ProsaicArtifact.from_inspection(value['data'])


def build_runtime(lookup, *, project=PROJECT, base_url=None, provider=None, provider_retries=2):
    """``provider_retries`` (0 to 3) lets Runtime re-send one failed provider request per retry; 0 is off."""
    try:
        from prosaic_runtime import TurnFailure  # noqa: F401 - present from Runtime 0.9.32
    except ImportError as exc:
        raise ValueError('Runtime 0.9.32 or later is required') from exc
    project = Path(project)
    config = RuntimeConfig.load(project / 'runtime.yml')
    name = config.default_profile
    changes = {key: value for key, value in (('base_url', base_url), ('provider', provider)) if value is not None}
    config = replace(config, profiles={**config.profiles, name: replace(config.profiles[name], **changes)})
    return ProsaicRuntime(config, source=project / '.prosaic', custom_tools={'find_shelf': lookup.tool()},
                          provider_retries=provider_retries)


def ask(runtime, agent, message, *, policy=POLICY):
    return runtime.turn(agent, message=message, policy=policy)


def retry_report(turn):
    """Operator view of a turn: the typed failure and the re-sends, never bodies, headers or tool results."""
    evidence = turn.evidence.to_dict()
    return {
        'failure': None if turn.failure is None else {key: getattr(turn.failure, key) for key in FAILURE_FIELDS},
        'providerRetriesUsed': turn.provider_retries_used,
        'providerRetryCauses': list(turn.provider_retry_causes),
        'providerAttempts': evidence['providerAttempts'],
        'toolAttempts': evidence['toolAttempts'],
    }


def may_repeat_turn(turn, *, tools_idempotent=False):
    """Whether this host would run the whole turn again; Runtime never does.

    ``failure.retryable`` only says Runtime may re-send the one provider request that failed. Running the turn
    again repeats every tool call that already ran in it, so the host decides from its tools' effects: only a
    ``transient`` failure, and only when no tool ran or the tools are idempotent.
    """
    failure = turn.failure
    if failure is None or not failure.transient:
        return False
    return tools_idempotent or turn.evidence.to_dict()['toolAttempts'] == 0


def main():
    import argparse
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live', action='store_true')
    parser.add_argument('message', nargs='?', default='Where is the rice?')
    args = parser.parse_args()
    if not args.live:
        parser.error('--live is required to contact the configured endpoint')
    lookup = ShelfLookup()
    turn = ask(build_runtime(lookup), load_agent(), args.message)
    print(json.dumps({**retry_report(turn), 'toolExecutions': lookup.calls}, sort_keys=True))
    if turn.failure is not None:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
