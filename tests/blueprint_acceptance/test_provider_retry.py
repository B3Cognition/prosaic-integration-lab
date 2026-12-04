"""Installed provider-retry blueprint: typed failures and Runtime re-sends on both synthetic provider wires."""
from dataclasses import replace
import os
from pathlib import Path
import runpy
import subprocess
import sys
import time

import pytest
from lab_runner.rule_admission.fixtures import scripted_provider

MESSAGE = 'Where is the rice?'


@pytest.fixture(autouse=True)
def loopback_only(monkeypatch):
    monkeypatch.setenv('NO_PROXY', '*')
    monkeypatch.setenv('no_proxy', '*')


@pytest.fixture(params=['openai-compatible', 'anthropic'])
def wire(request):
    return request.param


def copied(tmp_path):
    import lab_runner
    if os.environ.get('PROSAIC_BLUEPRINT_INSTALLED') == '1':
        assert Path(lab_runner.__file__).resolve().is_relative_to(Path(sys.prefix).resolve())
    from lab_runner.blueprints import copy_blueprint
    project = copy_blueprint('provider-retry', tmp_path / 'provider-retry')
    return project, runpy.run_path(str(project / 'host.py'))


def ask(host, project, provider, wire, *, retries=2, policy=None):
    """One turn through the copied host; returns the turn, the tool counter and the turn's wall time."""
    lookup = host['ShelfLookup']()
    runtime = host['build_runtime'](lookup, project=project, base_url=provider.url, provider=wire,
                                    provider_retries=retries)
    agent = host['load_agent'](project)
    started = time.monotonic()
    turn = host['ask'](runtime, agent, MESSAGE, policy=host['POLICY'] if policy is None else policy)
    return turn, lookup, time.monotonic() - started


def failure_fields(turn):
    failure = turn.failure
    return (failure.code, failure.cause, failure.provider_status, failure.retry_after_s,
            failure.transient, failure.retryable)


def test_a_rate_limit_after_one_tool_call_is_resent_once_and_the_tool_runs_once(tmp_path, wire):
    project, host = copied(tmp_path)
    policy = host['POLICY']
    with scripted_provider(wire) as provider:
        provider.queue_calls(('call-1', 'find_shelf', {'item': 'rice'}))
        provider.queue_status(429, retry_after=1)
        provider.queue_text('Rice is on shelf B2.')
        turn, lookup, elapsed = ask(host, project, provider, wire)
    assert turn.result.exit_code == 0 and turn.failure is None
    assert turn.result.stdout.strip() == 'Rice is on shelf B2.'
    assert lookup.calls == 1
    # The re-send is the exact request that failed, tool result included; no tool ran for it.
    assert len(provider.raw_requests) == 3 and provider.raw_requests[2] == provider.raw_requests[1]
    assert b'B2' in provider.raw_requests[2]
    assert host['retry_report'](turn) == {'failure': None, 'providerRetriesUsed': 1,
        'providerRetryCauses': ['httpStatus'], 'providerAttempts': 3, 'toolAttempts': 1}
    assert 3 <= policy.max_provider_requests
    # Retry-After: 1 was waited for, and the whole turn stayed inside its deadline.
    assert 1.0 <= elapsed < policy.timeout_s


def test_an_unauthorized_reply_is_a_typed_failure_and_is_never_resent(tmp_path, wire):
    project, host = copied(tmp_path)
    with scripted_provider(wire) as provider:
        provider.queue_status(401, retry_after=1)
        provider.queue_text('never sent')
        turn, lookup, _ = ask(host, project, provider, wire)
    assert turn.result.exit_code != 0
    assert failure_fields(turn) == ('providerFailure', 'httpStatus', 401, 1.0, False, False)
    assert len(provider.raw_requests) == 1 and lookup.calls == 0
    assert (turn.provider_retries_used, turn.provider_retry_causes) == (0, ())
    assert host['may_repeat_turn'](turn) is False


@pytest.mark.parametrize('case', ['retries-off', 'request-budget', 'deadline'])
def test_a_rate_limit_that_cannot_be_resent_ends_the_turn_with_its_retry_hint(tmp_path, wire, case):
    project, host = copied(tmp_path)
    policy, retries, retry_after = host['POLICY'], 2, 1
    if case == 'retries-off':
        retries = 0
    elif case == 'request-budget':
        policy = replace(policy, max_provider_requests=2)  # No room for a third request.
    else:
        retry_after = 60  # Longer than the 20 s turn deadline: reported, not waited for.
    with scripted_provider(wire) as provider:
        provider.queue_calls(('call-1', 'find_shelf', {'item': 'rice'}))
        provider.queue_status(429, retry_after=retry_after)
        provider.queue_text('never sent')
        turn, lookup, elapsed = ask(host, project, provider, wire, retries=retries, policy=policy)
    assert failure_fields(turn) == ('providerFailure', 'httpStatus', 429, float(retry_after), True, True)
    assert len(provider.raw_requests) == 2 and lookup.calls == 1 and turn.provider_retries_used == 0
    assert elapsed < 1.0
    # retryable covered re-sending that one request. Running the whole turn again would repeat the lookup,
    # so the host decides from its tools' effects.
    assert host['may_repeat_turn'](turn) is False
    assert host['may_repeat_turn'](turn, tools_idempotent=True) is True


def test_a_reported_token_cap_ends_the_turn_before_any_resend(tmp_path, wire):
    """Pins current Runtime behaviour: a rejected request reports no usage, so a token cap ends the turn first."""
    project, host = copied(tmp_path)
    policy = replace(host['POLICY'], max_reported_tokens=1000)
    with scripted_provider(wire) as provider:
        provider.queue_calls(('call-1', 'find_shelf', {'item': 'rice'}))
        provider.queue_status(429, retry_after=1)
        provider.queue_text('never sent')
        turn, lookup, elapsed = ask(host, project, provider, wire, policy=policy)
    assert failure_fields(turn) == ('budgetExceeded', 'budget', 429, 1.0, False, False)
    assert turn.evidence.to_dict()['usageComplete'] is False
    assert len(provider.raw_requests) == 2 and lookup.calls == 1 and turn.provider_retries_used == 0
    assert elapsed < 1.0


@pytest.mark.parametrize('value', [-1, 4, True])
def test_the_retry_allowance_is_refused_outside_zero_to_three(tmp_path, value):
    project, host = copied(tmp_path)
    with pytest.raises(ValueError, match='provider_retries'):
        host['build_runtime'](host['ShelfLookup'](), project=project, provider_retries=value)


def test_copyable_cli_requires_live_opt_in(tmp_path):
    project, _ = copied(tmp_path)
    out = subprocess.run([sys.executable, str(project / 'host.py')], cwd=project, capture_output=True, text=True,
                         timeout=15)
    assert out.returncode != 0 and '--live is required' in out.stderr
