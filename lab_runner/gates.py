"""Required acceptance receipts and safe publication summaries."""
import re
import hashlib
import json
from pathlib import Path
from prosaic_integration_lab.catalogue_ontology import (
    CONSTRAINED_CORRECTION_RELEASE_TRAIN, CURRENT_RELEASE_TRAIN, GUARDED_RECOVERY_RELEASE_TRAIN, ONTOLOGY_TRAINS,
    SANDBOX_RELEASE_TRAIN, SANDBOX_RELEASE_TRAINS,
)
from prosaic_integration_lab.catalogue_ontology import TRAIN as ONTOLOGY_TRAIN
from prosaic_integration_lab.dependencies import CLI_SANDBOX_CANDIDATES

COUNTS = {'audit':88,'identity':20,'ingress':5,'lago':25,'native-persistence':26,'native':54,'legacy-upgrade':10,'qualification':3,'conversation':97}
ALL_COUNTS = {**COUNTS,'context-packs':12,'tool-evidence':24,'parallel-tools':32,'mcp-client':24,'sub-agents':24}
CONTEXT_TRAIN={'b3-prosaic':'0.4.1','b3-prosaic-runtime':'0.9.4','b3-prosaic-runtime-postgres':'0.3.0',
    'b3-prosaic-harness':'0.9.0','b3-prosaic-harness-postgres':'0.4.0'}
NATIVE_TOOLS_TRAIN={**CONTEXT_TRAIN,'b3-prosaic-runtime':'0.9.6'}
CONSUMER_BLUEPRINT_TRAIN={**NATIVE_TOOLS_TRAIN,'b3-prosaic-runtime':'0.9.7','b3-prosaic-harness':'0.9.4'}
UNIFIED_POOL_TRAIN={**CONSUMER_BLUEPRINT_TRAIN,'b3-prosaic-runtime':'0.9.8'}
CORE050_TRAIN={'b3-prosaic':'0.5.0','b3-prosaic-runtime':'0.9.13','b3-prosaic-runtime-postgres':'0.3.0',
    'b3-prosaic-harness':'0.9.8','b3-prosaic-harness-postgres':'0.4.1'}
GUARDED_RULE_TRAIN={**CORE050_TRAIN,'b3-prosaic-runtime':'0.9.14','b3-prosaic-harness':'0.9.9'}
HARNESS0910_TRAIN={**GUARDED_RULE_TRAIN,'b3-prosaic-harness':'0.9.10'}
CEREBRO_V1_TRAIN={**CORE050_TRAIN,'b3-prosaic-runtime':'0.9.16','b3-prosaic-harness':'0.9.11'}
WORKFLOW_RULE_TRAIN={**CEREBRO_V1_TRAIN,'b3-prosaic-harness':'0.9.12'}
ACCOUNTING_METADATA_TRAIN={**WORKFLOW_RULE_TRAIN,'b3-prosaic-runtime':'0.9.17'}
SENT_EFFORT_TRAIN={**ACCOUNTING_METADATA_TRAIN,'b3-prosaic-runtime':'0.9.18'}
CONTEXT_PACK_TRAIN={**SENT_EFFORT_TRAIN,'b3-prosaic-runtime':'0.9.19',
    'b3-prosaic-harness':'0.9.13','b3-prosaic-harness-postgres':'0.4.2'}

from prosaic_integration_lab.tool_evidence import RELEASE_TRAIN as TOOL_EVIDENCE_TRAIN
from prosaic_integration_lab.parallel_tools import TRAIN as PARALLEL_TOOL_TRAIN, RELEASE_TRAIN as PARALLEL_RELEASE_TRAIN

MCP_CLIENT_TRAIN = {**PARALLEL_RELEASE_TRAIN, "b3-prosaic-runtime": "0.9.22.dev1",
                    "b3-prosaic-harness": "0.9.16.dev1"}
MCP_CLIENT_RELEASE_TRAIN = {**MCP_CLIENT_TRAIN, "b3-prosaic-runtime": "0.9.22",
                            "b3-prosaic-harness": "0.9.16"}
MCP_CASES = (
    "approved-structured", "approved-text", "legacy-negotiation", "scope-denial",
    "revocation-during-listing", "catalogue-drift", "citation-retained-read", "parallel-barrier",
    "budget-exhaustion", "uncertain-dispatch", "completed-replay", "receipt-adoption",
)


from prosaic_integration_lab.sub_agents import (CASES as SUB_AGENT_CASES,
    RELEASE_TRAIN as SUB_AGENT_RELEASE_TRAIN, TRAIN as SUB_AGENT_TRAIN)

