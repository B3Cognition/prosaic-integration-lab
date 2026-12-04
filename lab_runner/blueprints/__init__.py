"""Copyable application hosts, backed by public installed SDK APIs."""
from pathlib import Path
import shutil

ROOT = Path(__file__).parent
BLUEPRINTS = {
    'nemotron-correction': ROOT / 'nemotron_correction',
    'guarded-recovery': ROOT / 'guarded_recovery',
    'catalogue-ontology': ROOT / 'catalogue_ontology',
    'sub-agents': ROOT / 'sub_agents',
    'mcp-client': ROOT / 'mcp_client',
    'parallel-tools': ROOT / 'parallel_tools',
    'tool-evidence': ROOT / 'tool_evidence',
    'sent-effort': ROOT / 'sent_effort',
    'accounting-metadata': ROOT / 'accounting_metadata',
    'workflow-enforcement': ROOT / 'workflow_enforcement',
    'request-headers': ROOT / 'request_headers',
    'revision-review': ROOT / 'revision_review',
    'conversation-caps': ROOT / 'conversation_caps',
    'provider-retry': ROOT / 'provider_retry',
    'rule-admission': ROOT.parent / 'rule_admission' / 'blueprint',
}


def copy_blueprint(name, destination):
    """Copy a complete example without replacing an existing consumer directory."""
    if type(name) is not str or name not in BLUEPRINTS:
        raise ValueError('unknown feature blueprint')
    return Path(shutil.copytree(BLUEPRINTS[name], destination,
        ignore=shutil.ignore_patterns('__pycache__', '*.pyc')))
