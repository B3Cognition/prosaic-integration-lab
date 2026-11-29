"""Compare the baseline and active published SDK families over loopback."""
import argparse
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import platform
import re
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'src')]

from lab_runner.conversation_performance import MAX_TURNS, TOOL_ROUNDS, run_conversation
from prosaic_integration_lab.dependencies import SDK_NAMES, manifest_digest, read_manifest
from scripts.verify_public_adoption import INDEX, isolated_environment, run, verify_report

MANIFESTS = {
    'baseline': ROOT / 'dependencies/releases-pre-runtime-0.9.31.json',
    'current': ROOT / 'dependencies/releases.json',
}
DEPENDENCIES = ROOT / 'dependencies/requirements.lock'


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


def compare(*, turns, repetitions):
    environment = isolated_environment()
    cases = {label: sdk_case(path) for label, path in MANIFESTS.items()}
    runs = []
    with TemporaryDirectory(prefix='prosaic-conversation-performance-') as directory:
        root = Path(directory).resolve()
        interpreters = {label: install_case(root, label, case, environment) for label, case in cases.items()}
        for index in range(repetitions):
            order = list(cases)
            if index % 2:
                order.reverse()
            for case in order:
                print(f'Running {case} SDKs, sample {index + 1}/{repetitions}', file=sys.stderr)
                sample = subprocess.check_output([interpreters[case], '-I', Path(__file__).resolve(),
                                                  '--worker', case, '--turns', str(turns)],
                                                 cwd=root, env=environment, timeout=480)
                runs.append({'case': case, 'repetition': index + 1, 'turns': json.loads(sample)})
    return {
        'schemaVersion': 2,
        'workload': {'turns': turns, 'repetitions': repetitions, 'toolRounds': TOOL_ROUNDS,
                     'store': 'file', 'provider': 'scripted-loopback'},
        'environment': {'system': platform.system(), 'machine': platform.machine(),
                        'python': platform.python_version(),
                        'dependencyLockSha256': hashlib.sha256(DEPENDENCIES.read_bytes()).hexdigest()},
        'cases': cases,
        'runs': runs,
        'summary': summarize(runs),
    }


def markdown_summary(report):
    def sdk_label(case):
        versions = {item['distribution']: item['version'] for item in report['cases'][case]['distributions']}
        return f"Runtime {versions['b3-prosaic-runtime']} / Harness {versions['b3-prosaic-harness']}"

    baseline, current = (report['summary'][case] for case in MANIFESTS)
    samples = report['workload']['repetitions']
    sample_label = 'sample' if samples == 1 else 'samples'
    lines = [
        '## Conversation performance',
        '',
        f'Median latency across {samples} {sample_label} per SDK family with scripted loopback responses.',
        '',
        f"| Measurement | Baseline ({sdk_label('baseline')}) | Current ({sdk_label('current')}) |",
        '| --- | ---: | ---: |',
    ]
    for old, new in zip(baseline['turns'], current['turns'], strict=True):
        lines.append(f"| Turn {old['turn']} | {old['medianElapsedNs'] / 1e9:.3f} s | "
                     f"{new['medianElapsedNs'] / 1e9:.3f} s |")
    lines.append(f"| Total send time per session | {baseline['medianSessionElapsedNs'] / 1e9:.3f} s | "
                 f"{current['medianSessionElapsedNs'] / 1e9:.3f} s |")
    lines.append(f"| Added latency per turn | {baseline['addedNsPerTurn'] / 1e9:.3f} s | "
                 f"{current['addedNsPerTurn'] / 1e9:.3f} s |")
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='Path for the JSON report')
    parser.add_argument('--summary', type=Path, help='Path to append the Markdown summary')
    parser.add_argument('--turns', type=int, choices=range(2, MAX_TURNS + 1),
                        default=MAX_TURNS, metavar=f'2..{MAX_TURNS}')
    parser.add_argument('--repetitions', type=int, choices=range(1, 7), default=3, metavar='1..6')
    parser.add_argument('--worker', choices=MANIFESTS, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.worker:
        for item in sdk_case(MANIFESTS[args.worker])['distributions']:
            if version(item['distribution']) != item['version']:
                raise ValueError('installed SDK family does not match the benchmark case')
        with TemporaryDirectory(prefix='prosaic-performance-session-') as directory:
            print(json.dumps(run_conversation(Path(directory).resolve(), turns=args.turns)))
        return
    if args.output is None:
        parser.error('--output is required')
    report = compare(turns=args.turns, repetitions=args.repetitions)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    if args.summary:
        with args.summary.open('a', encoding='utf-8') as summary:
            summary.write(markdown_summary(report))
    print(args.output)


if __name__ == '__main__':
    main()