CLI_SANDBOX_TRAIN = {
    name: version for candidate in CLI_SANDBOX_CANDIDATES.values()
    for name, version in candidate.items()
}
SANDBOX_RELEASE_MANIFEST_SHA256 = {
    SANDBOX_RELEASE_TRAIN['b3-prosaic-runtime']: '9baed907f7f0be4cf80aed1cb7995564f6dd0d21cdaffef6ba00c7c6ca25eb59',
    GUARDED_RECOVERY_RELEASE_TRAIN['b3-prosaic-runtime']: 'fa44a7c79b2176044828e8ed55c237f7603098086b049f8361e0ec8359fd0734',
    CONSTRAINED_CORRECTION_RELEASE_TRAIN['b3-prosaic-runtime']: '3c38ad4ee3ca10c0b0b79dc57cca417136c3913b2c870166a5b5e40afdc46f13',
    CURRENT_RELEASE_TRAIN['b3-prosaic-runtime']: '499845f9f176a4649778d4f9f714d4be71c8b81e80f7e4bfb56268549ef67c82',
}


def supports_sub_agents(manifest):
    artifacts = manifest.get('artifacts', ())
    actual = {item.get('distribution'): item.get('version') for item in artifacts}
    if actual in SANDBOX_RELEASE_TRAINS:
        canonical = json.dumps(manifest, sort_keys=True, indent=2, allow_nan=False) + '\n'
        expected = SANDBOX_RELEASE_MANIFEST_SHA256[actual['b3-prosaic-runtime']]
        if hashlib.sha256(canonical.encode()).hexdigest() != expected:
            raise ValueError('invalid released sandbox SDK family')
        return True
    if actual == ONTOLOGY_TRAIN:
        from .catalogue_ontology import validate_manifest, validate_released_manifest
        if 'candidate_lineage' in manifest:
            validate_manifest(manifest)
        else:
            validate_released_manifest(manifest)
        return True
    if actual == SUB_AGENT_TRAIN:
        from .sub_agents import validate_sub_agent_manifest
        validate_sub_agent_manifest(manifest)
        return True
    if actual == SUB_AGENT_RELEASE_TRAIN:
        from .parallel_tools import RETAINED_WHEELS
        if (len(artifacts) != len(actual) or 'candidate_lineage' in manifest
                or any(item.get('sha256') != RETAINED_WHEELS[item['distribution']]
                       for item in artifacts if item['distribution'] in RETAINED_WHEELS)):
            raise ValueError('invalid released delegation SDK family')
        return True
    if (len(artifacts) == len(CLI_SANDBOX_TRAIN) and actual == CLI_SANDBOX_TRAIN
            and 'candidate_lineage' in manifest):
        # This candidate reuses the PostgreSQL adapter from the delegation release.
        return False
    if any(actual.get(name) in (SUB_AGENT_TRAIN[name], SUB_AGENT_RELEASE_TRAIN[name])
           for name in ('b3-prosaic-runtime', 'b3-prosaic-harness', 'b3-prosaic-harness-postgres')):
        raise ValueError('mixed delegation SDK family')
    return False


def supports_mcp_client(manifest):
    if supports_sub_agents(manifest):
        return True
    actual = {item.get('distribution'): item.get('version') for item in manifest.get('artifacts', ())}
    if actual == MCP_CLIENT_TRAIN:
        from .mcp_client import validate_mcp_manifest
        validate_mcp_manifest(manifest)
        return True
    if actual == MCP_CLIENT_RELEASE_TRAIN:
        from .mcp_client import RETAINED_WHEELS
        if (len(manifest['artifacts']) != len(actual) or 'candidate_lineage' in manifest
                or any(a.get('sha256') != RETAINED_WHEELS[a['distribution']]
                       for a in manifest['artifacts'] if a['distribution'] in RETAINED_WHEELS)):
            raise ValueError('invalid released MCP SDK family')
        return True
    if any(actual.get(name) in (MCP_CLIENT_TRAIN[name], MCP_CLIENT_RELEASE_TRAIN[name]) for name in
           ('b3-prosaic-runtime', 'b3-prosaic-harness')):
        raise ValueError('mixed MCP SDK family')
    return False


def supports_parallel_tools(manifest):
    if supports_mcp_client(manifest):
        return True
    artifacts = manifest.get('artifacts', ())
    actual = {item.get('distribution'): item.get('version') for item in artifacts}
    if actual == PARALLEL_RELEASE_TRAIN:
        from .parallel_tools import RETAINED_WHEELS
        if (len(artifacts) != 5 or 'candidate_lineage' in manifest or
                any(item.get('sha256') != RETAINED_WHEELS[item['distribution']]
                    for item in artifacts if item['distribution'] in RETAINED_WHEELS)):
            raise ValueError('invalid released parallel SDK family')
        return True
    if actual == PARALLEL_TOOL_TRAIN:
        from .parallel_tools import validate_parallel_manifest
        validate_parallel_manifest(manifest)
        return True
    retained = {'b3-prosaic', 'b3-prosaic-runtime-postgres'}
    if any(version in (PARALLEL_TOOL_TRAIN.get(name), PARALLEL_RELEASE_TRAIN.get(name))
           for name, version in actual.items() if name in PARALLEL_TOOL_TRAIN and name not in retained):
        raise ValueError('mixed parallel SDK family')
    return False


