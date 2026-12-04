import json
import pytest
from lab_runner import stack
from pathlib import Path
import hashlib


def test_active_manifest_selects_the_exact_current_sdk_family():
    from prosaic_integration_lab.dependencies import sdk_manifest
    manifest = Path(__file__).resolve().parents[2] / 'dependencies/releases.json'
    data = sdk_manifest(manifest)
    assert {(item['distribution'], item['version'], item['source_commit'], item['sha256'])
            for item in data['artifacts']} == {
        ('b3-prosaic', '0.5.1', '921d828ea6bdafee46380212fc16f41d1f3faabc',
         'c7f7a3292952d70513da485bd87360e0bf94a3cc50d49b3deadb85a0e7d29a76'),
        ('b3-prosaic-runtime', '0.9.32', '4c92e33102a9e8ff05ac27f6df69650797dc9776',
         'ac77281b9b69c1eb02cba316bc36bbfaee39395d2a00542b057256e5523af084'),
        ('b3-prosaic-runtime-postgres', '0.3.0', 'a59621c5f30d766d1217b37df777d3876075dc34',
         '5f29ce5b0a1cb3ce4ee41f44c50e322b5b1af73cbe186ecadc428f81ccc7b5ca'),
        ('b3-prosaic-harness', '0.9.23', '96d086dd52c7ab574b99a006fb6405057e50b439',
         '376e2e2434d1d928cf346d648a9b13f0b6faa1ed0f04fa73c16239359bf6f786'),
        ('b3-prosaic-harness-postgres', '0.4.6', '0630669927138a9c3e7cd001214de44d3b538e1c',
         '1927ce1481aa8985c7a5aefe762c507fd38a277211ebd64f33192fe93879f9e2'),
    }


def test_active_manifest_preserves_all_required_stack_modes():
    from lab_runner.gates import (ALL_COUNTS, expected_test_count, required_modes,
                                 supports_consumer_blueprints, supports_context_assembly)
    from prosaic_integration_lab.dependencies import sdk_manifest

    manifest = sdk_manifest(Path(__file__).resolve().parents[2] / 'dependencies/releases.json')
    modes = required_modes(candidate=False, manifest=manifest)
    assert modes == tuple(ALL_COUNTS)
    assert supports_consumer_blueprints(manifest) and supports_context_assembly(manifest)
    assert sum(expected_test_count(mode, context_assembly=True) for mode in modes) == 450

    for version, sha256 in (
        ('0.9.31', 'fa44a7c79b2176044828e8ed55c237f7603098086b049f8361e0ec8359fd0734'),
        ('0.9.32', '3c38ad4ee3ca10c0b0b79dc57cca417136c3913b2c870166a5b5e40afdc46f13'),
    ):
        archive = Path(__file__).resolve().parents[2] / f'dependencies/releases-pre-runtime-{version}.json'
        assert hashlib.sha256(archive.read_bytes()).hexdigest() == sha256
        previous = sdk_manifest(archive)
        assert required_modes(candidate=False, manifest=previous) == modes
    mixed = {'artifacts': [
        item if item['distribution'] != 'b3-prosaic-harness'
        else next(old for old in previous['artifacts'] if old['distribution'] == item['distribution'])
        for item in manifest['artifacts']
    ]}
    with pytest.raises(ValueError):
        required_modes(candidate=False, manifest=mixed)

    runtime = next(item for item in manifest['artifacts'] if item['distribution'] == 'b3-prosaic-runtime')
    runtime['sha256'] = '0' * 64
    with pytest.raises(ValueError):
        required_modes(candidate=False, manifest=manifest)


@pytest.mark.parametrize('labels',[{}, {'io.prosaic.lab.release-manifest':'wrong'},
    {'io.prosaic.lab.candidate-manifest':'3'*64}])
def test_released_stack_rejects_unverified_or_retagged_candidate_before_resource_allocation(monkeypatch,tmp_path,labels):
    monkeypatch.setattr(stack,'ROOT',tmp_path)
    dependencies=tmp_path/'dependencies'; dependencies.mkdir()
    source=__import__('pathlib').Path(__file__).resolve().parents[2]/'dependencies/releases.json'
    (dependencies/'releases.json').write_bytes(source.read_bytes())
    (dependencies/'images.json').write_text('{"postgres16":"fixture-image"}')
    if 'io.prosaic.lab.candidate-manifest' in labels:
        # Model an actually retagged candidate: every released label matches,
        # while the retained candidate label must still prevent allocation.
        digest=hashlib.sha256(source.read_bytes()).hexdigest()
        labels={**labels,'io.prosaic.lab.release-manifest':digest,
            'io.prosaic.lab.sdk-manifest':digest,'io.prosaic.lab.dependency-mode':'released'}
    fixture=stack.OwnedStack()
    mutations=[]
    def command(engine,*args):
        if args == ('info',): return ''
        if args == ('image','inspect','prosaic-integration-lab:dev'):
            return json.dumps([{'Id':'sha256:'+'1'*64,'Config':{'Labels':labels}}])
        mutations.append(args)
        raise AssertionError('unverified image must fail before mutations')
    monkeypatch.setattr(stack,'command',command)
    with pytest.raises(stack.EngineError,match='provenance'): fixture.start()
    assert mutations == [] and fixture.manifest['resources'] == []


def test_candidate_from_fresh_base_audits_selected_snapshot(monkeypatch, tmp_path):
    monkeypatch.setattr(stack, 'ROOT', tmp_path)
    dependencies = tmp_path / 'dependencies'; dependencies.mkdir()
    source = Path(__file__).resolve().parents[2] / 'dependencies/accounting-candidate.json'
    (dependencies / 'accounting-candidate.json').write_bytes(source.read_bytes())
    (dependencies / 'releases.json').write_bytes((Path(__file__).resolve().parents[2]/'dependencies/releases.json').read_bytes())
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    fixture = stack.OwnedStack(candidate=True)
    calls = []
    class AuditReached(Exception): pass
    def command(engine, *args):
        if args == ('info',): return ''
        if args == ('image', 'inspect', 'prosaic-integration-lab:candidate'):
            return json.dumps([{'Id': 'sha256:' + '1' * 64, 'Config': {'Labels': {
                'io.prosaic.lab.candidate-manifest': digest,
                'io.prosaic.lab.sdk-manifest': digest,
                'io.prosaic.lab.dependency-mode': 'candidate'}}}])
        raise AssertionError('must audit before engine mutations')
    monkeypatch.setattr(stack, 'command', command)
    def create(kind, name, *args):
        calls.append(args)
        raise AuditReached
    monkeypatch.setattr(fixture, '_create', create)
    with pytest.raises(AuditReached): fixture.start()
    argv = calls[0]
    assert argv[-3:] == ('dependencies/releases.json', '/srv/wheels', digest)
