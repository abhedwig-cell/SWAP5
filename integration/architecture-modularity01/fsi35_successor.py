"""Register the actual typed isolation source; original FSI35 native oracles remain mandatory."""
import hashlib
from pathlib import Path
import subprocess
import types

R = Path(__file__).resolve().parents[2]


def verified_successor(prior):
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=R)

    path = 'integration/architecture-modularity01/verify_scope.py'
    owner = types.ModuleType('architecture_modularity_source')
    owner.__file__ = str(R / path)
    exec(compile(git('show', 'HEAD:' + path), owner.__file__, 'exec'), owner.__dict__)
    owner.check()
    result = {}
    for path in prior['source_inventory']:
        body = git('show', 'HEAD:' + path)
        result[path] = (owner.IMPLEMENTATION, {
            'git_blob': git('rev-parse', 'HEAD:' + path).decode().strip(),
            'LF_sha256': hashlib.sha256(body).hexdigest()})
    assert len(result) == 29
    assert len(owner.PRODUCTION.intersection(result)) == 3
    return result