def supports_consumer_blueprints(manifest):
    supports_conversation(manifest)
    return {item['distribution']:item['version'] for item in manifest['artifacts']} in (CONSUMER_BLUEPRINT_TRAIN,UNIFIED_POOL_TRAIN,CORE050_TRAIN,GUARDED_RULE_TRAIN,HARNESS0910_TRAIN,CEREBRO_V1_TRAIN,WORKFLOW_RULE_TRAIN,ACCOUNTING_METADATA_TRAIN,SENT_EFFORT_TRAIN,CONTEXT_PACK_TRAIN,TOOL_EVIDENCE_TRAIN,PARALLEL_TOOL_TRAIN,PARALLEL_RELEASE_TRAIN,MCP_CLIENT_RELEASE_TRAIN,SUB_AGENT_TRAIN,SUB_AGENT_RELEASE_TRAIN,*ONTOLOGY_TRAINS)


def supports_context_assembly(manifest):
    supports_conversation(manifest)  # validate a complete coherent SDK train
    return {item['distribution']:item['version'] for item in manifest['artifacts']} in (CONTEXT_TRAIN,NATIVE_TOOLS_TRAIN,CONSUMER_BLUEPRINT_TRAIN,UNIFIED_POOL_TRAIN,CORE050_TRAIN,GUARDED_RULE_TRAIN,HARNESS0910_TRAIN,CEREBRO_V1_TRAIN,WORKFLOW_RULE_TRAIN,ACCOUNTING_METADATA_TRAIN,SENT_EFFORT_TRAIN,CONTEXT_PACK_TRAIN,TOOL_EVIDENCE_TRAIN,PARALLEL_TOOL_TRAIN,PARALLEL_RELEASE_TRAIN,MCP_CLIENT_TRAIN,MCP_CLIENT_RELEASE_TRAIN,SUB_AGENT_TRAIN,SUB_AGENT_RELEASE_TRAIN,*ONTOLOGY_TRAINS)


def expected_test_count(mode,context_assembly=False):
    return ALL_COUNTS[mode]+(6 if mode=='conversation' and context_assembly is True else 0)


def supports_conversation(manifest):
    """Staged activation; old released SDKs cannot certify this new capability."""
    expected={'b3-prosaic':'0.4.1','b3-prosaic-runtime':'0.9.3','b3-prosaic-runtime-postgres':'0.3.0',
        'b3-prosaic-harness':'0.8.2','b3-prosaic-harness-postgres':'0.3.0'}
    if not (type(manifest) is dict and type(manifest.get('artifacts')) is list and
        len(manifest['artifacts'])==len(expected) and all(type(item) is dict for item in manifest['artifacts']) and
        all(type(item.get('distribution')) is str and type(item.get('version')) is str for item in manifest['artifacts'])):
        raise ValueError('invalid SDK train')
    actual={item['distribution']:item['version'] for item in manifest['artifacts']}
    if supports_mcp_client(manifest):return True
    if actual in (PARALLEL_TOOL_TRAIN,PARALLEL_RELEASE_TRAIN):supports_parallel_tools(manifest)
    previous={**expected,'b3-prosaic-runtime':'0.9.0','b3-prosaic-harness':'0.8.0'}
    if actual in (expected,previous,CONTEXT_TRAIN,NATIVE_TOOLS_TRAIN,CONSUMER_BLUEPRINT_TRAIN,UNIFIED_POOL_TRAIN,CORE050_TRAIN,GUARDED_RULE_TRAIN,HARNESS0910_TRAIN,CEREBRO_V1_TRAIN,WORKFLOW_RULE_TRAIN,ACCOUNTING_METADATA_TRAIN,SENT_EFFORT_TRAIN,CONTEXT_PACK_TRAIN,TOOL_EVIDENCE_TRAIN,PARALLEL_TOOL_TRAIN,PARALLEL_RELEASE_TRAIN,MCP_CLIENT_TRAIN,MCP_CLIENT_RELEASE_TRAIN,SUB_AGENT_TRAIN,SUB_AGENT_RELEASE_TRAIN,*ONTOLOGY_TRAINS):return True
    legacy={**expected,'b3-prosaic-runtime':'0.8.1','b3-prosaic-runtime-postgres':'0.2.1',
        'b3-prosaic-harness':'0.7.1','b3-prosaic-harness-postgres':'0.2.1'}
    if actual==legacy:return False
    raise ValueError('unsupported or incoherent SDK train')


