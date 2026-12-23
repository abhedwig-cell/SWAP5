"""Identify a checkout or verified source distribution without inventing a HEAD."""
import hashlib
import json
import re
import subprocess
from pathlib import Path, PurePosixPath


def source_commit(root):
    root = Path(root).resolve()
    manifest = root / 'RELEASE_MANIFEST.json'
    if manifest.is_file():
        record = json.loads(manifest.read_text(encoding='utf-8'))
        identity = record['source_commit']
        if not re.fullmatch('[0-9a-f]{40}', identity) or not record['files']:
            raise ValueError('Invalid source distribution identity')
        for name, digest in record['files'].items():
            rel = PurePosixPath(name)
            if rel.is_absolute() or '..' in rel.parts or '\\' in name or ':' in name:
                raise ValueError('Invalid source distribution path')
            path = root.joinpath(*rel.parts)
            if not path.resolve().is_relative_to(root) or path.is_symlink():
                raise ValueError('Source distribution path escapes root')
            if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError('Source distribution bytes differ: ' + name)
        return identity
    top = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], cwd=root, text=True).strip()
    if Path(top).resolve() != root:
        raise ValueError('Source root is neither a checkout nor a verified distribution')
    return subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
