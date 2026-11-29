"""Conversation workload over public installed SDK contracts."""
from contextlib import closing
import json
import secrets
from time import perf_counter_ns
from uuid import UUID

from lab_runner.context_packs import answer, endpoint, read_answer
from prosaic_integration_lab.context_packs import conversation, scenario

EVIDENCE_POINTERS = ('/service', '/dependents', '/domainComplete', '/observations')
TOOL_ROUNDS = len(EVIDENCE_POINTERS)
MAX_TURNS = 8
NAMESPACE = 'conversation-performance'


def postgres_admin_dsn(dsn):
    from psycopg import ProgrammingError
    from psycopg.conninfo import conninfo_to_dict, make_conninfo

    try:
        settings = conninfo_to_dict(dsn)
    except ProgrammingError:
        raise ValueError('PostgreSQL benchmark requires an explicit loopback DSN') from None
    host = settings.get('host')
    if host not in ('127.0.0.1', '::1') or settings.get('hostaddr', host) != host or 'service' in settings:
        raise ValueError('PostgreSQL benchmark requires an explicit loopback DSN')
    return make_conninfo(dsn, hostaddr=host, connect_timeout=5)


def postgres_fixture(admin_dsn, fixture_id, *, create):
    import psycopg
    from psycopg import sql
    from psycopg.conninfo import make_conninfo
    from prosaic_harness_postgres import PostgresSessionStore

    if UUID(hex=fixture_id).hex != fixture_id:
        raise ValueError('invalid PostgreSQL benchmark fixture ID')
    admin_dsn = postgres_admin_dsn(admin_dsn)
    name = 'conversation_bench_' + fixture_id
    owned = sql.Identifier(name)
    with psycopg.connect(admin_dsn, autocommit=True) as admin:
        if not create:
            admin.execute(sql.SQL('DROP DATABASE IF EXISTS {} WITH (FORCE)').format(owned))
            admin.execute(sql.SQL('DROP ROLE IF EXISTS {}').format(owned))
            if admin.execute('SELECT 1 FROM pg_database WHERE datname=%s', (name,)).fetchone() or \
                    admin.execute('SELECT 1 FROM pg_roles WHERE rolname=%s', (name,)).fetchone():
                raise ValueError('PostgreSQL benchmark fixture cleanup failed')
            return None

        password = secrets.token_hex(24)
        admin.execute(sql.SQL('CREATE ROLE {} LOGIN PASSWORD {}').format(owned, sql.Literal(password)))
        admin.execute(sql.SQL('CREATE DATABASE {}').format(owned))
        admin.execute(sql.SQL('REVOKE CONNECT ON DATABASE {} FROM PUBLIC').format(owned))
        admin.execute(sql.SQL('GRANT CONNECT ON DATABASE {} TO {}').format(owned, owned))
        server_version = admin.info.server_version

    owner_dsn = make_conninfo(admin_dsn, dbname=name)
    runtime_dsn = make_conninfo(owner_dsn, user=name, password=password)
    with closing(PostgresSessionStore(owner_dsn, namespace=NAMESPACE)) as store:
        store.initialize(context_packs=True)
    with psycopg.connect(owner_dsn) as owner:
        owner.execute('REVOKE CREATE ON SCHEMA public FROM PUBLIC')
        for grant in (
            'GRANT USAGE ON SCHEMA prosaic_harness_conversations TO {}',
            'GRANT SELECT ON prosaic_harness_conversations.schema_version TO {}',
            'GRANT SELECT, INSERT, UPDATE ON prosaic_harness_conversations.leases, prosaic_harness_conversations.sessions TO {}',
            'GRANT SELECT, INSERT ON prosaic_harness_conversations.receipts TO {}',
        ):
            owner.execute(sql.SQL(grant).format(owned))
    with psycopg.connect(runtime_dsn) as runtime:
        if (runtime.execute('SHOW fsync').fetchone()[0],
                runtime.execute('SHOW synchronous_commit').fetchone()[0]) != ('on', 'on'):
            raise ValueError('PostgreSQL benchmark requires fsync and synchronous_commit')
    return {'dsn': runtime_dsn, 'serverVersionNum': server_version}


def open_store(root, postgres_dsn):
    if postgres_dsn:
        from prosaic_harness_postgres import PostgresSessionStore

        return PostgresSessionStore(postgres_dsn, namespace=NAMESPACE)
    from prosaic_harness import FileSessionStore

    return FileSessionStore(root / 'sessions', namespace=NAMESPACE)


def run_conversation(root, *, turns, postgres_dsn=None):
    if not 2 <= turns <= MAX_TURNS:
        raise ValueError(f'turns must be between 2 and {MAX_TURNS}')
    from prosaic_harness import ContextPackReader

    with endpoint() as (url, requests, replies), closing(open_store(root, postgres_dsn)) as store:
        if postgres_dsn:
            store.check_ready()
        else:
            store.initialize(context_packs=True)
        reader = ContextPackReader(max_body_bytes=1024, max_result_bytes=2048)
        bindings, candidates = scenario('service-impact', reader=True, namespace=store.namespace)
        citation = candidates.variants[0]['index'][0]['citationId']
        final_answer = 'Supported service impact [' + citation + ']'
        chat = conversation(bindings, store, url, reader=reader, tool_rounds=TOOL_ROUNDS)
        session = chat.create()
        revision = session.revision
        rows = []
        for turn in range(1, turns + 1):
            requests.clear()
            replies.extend(read_answer(citation, call_id=f'read-{turn}-{round_number}', pointer=pointer)
                           for round_number, pointer in enumerate(EVIDENCE_POINTERS, 1))
            replies.append(answer(final_answer))

            started = perf_counter_ns()
            reply = chat.send(session.session_id, message_id=f'turn-{turn}', message=f'Review service impact {turn}.',
                              expected_revision=revision, context_pack=candidates)
            elapsed = perf_counter_ns() - started

            document = reply.document
            if document['status'] != 'completed' or document['answer'] != final_answer:
                raise ValueError(f'scripted turn {turn} failed ({document["status"]}, '
                                 f'{document.get("failureCode")}, {len(requests)} provider requests)')
            if replies or len(requests) != TOOL_ROUNDS + 1 or reader.active_count:
                raise ValueError(f'provider or reader workload differed on turn {turn}')
            initial_messages = requests[0]['messages']
            added_messages = requests[-1]['messages'][len(initial_messages):]
            tool_results = [json.loads(message['content']) for message in added_messages if message['role'] == 'tool']
            read_pointers = tuple(result['result']['representation']['pointer']
                                  for result in tool_results if result['status'] == 'ok')
            if len(tool_results) != TOOL_ROUNDS or read_pointers != EVIDENCE_POINTERS:
                raise ValueError(f'evidence tool results differed on turn {turn}')

            snapshot = store.load_session(session.session_id, scope=chat.scope)
            snapshot_bytes = len(json.dumps(snapshot.state, ensure_ascii=False, sort_keys=True,
                                            separators=(',', ':')).encode('utf-8'))
            rows.append({'turn': turn, 'elapsedNs': elapsed, 'snapshotBytes': snapshot_bytes,
                         'providerRequests': len(requests), 'toolCalls': len(tool_results)})
            revision = document['revision']
        return rows
