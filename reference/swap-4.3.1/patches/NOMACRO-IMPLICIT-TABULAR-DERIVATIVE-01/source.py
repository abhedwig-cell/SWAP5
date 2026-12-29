"""Exact original tabular conductivity derivative correction; declared encodings only."""
from pathlib import Path
import hashlib,json

def source(original):
    manifest=json.loads(Path(__file__).with_name('manifest.json').read_text())
    digest=hashlib.sha256(original).hexdigest()
    if digest==manifest['original_sha256']:ending='CRLF';expected=manifest['corrected_sha256']
    elif digest==manifest['original_lf_sha256']:ending='LF';expected=manifest['corrected_lf_sha256']
    else:raise ValueError('Foreign original tabular derivative source')
    corrected=original
    for edit in manifest['ordered_literal_edits']:
        old=edit['before'].encode();new=edit['after'].encode()
        if ending=='LF':old=old.replace(b'\r\n',b'\n');new=new.replace(b'\r\n',b'\n')
        if corrected.count(old)!=1:raise ValueError('Changed original tabular derivative seam')
        corrected=corrected.replace(old,new,1)
    if hashlib.sha256(corrected).hexdigest()!=expected:raise ValueError('Foreign corrected tabular derivative source')
    return corrected
