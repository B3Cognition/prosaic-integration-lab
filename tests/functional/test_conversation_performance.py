import hashlib
import json

import pytest
import yaml

from lab_runner.conversation_performance import MAX_TURNS, run_conversation
from lab_runner import conversation_performance as workload
from scripts import conversation_performance as benchmark


def test_file_workload_grows_and_delivers_all_scripted_tool_results(tmp_path):
    rows = run_conversation(tmp_path, turns=2)

    assert [row['turn'] for row in rows] == [1, 2]
    assert [row['providerRequests'] for row in rows] == [5, 5]
    assert [row['toolCalls'] for row in rows] == [4, 4]
    assert 0 < rows[0]['snapshotBytes'] < rows[1]['snapshotBytes']
    assert all(row['elapsedNs'] > 0 for row in rows)


def test_workload_bounds_turns_before_opening_a_store(tmp_path):
    with pytest.raises(ValueError, match='turns must be between'):
        run_conversation(tmp_path, turns=MAX_TURNS + 1)

    assert not list(tmp_path.iterdir())


def test_default_cases_use_archived_and_active_sdk_manifests():
    cases = {label: benchmark.sdk_case(path) for label, path in benchmark.MANIFESTS.items()}
    for label, path in benchmark.MANIFESTS.items():
        assert cases[label]['manifestSha256'] == hashlib.sha256(path.read_bytes()).hexdigest()
        assert len(cases[label]['distributions']) == 5
    versions = {(case, item['distribution']): item['version']
                for case, details in cases.items() for item in details['distributions']}
    assert versions['baseline', 'b3-prosaic-runtime'] == '0.9.28'
    assert versions['baseline', 'b3-prosaic-harness'] == '0.9.20'
    active = json.loads((benchmark.ROOT / 'dependencies/releases.json').read_bytes())
    assert cases['current']['distributions'] == [
        {key: item[key] for key in ('distribution', 'version', 'sha256', 'filename')}
        for item in sorted(active['artifacts'], key=lambda item: item['distribution'])
    ]


def test_manifest_version_cannot_add_a_requirement_to_the_lock(tmp_path):
    path = tmp_path / 'invalid.json'
    manifest = json.loads((benchmark.ROOT / 'dependencies/releases.json').read_bytes())
    manifest['artifacts'][0]['version'] += '\n--extra-index-url https://example.invalid'
    path.write_text(json.dumps(manifest), encoding='utf-8')

    with pytest.raises(ValueError, match='SDK version'):
        benchmark.sdk_case(path)


def test_ci_tracks_changes_to_the_active_manifest():
    workflow = benchmark.ROOT / '.github/workflows/conversation-performance.yml'
    triggers = yaml.load(workflow.read_text(encoding='utf-8'), Loader=yaml.BaseLoader)['on']
    for event in ('pull_request', 'push'):
        for manifest in benchmark.MANIFESTS.values():
            assert str(manifest.relative_to(benchmark.ROOT)) in triggers[event]['paths']
    assert 'workflow_dispatch' in triggers


def test_summary_uses_paired_turn_and_session_medians():
    def run(case, first, last):
        return {'case': case, 'turns': [
            {'turn': number, 'elapsedNs': duration, 'snapshotBytes': number * 100,
             'providerRequests': 5, 'toolCalls': 4}
            for number, duration in enumerate((first, last), 1)
        ]}

    report = benchmark.summarize([
        run('baseline', 100, 400), run('current', 80, 400),
        run('current', 100, 200), run('baseline', 120, 500),
        run('baseline', 110, 440), run('current', 200, 180),
    ])

    assert report['baseline']['addedNsPerTurn'] == 330
    assert report['current']['addedNsPerTurn'] == 100
    assert report['current']['medianSessionElapsedNs'] == 380
    assert report['current']['turns'][1] == {
        'turn': 2, 'medianElapsedNs': 200, 'medianSnapshotBytes': 200,
    }


def test_store_comparison_rotates_sdk_and_store_order():
    matrix = [('baseline', 'file'), ('current', 'file'),
              ('current', 'postgres'), ('baseline', 'postgres')]
    orders = [benchmark.sample_order(index, ('file', 'postgres')) for index in range(4)]
    assert orders[0] == matrix
    for position in range(4):
        assert {order[position] for order in orders} == set(matrix)
    assert benchmark.sample_order(1, ('file',)) == [('current', 'file'), ('baseline', 'file')]


def test_store_summary_compares_each_sdk_independently():
    runs = [
        {'case': case, 'store': store, 'turns': [
            {'elapsedNs': duration, 'snapshotBytes': 100},
            {'elapsedNs': duration * 2, 'snapshotBytes': 200},
        ]}
        for store, case, duration in [
            ('file', 'baseline', 100), ('file', 'current', 40),
            ('postgres', 'baseline', 50), ('postgres', 'current', 45),
        ]
    ]
    summary = benchmark.summarize_by_store(runs, ('file', 'postgres'))
    assert summary['file']['baseline']['medianSessionElapsedNs'] == 300
    assert summary['postgres']['baseline']['medianSessionElapsedNs'] == 150
    assert summary['file']['current']['medianSessionElapsedNs'] == 120
    assert summary['postgres']['current']['medianSessionElapsedNs'] == 135


@pytest.mark.parametrize('dsn', ['host=192.0.2.5', 'host=127.0.0.1 hostaddr=192.0.2.5',
                                 'host=127.0.0.1,192.0.2.5', 'service=somewhere host=127.0.0.1'])
def test_postgres_benchmark_refuses_non_loopback_or_indirect_connections(dsn):
    with pytest.raises(ValueError, match='explicit loopback'):
        workload.postgres_admin_dsn(dsn)
