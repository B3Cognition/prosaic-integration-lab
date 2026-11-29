"""File-backed conversation workload over public installed SDK contracts."""
from contextlib import closing
import json
from time import perf_counter_ns

from lab_runner.context_packs import answer, endpoint, read_answer
from prosaic_integration_lab.context_packs import conversation, scenario

EVIDENCE_POINTERS = ('/service', '/dependents', '/domainComplete', '/observations')
TOOL_ROUNDS = len(EVIDENCE_POINTERS)
MAX_TURNS = 8


def run_conversation(root, *, turns):
    if not 2 <= turns <= MAX_TURNS:
        raise ValueError(f'turns must be between 2 and {MAX_TURNS}')
    from prosaic_harness import ContextPackReader, FileSessionStore

    with endpoint() as (url, requests, replies), closing(
        FileSessionStore(root / 'sessions', namespace='conversation-performance')
    ) as store:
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