def required_modes(*,candidate,manifest):
    versions = {item['distribution']: item['version'] for item in manifest['artifacts']}
    if versions in SANDBOX_RELEASE_TRAINS and candidate:
        raise ValueError('sandbox SDK release requires released acceptance mode')
    if versions == ONTOLOGY_TRAIN and ('candidate_lineage' in manifest) != candidate:
        raise ValueError('ontology manifest provenance must match acceptance mode')
    # Coherent context-pack trains qualify the lane for public and candidate bytes.
    # Historical published trains retain their original gates.
    return tuple(mode for mode in ALL_COUNTS if (mode!='sub-agents' or supports_sub_agents(manifest)) and (mode!='mcp-client' or supports_mcp_client(manifest)) and (mode!='parallel-tools' or supports_parallel_tools(manifest)) and (mode!='tool-evidence' or supports_tool_evidence(manifest)) and (mode!='context-packs' or supports_context_packs(manifest)) and
        (mode!='conversation' or candidate or supports_conversation(manifest)))


def supports_context_packs(manifest):
    supports_conversation(manifest)
    return {item['distribution']:item['version'] for item in manifest['artifacts']}in (CONTEXT_PACK_TRAIN,TOOL_EVIDENCE_TRAIN,PARALLEL_TOOL_TRAIN,PARALLEL_RELEASE_TRAIN,MCP_CLIENT_TRAIN,MCP_CLIENT_RELEASE_TRAIN,SUB_AGENT_TRAIN,SUB_AGENT_RELEASE_TRAIN,*ONTOLOGY_TRAINS)

def supports_tool_evidence(manifest):
    supports_conversation(manifest)
    return {item['distribution']:item['version'] for item in manifest['artifacts']}in (TOOL_EVIDENCE_TRAIN,PARALLEL_TOOL_TRAIN,PARALLEL_RELEASE_TRAIN,MCP_CLIENT_TRAIN,MCP_CLIENT_RELEASE_TRAIN,SUB_AGENT_TRAIN,SUB_AGENT_RELEASE_TRAIN,*ONTOLOGY_TRAINS)

