"""Compare the baseline and active published SDK families over loopback."""
import argparse
from contextlib import ExitStack
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import platform
import re
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'src')]

from lab_runner.conversation_performance import MAX_TURNS, TOOL_ROUNDS, postgres_fixture, run_conversation
from prosaic_integration_lab.dependencies import SDK_NAMES, manifest_digest, read_manifest
from scripts.verify_public_adoption import INDEX, isolated_environment, run, verify_report

MANIFESTS = {
    'baseline': ROOT / 'dependencies/releases-pre-runtime-0.9.31.json',
    'current': ROOT / 'dependencies/releases.json',
}
DEPENDENCIES = ROOT / 'dependencies/requirements.lock'
POSTGRES_ADMIN_ENV = 'PROSAIC_BENCHMARK_POSTGRES_DSN'
POSTGRES_RUNTIME_ENV = 'PROSAIC_BENCHMARK_POSTGRES_RUNTIME_DSN'


def sdk_case(path):
    sha256 = manifest_digest(path)
    artifacts = read_manifest(path)['artifacts']
    if {item.get('distribution') for item in artifacts} != {f'b3-{name}' for name in SDK_NAMES}:
        raise ValueError('benchmark requires the complete published SDK family')
    for item in artifacts:
        selected = item.get('version')
        if not isinstance(selected, str) or not re.fullmatch(r'[0-9][A-Za-z0-9.!+]*', selected):
            raise ValueError('invalid SDK version in benchmark manifest')
    if manifest_digest(path) != sha256:
        raise ValueError('benchmark manifest changed during selection')
    return {
        'manifestSha256': sha256,
        'distributions': [
            {key: item[key] for key in ('distribution', 'version', 'sha256', 'filename')}
            for item in sorted(artifacts, key=lambda item: item['distribution'])
        ],
    }


def summarize(runs):
    result = {}
    for case in MANIFESTS:
        samples = [sample['turns'] for sample in runs if sample['case'] == case]
        turns = [
            {'turn': number, 'medianElapsedNs': median(row['elapsedNs'] for row in rows),
             'medianSnapshotBytes': median(row['snapshotBytes'] for row in rows)}
            for number, rows in enumerate(zip(*samples, strict=True), 1)
        ]
        added = (turns[-1]['medianElapsedNs'] - turns[0]['medianElapsedNs']) / (len(turns) - 1)
        result[case] = {
            'turns': turns,
            'addedNsPerTurn': added,
            'medianSessionElapsedNs': median(sum(turn['elapsedNs'] for turn in sample) for sample in samples),
        }
    return result


def summarize_by_store(runs, stores):
    return {store: summarize([sample for sample in runs if sample['store'] == store]) for store in stores}


def sample_order(index, stores):
    baseline, current = MANIFESTS
    cases = [(baseline, stores[0]), (current, stores[0])]
    if len(stores) == 2:
        cases.extend([(current, stores[1]), (baseline, stores[1])])
    offset = index % len(cases)
    return cases[offset:] + cases[:offset]


def install_case(root, label, case, environment):
    venv = root / label
    lock = root / f'{label}.lock'
    install_report = root / f'{label}-install.json'
    lock.write_text(''.join(
        f"{item['distribution']}=={item['version']} --hash=sha256:{item['sha256']}\n"
        for item in case['distributions']
    ), encoding='utf-8')
    try:
        run([sys.executable, '-I', '-m', 'venv', venv], directory=root, environment=environment)
        interpreter = venv / 'bin/python'
        pip = [interpreter, '-I', '-m', 'pip', '--isolated', '--no-input', '--keyring-provider', 'disabled']
        run([*pip, 'install', '--index-url', INDEX, '--only-binary=:all:', '--require-hashes',
             '--report', install_report, '-r', DEPENDENCIES, '-r', lock],
            directory=root, environment=environment)
        verify_report(json.loads(install_report.read_bytes()), {'artifacts': case['distributions']})
        run([*pip, 'check'], directory=root, environment=environment)
    except ValueError:
        raise ValueError(f'could not verify the locked {label} SDK environment') from None
    return interpreter


def run_postgres_fixture(interpreter, root, environment, fixture_id, *, create):
    action = 'create' if create else 'drop'
    output = run([interpreter, '-I', Path(__file__).resolve(), '--postgres-fixture', action,
                  '--fixture-id', fixture_id], directory=root, environment=environment)
    return json.loads(output)


