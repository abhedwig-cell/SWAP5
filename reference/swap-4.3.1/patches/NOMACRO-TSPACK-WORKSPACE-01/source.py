"""Proposed original disjoint iteration workspace correction; exact original identity only."""
from pathlib import Path
import hashlib,json

def source(original):
    manifest=json.loads(Path(__file__).with_name('manifest.json').read_text())
    if hashlib.sha256(original).hexdigest()!=manifest['original_sha256']:raise ValueError('Foreign original TSPACK source')
    corrected=original
    for edit in manifest['ordered_literal_edits']:
        old=edit['before'].encode();new=edit['after'].encode()
        if corrected.count(old)!=1:raise ValueError('Changed original SNHCSH seam')
        corrected=corrected.replace(old,new,1)
    if hashlib.sha256(corrected).hexdigest()!=manifest['corrected_sha256']:raise ValueError('Foreign corrected TSPACK source')
    return corrected