# Fixed identities from the owned acceptance fixtures. Arbitrary names and
# parameter values never become exported strings or dynamic code labels.
from prosaic_integration_lab.tool_evidence import CASES as TOOL_EVIDENCE_CASES
from prosaic_integration_lab.parallel_tools import CASES as PARALLEL_CASES
FAILURE_CASES={
    'sub-agents':{'test_sub_agents['+case+'-'+provider+']':case.replace('-','_') for case in SUB_AGENT_CASES for provider in ('openai-compatible','anthropic')},
    'mcp-client':{'test_mcp_client['+case+'-'+provider+']':case.replace('-','_') for case in MCP_CASES for provider in ('openai-compatible','anthropic')},
    'parallel-tools':{'test_parallel_tools['+case+'-'+provider+']':case.replace('-','_') for case in PARALLEL_CASES for provider in ('openai-compatible','anthropic')},
    'tool-evidence':{'test_tool_evidence['+case+'-'+provider+']':case.replace('-','_') for case in TOOL_EVIDENCE_CASES for provider in ('openai-compatible','anthropic')},
    'context-packs':{
        'test_markdown_nodes_select_independent_contexts':'node_context',
        'test_service_context_reopens_and_replays_without_provider_work':'accepted_records',
        'test_reader_returns_only_declared_capture_and_records_citation':'reader',
        'test_allowed_partial_context_retains_domain_completeness':'partial',
        'test_required_partial_context_is_refused_without_provider':'partial_refusal',
        'test_required_missing_context_is_refused_without_provider':'missing_refusal',
        'test_contradictory_observations_are_preserved':'conflicts',
        'test_retained_view_rechecks_current_permission':'retained_permission',
        'test_foreign_scope_is_refused_before_dispatch':'scope',
        'test_saved_receipt_is_adopted_by_fresh_controller':'recovery',
        'test_large_captured_context_obeys_default_record_capacity':'capacity',
        'test_runtime_role_cannot_migrate':'restricted_role',
    },
    'conversation':{
        'test_context_quality_exposes_lost_history_and_preserves_current_authority':'context_quality',
        'test_context_report_replays_on_other_replica_without_provider_dispatch[context-full]':'context_replay',
        'test_context_report_replays_on_other_replica_without_provider_dispatch[context-omit]':'context_replay',
        'test_full_history_overflow_allocates_no_call_or_accounting_intent':'context_rejection',
        'test_context_report_and_full_history_remain_owner_scoped':'context_owner',
        'test_posteffect_context_failure_keeps_sql_journal_and_known_usage':'context_effect',
        'test_real_provider_timeout_is_durable_across_replica_replay_and_recovery[False]':'provider_timeout',
        'test_real_provider_timeout_is_durable_across_replica_replay_and_recovery[True]':'provider_timeout',
        'test_owned_conversation_demo_uses_separate_frozen_usage':'conversation_demo',
        'test_offered_selection_survives_fresh_worker_and_quoted_approval_dispatches_no_effect':'interaction',
        'test_failed_user_correction_survives_without_partial_assistant_history':'failed_correction',
        'test_message_replay_and_creation_replay_do_not_repeat_provider_work':'idempotency',
        'test_ambiguous_selection_changes_no_workflow_or_domain_effect':'interaction',
        'test_saved_ordinary_receipt_is_adopted_by_fresh_worker_without_provider_post':'saved_receipt',
        'test_saved_interpretation_is_adopted_without_another_model_call':'saved_interpretation',
        'test_uncertain_workflow_handoff_requires_resolution_without_second_resume[workflowCommandPrepared-select]':'handoff_uncertain',
        'test_uncertain_workflow_handoff_requires_resolution_without_second_resume[workflowCommandReturned-confirm-b]':'handoff_uncertain',
        'test_repeated_interrupted_attempts_require_consent_and_stop_at_per_turn_cap':'retry_bound',
        'test_approval_handoff_loss_preserves_effect_journal_without_resume[before-approved-effect]':'approval_effect_recovery',
        'test_approval_handoff_loss_preserves_effect_journal_without_resume[after-committed-effect]':'approval_effect_recovery',
        'test_two_workers_admit_one_duplicate_and_one_competing_revision':'session_race',
        'test_live_session_partition_takeover_fences_late_worker_and_adopts_receipt':'session_fence',
        'test_interpreter_fabricated_registered_effect_call_has_zero_consequential_dispatch':'interpreter_tools',
        'test_foreign_and_replaced_interaction_references_fail_before_interpretation':'interaction_reference',
        'test_current_grant_revocation_precedes_duplicate_create_message_and_reads':'authorization',
        'test_utf8_user_boundary_accepts_exact_16kib_and_rejects_one_extra_byte':'user_bound',
        'test_json_escaping_fits_envelope_without_changing_raw_utf8_admission':'user_bound',
        'test_messages_envelope_ceiling_rejects_before_sdk_admission':'http_bound',
        'test_actual_provider_context_overflow_has_safe_code_and_zero_new_history':'request_bound',
        'test_complete_turn_encoding_overflow_rejects_before_provider_call':'turn_bound',
        'test_final_assistant_overflow_retains_unsuccessful_user_and_usage_without_partial_exchange':'assistant_bound',
        'test_retained_owner_quota_counts_terminal_sessions_and_preserves_creation_replay':'owner_quota',
        'test_atomic_retained_deployment_quota_blocks_only_new_keys_at_128':'deployment_quota'},
    'native-persistence':{
        'test_proposal_replay_after_bundle_upgrade_keeps_original_reference':'proposal_replay',
        'test_concurrent_bundle_admission_returns_only_original_winning_reference':'proposal_race',
        'test_body_conflict_and_other_owner_lookup_do_not_expose_original':'proposal_owner',
        'test_native_reservation_keeps_original_owner_billing_scope_and_inputs':'native_scope',
        'test_runtime_role_cannot_mutate_immutable_proposals_or_migrate':'immutable_role',
        'test_capacity_exhaustion_keeps_replay_and_blocks_new_key':'proposal_capacity',
        'test_schema_constraints_bound_raw_immutable_storage':'schema_bounds',
        'test_readiness_rejects_accidentally_granted_proposal_update':'readiness_grants',
        'test_concurrent_explicit_migrations_share_transaction_lock':'migration_race',
        'test_version_two_upgrade_preserves_every_legacy_field_and_phase':'migration_fields',
        'test_uncertain_claim_never_reclaims_and_stale_token_cannot_commit':'journal_fence',
        'test_same_scope_concurrent_claim_has_only_one_dispatch_winner':'journal_race',
        'test_lost_commit_acknowledgement_discovers_committed_replay':'lost_commit_ack',
        'test_lost_claim_acknowledgement_never_grants_redispatch':'lost_claim_ack',
        'test_restricted_role_cannot_replace_signature_or_fencing_token':'journal_role'},
    'qualification':{
        'test_real_fairness_reads_growth_and_usage_are_measured':'capacity',
        'test_real_restore_cli_reports_measured_markers_and_verified_cleanup[legacy]':'restore',
        'test_real_restore_cli_reports_measured_markers_and_verified_cleanup[native]':'native_restore'},
    'native':{
        'test_prepared_context_cross_tier_database_handoff_on_fresh_replica':'context_handoff',
        'test_native_adoption_demo_runs_public_protocol_and_filtered_receipt':'native_demo',
        'test_native_graph_cross_worker_fresh_process_pause_approval_and_provenance':'native_graph',
        'test_invalid_structured_response_preserves_committed_revision[response0]':'invalid_response',
        'test_invalid_structured_response_preserves_committed_revision[response1]':'invalid_response',
        'test_stale_response_cannot_record_human_decision':'stale_response',
        'test_owner_isolation_catalogue_proposal_run_interaction_usage':'owner_isolation',
        'test_same_operation_keys_are_independent_between_tenant_owners':'tenant_keys',
        'test_inline_grant_never_implies_composition':'inline_composition',
        'test_omitted_model_tier_uses_host_default_with_empty_explicit_allowlist':'default_model',
        'test_inline_grant_never_implies_tools':'inline_tools',
        'test_check_failure_and_rejected_output_usage':'check_rejection',
        'test_gate_failure_is_observable_without_running_pause':'gate_rejection',
        'test_graph_revisit_rejects_stale_dependent_artifact_before_next_call':'graph_revisit',
        'test_finish_requires_cannot_accept_missing_specialist':'finish_requires',
        'test_run_budget_prevents_next_provider_dispatch':'run_budget',
        'test_current_revocation_prevents_resume_on_fresh_worker':'revocation',
        'test_original_proposal_replay_new_bundle_and_reordered_reference_json':'proposal_replay',
        'test_missing_retained_bundle_is_operator_condition_without_default_fallback':'missing_bundle',
        'test_completed_native_business_operation_replays_without_duplicate_domain_effect':'effect_replay',
        'test_same_business_key_has_distinct_trusted_tenant_namespaces':'effect_tenants',
        'test_concurrent_native_claims_execute_only_one_domain_handler':'effect_concurrent',
        'test_native_invocation_cap_blocks_next_dispatch_and_retains_real_sql_evidence[tools-native_effect_batch-tool_call_limit]':'tool_budget',
        'test_native_invocation_cap_blocks_next_dispatch_and_retains_real_sql_evidence[provider-native_effect-provider_request_limit]':'provider_budget',
        'test_stale_fence_cannot_overwrite_original_committed_native_result':'stale_fence',
        'test_changed_operation_signature_conflicts_without_mutating_effect_evidence[arguments]':'effect_signature',
        'test_changed_operation_signature_conflicts_without_mutating_effect_evidence[version]':'effect_signature',
        'test_native_saved_receipt_adoption_durable_usage_and_no_duplicate_provider':'saved_receipt',
        'test_native_interrupted_provider_requires_consent_and_preserves_unknown_usage':'interrupted_provider',
        'test_native_live_sql_partition_takeover_fences_late_a_and_allows_fresh_session':'live_sql_fence'},
    'legacy-upgrade':{
        'test_actual_baseline_generated_all_five_states_before_schema_upgrade':'legacy_states',
        'test_original_approval_revision_owner_and_zero_model_calls':'legacy_approval',
        'test_original_synthetic_waiting_recovers_exact_frozen_accounting':'legacy_waiting',
        'test_original_saved_receipt_adopted_by_fresh_worker_without_inference_or_new_receipt':'legacy_receipt',
        'test_original_missing_usage_stays_unknown_after_approval':'legacy_unknown_usage',
        'test_original_starting_dispatch_uncertainty_requires_consent_and_no_retry':'legacy_starting',
        'test_runtime_role_cannot_perform_application_migration':'legacy_role',
        'test_incompatible_schema_aborts_transaction_without_partial_native_creation':'legacy_schema',
        'test_missing_retained_assets_blocks_legacy_run_without_default_fallback':'legacy_assets',
        'test_changed_current_defaults_never_replace_original_ownership_idempotency_assets_or_receipts':'legacy_defaults'}}