def compare(*, turns, repetitions, postgres_dsn=None):
    environment = {key: value for key, value in isolated_environment().items()
                   if not key.startswith(('PG', 'PROSAIC_BENCHMARK_POSTGRES_'))}
    cases = {label: sdk_case(path) for label, path in MANIFESTS.items()}
    stores = ('file', 'postgres') if postgres_dsn else ('file',)
    runs = []
    postgres_cases = {}
    with TemporaryDirectory(prefix='prosaic-conversation-performance-') as directory, ExitStack() as cleanup:
        root = Path(directory).resolve()
        interpreters = {label: install_case(root, label, case, environment) for label, case in cases.items()}
        if postgres_dsn:
            fixture_environment = {**environment, POSTGRES_ADMIN_ENV: postgres_dsn}
            for case, interpreter in interpreters.items():
                fixture_id = uuid4().hex
                cleanup.callback(run_postgres_fixture, interpreter, root, fixture_environment, fixture_id, create=False)
                postgres_cases[case] = run_postgres_fixture(
                    interpreter, root, fixture_environment, fixture_id, create=True,
                )
            server_versions = {fixture['serverVersionNum'] for fixture in postgres_cases.values()}
            if len(server_versions) != 1:
                raise ValueError('benchmark SDKs must use the same PostgreSQL server version')
        for index in range(repetitions):
            for case, store in sample_order(index, stores):
                print(f'Running {case} SDKs on {store}, sample {index + 1}/{repetitions}', file=sys.stderr)
                worker_env = environment
                if store == 'postgres':
                    worker_env = {**environment, POSTGRES_RUNTIME_ENV: postgres_cases[case]['dsn']}
                sample = subprocess.check_output([interpreters[case], '-I', Path(__file__).resolve(),
                                                  '--worker', case, '--store', store, '--turns', str(turns)],
                                                 cwd=root, env=worker_env, timeout=480)
                row = {'case': case, 'repetition': index + 1, 'turns': json.loads(sample)}
                if postgres_dsn:
                    row['store'] = store
                runs.append(row)
    report = {
        'schemaVersion': 2,
        'workload': {'turns': turns, 'repetitions': repetitions, 'toolRounds': TOOL_ROUNDS,
                     'store': 'file', 'provider': 'scripted-loopback'},
        'environment': {'system': platform.system(), 'machine': platform.machine(),
                        'python': platform.python_version(),
                        'dependencyLockSha256': hashlib.sha256(DEPENDENCIES.read_bytes()).hexdigest()},
        'cases': cases,
        'runs': runs,
    }
    if postgres_dsn:
        report['schemaVersion'] = 3
        del report['workload']['store']
        report['workload']['stores'] = list(stores)
        report['environment']['postgres'] = {
            'serverVersionNum': server_versions.pop(),
            'fsync': True,
            'synchronousCommit': True,
        }
        report['summary'] = summarize_by_store(runs, stores)
    else:
        report['summary'] = summarize(runs)
    return report


def markdown_summary(report):
    def sdk_label(case):
        versions = {item['distribution']: item['version'] for item in report['cases'][case]['distributions']}
        return f"Runtime {versions['b3-prosaic-runtime']} / Harness {versions['b3-prosaic-harness']}"

    stores = report['workload'].get('stores')
    columns = [f'{case.title()} ({sdk_label(case)})' for case in MANIFESTS]
    summaries = [report['summary'][case] for case in MANIFESTS] if not stores else [
        report['summary'][store][case] for case in MANIFESTS for store in stores
    ]
    if stores:
        columns = [f'{label} · {store}' for label in columns for store in stores]
    samples = report['workload']['repetitions']
    sample_label = 'sample' if samples == 1 else 'samples'
    sample_group = 'per SDK family and store' if stores else 'per SDK family'
    lines = [
        '## Conversation performance',
        '',
        f'Median latency across {samples} {sample_label} {sample_group} with scripted loopback responses.',
        '',
        '| Measurement | ' + ' | '.join(columns) + ' |',
        '| --- |' + ' ---: |' * len(columns),
    ]
    def timing_row(label, durations):
        return f'| {label} | ' + ' | '.join(f'{duration / 1e9:.3f} s' for duration in durations) + ' |'

    for turns in zip(*(summary['turns'] for summary in summaries), strict=True):
        lines.append(timing_row(f"Turn {turns[0]['turn']}", (turn['medianElapsedNs'] for turn in turns)))
    lines.append(timing_row('Total send time per session', (s['medianSessionElapsedNs'] for s in summaries)))
    lines.append(timing_row('Added latency per turn', (s['addedNsPerTurn'] for s in summaries)))
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='Path for the JSON report')
    parser.add_argument('--summary', type=Path, help='Path to append the Markdown summary')
    parser.add_argument('--turns', type=int, choices=range(2, MAX_TURNS + 1),
                        default=MAX_TURNS, metavar=f'2..{MAX_TURNS}')
    parser.add_argument('--repetitions', type=int, choices=range(1, 7), default=3, metavar='1..6')
    parser.add_argument('--postgres', action='store_true', help=f'Also measure PostgreSQL using {POSTGRES_ADMIN_ENV}')
    parser.add_argument('--worker', choices=MANIFESTS, help=argparse.SUPPRESS)
    parser.add_argument('--store', choices=('file', 'postgres'), default='file', help=argparse.SUPPRESS)
    parser.add_argument('--postgres-fixture', choices=('create', 'drop'), help=argparse.SUPPRESS)
    parser.add_argument('--fixture-id', help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.postgres_fixture:
        try:
            print(json.dumps(postgres_fixture(
                os.environ[POSTGRES_ADMIN_ENV], args.fixture_id, create=args.postgres_fixture == 'create',
            )))
        except Exception:
            raise SystemExit('PostgreSQL benchmark fixture operation failed') from None
        return
    if args.worker:
        for item in sdk_case(MANIFESTS[args.worker])['distributions']:
            if version(item['distribution']) != item['version']:
                raise ValueError('installed SDK family does not match the benchmark case')
        postgres_dsn = os.environ[POSTGRES_RUNTIME_ENV] if args.store == 'postgres' else None
        with TemporaryDirectory(prefix='prosaic-performance-session-') as directory:
            print(json.dumps(run_conversation(Path(directory).resolve(), turns=args.turns, postgres_dsn=postgres_dsn)))
        return
    if args.output is None:
        parser.error('--output is required')
    postgres_dsn = os.environ.get(POSTGRES_ADMIN_ENV) if args.postgres else None
    if args.postgres and not postgres_dsn:
        parser.error(f'--postgres requires {POSTGRES_ADMIN_ENV} for a disposable loopback PostgreSQL server')
    report = compare(turns=args.turns, repetitions=args.repetitions, postgres_dsn=postgres_dsn)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    if args.summary:
        with args.summary.open('a', encoding='utf-8') as summary:
            summary.write(markdown_summary(report))
    print(args.output)


if __name__ == '__main__':
    main()
