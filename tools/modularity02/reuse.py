"""Byte-verifiable reuse eligibility; existing owning admission remains required.

A receipt names logical artifacts under source, caller, contract, input, test,
oracle, object, executable, toolchain and environment roles. Physical paths may
move; logical identities and bytes may not. Hashes of original evidence must be
verified too. Missing closure knowledge is an owner blocker, never inferred PASS.
"""
import hashlib
from pathlib import Path

ROLES = {'source', 'caller', 'contract', 'input', 'test', 'oracle', 'object',
         'executable', 'toolchain', 'environment', 'evidence'}
SEMANTICS = ('claim', 'domain', 'state_schema', 'numerical_policy', 'event_timing',
             'flags', 'authority', 'closure_review')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify(receipt):
    if receipt.get('status') != 'PASS' or receipt.get('closure_review') != 'EXPLICIT_COMPLETE_FOR_NAMED_CLAIM':
        raise ValueError('Terminal PASS and explicit closure review required')
    if any(not receipt.get(k) for k in SEMANTICS):
        raise ValueError('Missing semantic identity')
    if set(receipt.get('artifacts', {})) != ROLES:
        raise ValueError('Missing or unknown artifact role')
    inventory = {}
    for role, artifacts in receipt['artifacts'].items():
        if not artifacts:
            raise ValueError('Empty artifact role: ' + role)
        inventory[role] = {}
        for name, artifact in artifacts.items():
            if sha(artifact['path']) != artifact['sha256']:
                raise ValueError('Artifact differs: ' + role + '/' + name)
            inventory[role][name] = artifact['sha256']
    return inventory


def eligible(prior, current):
    old, new = verify(prior), verify(current)
    if old != new or any(prior[k] != current[k] for k in SEMANTICS):
        raise ValueError('Relevant dependency or semantic surface changed')
    return dict(status='ELIGIBLE_FOR_OWNER_REUSE', claim=prior['claim'],
                original_candidate=prior['candidate'], current_candidate=current['candidate'],
                original_evidence=old['evidence'], new_model_executions=0,
                admission_authorized=False,
                limit='Owner must establish closure completeness and accepted scope; no new combination is qualified')