for name,parameters,code in (
    ('test_client_registration_references_never_hydrate_host_code',
     ('operation_namespace-attacker','reference-value1','endpoint-http://attacker.invalid','assets-/private'),'client_references'),
    ('test_changed_retained_binding_never_falls_back_or_dispatches',
     ('operation_namespace-altered-namespace','journal_identity-altered-journal','model_url-http://model:8000/altered','policies-value3','fixture_effect_version-v2'),'changed_binding'),
    ('test_worker_loss_claim_effect_commit_never_infers_redispatch',
     ('tool-claimed-0-uncertain','tool-effect-1-uncertain','tool-committed-1-replay'),'effect_recovery')):
    FAILURE_CASES['native'].update({name+'['+parameter+']':code for parameter in parameters})
FAILURE_CASES['native'].update({
    'test_native_accepted_transport_fault_never_redispatches_or_duplicates_effect['+fault+'-'+phase+']':'provider_transport'
    for fault in ('reset','truncated_json','429','503','malformed_shape','slow')
    for phase in ('first','post-tool')})
for name,parameters,code in (
    ('test_public_json_input_type_survives_native_reservation_and_replay',
     ('null','boolean','integer','float','string','array','object','nested'),'json_inputs'),
    ('test_post_effect_invalid_result_preserves_uncertain_row',
     ('oversize','nonfinite','unserializable'),'invalid_effect_result')):
    FAILURE_CASES['native-persistence'].update({name+'['+parameter+']':code for parameter in parameters})

