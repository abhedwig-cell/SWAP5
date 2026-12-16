"""Locate retained original private-state declarations; not a rollback proof.

This lexical inventory deliberately does not assert completeness of Fortran SAVE
semantics, heap ownership or restart coverage. Source bytes are matched to the
already retained original-provider CAS provenance before being inspected.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cache', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    cache = a.cache.resolve()
    provenance = json.loads((cache / 'PROVENANCE.json').read_text())
    by_suffix = {name.split('/provider/', 1)[1]: (name, value)
                 for name, value in provenance['members'].items() if '/provider/' in name}
    files, rows = [], []
    for path in sorted((cache / 'provider/build/swap-selected').glob('*.f90')):
        rel = path.relative_to(cache / 'provider').as_posix()
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        name, custody = by_suffix[rel]
        assert custody['sha256'] == digest
        files.append(dict(path=rel, sha256=digest, retained_member=name, locator=custody))
        for line_no, line in enumerate(path.read_text(encoding='cp1252').splitlines(), 1):
            code = line.split('!', 1)[0].strip()
            kind = None
            if re.search(r'\bsave\b', code, re.I):
                kind = 'explicit_SAVE_lexical'
            elif re.match(r'data\b', code, re.I):
                kind = 'DATA_lexical'
            elif '::' in code and '=' in code and not re.search(r'\bparameter\b', code, re.I):
                kind = 'initialized_declaration_requires_scope_review'
            if kind:
                rows.append(dict(path=rel, line=line_no, kind=kind, declaration=code))
    result = dict(status='SOURCE_BOUND_LEXICAL_INVENTORY_NOT_PRIVATE_ROLLBACK_QUALIFICATION',
        original_retained_ref=provenance['retained_ref'], provider_source_files=len(files),
        files=files, declarations=rows, completeness_claim=False,
        explicit_exclusions=['Scope/host association analysis', 'Continuation parsing',
            'Implicit module storage without initialization', 'Heap/alias and external-library state',
            'Runtime write/capture/restore coverage'],
        next_required='Map each relevant declaration to actual readers/writers and native capture; instrument real rejection/retry before claiming complete original private closure')
    a.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(source_files=len(files), lexical_candidates=len(rows), completeness=False)))


if __name__ == '__main__':
    main()