# Diagnostic export is independent of the existing candidate-lineage gates.
EXPORT_FAILURE_CASES={
    'sub-agents':{'test_sub_agents['+case+'-'+provider+']':case.replace('-','_') for case in SUB_AGENT_CASES for provider in ('openai-compatible','anthropic')},
    **FAILURE_CASES,'lago':{
    'test_released_adapters_ready_with_restricted_credentials':'adapter_ready',
    'test_runtime_roles_cannot_create_schema[harness_dsn]':'harness_role',
    'test_runtime_roles_cannot_create_schema[accounting_dsn]':'accounting_role',
    'test_runtime_roles_cannot_create_schema[app_dsn]':'app_role',
    'test_app_schema_and_primary_durability':'primary_durability',
    'test_receipts_and_accounting_observations_are_not_amendable':'immutable_evidence',
    'test_multiuser_usage_replay_and_exact_charges':'billing_charges',
    'test_lago_outage_retains_usage_and_recovers_without_model_retry':'billing_outage',
    'test_lost_ack_replays_identical_remote_event':'billing_lost_ack',
    'test_pagination_delayed_observation_and_exclusions':'billing_pagination',
    'test_actual_exporter_process_crash_at_delivery_barrier[before-send]':'billing_crash_before_send',
    'test_actual_exporter_process_crash_at_delivery_barrier[after-send]':'billing_crash_after_send',
    'test_same_account_name_in_distinct_tenants_and_known_zero_cache':'billing_tenant_scope',
    'test_out_of_period_evidence_is_not_sent_or_acknowledged':'billing_period',
    'test_atomic_enqueue_and_conflict':'outbox_atomic',
    'test_concurrent_enqueue_and_claim_fencing':'outbox_fencing',
    'test_pending_evidence_survives_reconstruction':'outbox_reconstruction',
    'test_role_cannot_modify_source_or_replica_billing':'outbox_role',
    'test_readiness_rejects_missing_fencing_grant':'outbox_fencing_grant',
    'test_readiness_rejects_missing_state_constraint':'outbox_state_constraint',
    'test_exporter_cannot_read_application_prompt':'exporter_prompt_scope',
    'test_exporter_cannot_change_frozen_payload':'exporter_payload_scope',
    'test_readiness_rejects_wrong_fencing_column_type':'outbox_fencing_type',
    'test_stale_unresolved_scan_does_not_poison_complete_evidence':'outbox_stale_scan',
    'test_remote_conflict_blocks_all_dimensions':'outbox_remote_conflict'}}


def validate(item,mode,postgres_major,*,candidate=False,manifest_sha=None,lineage_sha=None,context_assembly=False):
    if not isinstance(item,dict): raise ValueError('invalid acceptance receipt')
    if context_assembly and mode=='conversation' and item.get('context_assembly') is not True:
        raise ValueError('required context assembly evidence missing')
    if (mode not in ALL_COUNTS or item.get('mode') != mode or
        item.get('passed') is not True or item.get('cleanup') != 'verified' or
        type(item.get('test_returncode')) is not int or item['test_returncode'] != 0 or type(item.get('test_count')) is not int or
        item['test_count'] != expected_test_count(mode,item.get('context_assembly')) or type(item.get('skipped')) is not int or item['skipped'] != 0 or
        item.get('failed_tests') != [] or 'error' in item or
        item.get('host_architecture') not in {'arm64','aarch64','x86_64','AMD64'}):
        raise ValueError('required acceptance receipt did not pass')
    images = item.get('images',{})
    if not isinstance(images,dict): raise ValueError('invalid image provenance')
    if (not re.fullmatch(r'sha256:[0-9a-f]{64}',images.get('consumer','')) or
        not re.fullmatch(r'postgres:'+str(postgres_major)+r'@sha256:[0-9a-f]{64}',images.get('postgres',''))):
        raise ValueError('required image provenance missing')
    if mode=='lago':
        image=json.loads((Path(__file__).resolve().parents[1]/'dependencies/lago.json').read_text())['image']
        if images.get('lago')!=image: raise ValueError('billing image provenance missing')
    if mode=='legacy-upgrade':
        from .legacy_upgrade import BASELINE_COMMIT,BASELINE_SHA256
        if (item.get('baseline_source')!=BASELINE_COMMIT or item.get('baseline_manifest_sha256')!=BASELINE_SHA256 or
            item.get('baseline_payload_audit')!='verified' or item.get('migration')!='v2-to-v3' or
            item.get('legacy_fixture_count')!=5 or
            not re.fullmatch(r'sha256:[0-9a-f]{64}',images.get('baseline',''))):
            raise ValueError('historical upgrade provenance missing')
    expected = 'candidate' if candidate else 'released'
    if item.get('dependency_mode') != expected:
        raise ValueError('dependency provenance differs from required lane')
    released_sha = hashlib.sha256((Path(__file__).resolve().parents[1]/'dependencies/releases.json').read_bytes()).hexdigest()
    if item.get('released_manifest_sha256') != released_sha or item.get('payload_audit') != 'verified':
        raise ValueError('installed payload provenance missing')
    if candidate and (not isinstance(manifest_sha,str) or not re.fullmatch('[0-9a-f]{64}',manifest_sha) or
        item.get('candidate_manifest_sha256') != manifest_sha):
        raise ValueError('candidate manifest provenance missing')
    if candidate and mode in FAILURE_CASES and (
        not isinstance(lineage_sha,str) or not re.fullmatch('[0-9a-f]{64}',lineage_sha) or
        item.get('candidate_lineage_sha256')!=lineage_sha):
        raise ValueError('qualified candidate lineage missing')

def export(item):
    # Only known scalars survive; arbitrary errors/failure names/paths never do.
    if not isinstance(item,dict): item = {}
    result = {'passed':item.get('passed') is True and 'error' not in item and
        item.get('cleanup') == 'verified' and item.get('failed_tests') == [] and item.get('skipped') == 0 and
        type(item.get('test_count')) is int and item.get('mode') in ALL_COUNTS and item['test_count'] == expected_test_count(item['mode'],item.get('context_assembly')) and
        type(item.get('test_returncode')) is int and item['test_returncode'] == 0 and item.get('payload_audit') == 'verified'}
    if item.get('context_assembly') is True:result['context_assembly']=True
    if item.get('error')=='TimeoutExpired':result['failure_code']='execution_timeout'
    for key,choices in {'mode':set(ALL_COUNTS),'cleanup':{'verified','failed','pending'},
        'dependency_mode':{'released','candidate'},'host_architecture':{'arm64','aarch64','x86_64','AMD64'}}.items():
        value = item.get(key)
        result[key] = value if isinstance(value,str) and value in choices else 'unknown'
    for key in ('test_count','skipped','test_returncode'):
        value = item.get(key)
        result[key] = value if type(value) is int and 0 <= value <= 100000 else None
    result['failed_count'] = len(item.get('failed_tests',[])) if isinstance(item.get('failed_tests'),list) else None
    if item.get('mode') in EXPORT_FAILURE_CASES and type(item.get('failed_tests')) is list:
        # Fixed public phase codes identify owned cases. Never copy a
        # testcase name, parameter, error message or captured private output.
        cases=EXPORT_FAILURE_CASES[item['mode']]
        result['failed_cases']=sorted({cases.get(name,'unknown') if type(name) is str else 'unknown'
            for name in item['failed_tests']})
    if item.get('mode')=='qualification' and 'capacity_diagnostic' in item:
        from .capacity_diagnostics import sanitize
        result['capacity_diagnostic']=sanitize(item['capacity_diagnostic'])
    if item.get('mode')=='context-packs' and 'context_pack_diagnostic' in item:
        from .context_packs import sanitize_capacity_diagnostic
        result['context_pack_diagnostic']=sanitize_capacity_diagnostic(item['context_pack_diagnostic'])
    result['payload_audit'] = 'verified' if item.get('payload_audit') == 'verified' else 'unverified'
    owner = item.get('owner')
    if isinstance(owner,str) and re.fullmatch('[0-9a-f]{32}',owner): result['owner'] = owner
    diagnostic=item.get('engine_diagnostic')
    if isinstance(diagnostic,dict):
        operation=diagnostic.get('operation')
        category=diagnostic.get('category')
        code=diagnostic.get('return_code')
        operations={'info','pull','run','create','start','stop','kill','exec','inspect','logs','ps','rm','unknown'}
        operations|={base+'_'+verb for base in ('network','volume','image') for verb in ('create','inspect','rm','ls')}
        if (operation in operations and category in {'command_timeout','rate_limited','image_missing',
            'engine_unavailable','network_timeout','permission_denied','engine_failed'} and
            (code is None or type(code) is int and -128 <= code <= 255) and diagnostic.get('outcome')=='unknown'):
            result['engine_diagnostic']={'operation':operation,'return_code':code,'category':category,'outcome':'unknown'}
    for key in ('released_manifest_sha256','candidate_manifest_sha256','baseline_manifest_sha256','candidate_lineage_sha256'):
        value = item.get(key)
        if isinstance(value,str) and re.fullmatch('[0-9a-f]{64}',value): result[key] = value
    if item.get('baseline_source')=='59752bef3e6b3ffde0ecbf38f34815d184043e20':result['baseline_source']=item['baseline_source']
    for key,value in {'baseline_payload_audit':'verified','migration':'v2-to-v3','legacy_fixture_count':5}.items():
        if item.get(key)==value:result[key]=value
    images = item.get('images',{})
    if not isinstance(images,dict): images = {}
    result['images'] = {key:value for key,value in images.items() if key in {'consumer','postgres','keycloak','ingress','lago','baseline'}
        and isinstance(value,str) and re.fullmatch(r'(?:[a-z0-9./:-]+@)?sha256:[0-9a-f]{64}',value)}
    return result
