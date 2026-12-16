"""Exact original RIA12 active constitutive Jacobian and cache-definedness patch; explicit source identities only."""
from pathlib import Path
import hashlib,json


def source(original,name):
    root=Path(__file__).parent
    manifest=json.loads((root/'manifest.json').read_text())['files'][name]
    digest=hashlib.sha256(original).hexdigest()
    variants=[v for v in manifest['variants'] if v['original_sha256']==digest]
    if len(variants)!=1:raise ValueError('Foreign original RIA12 active constitutive source: '+name)
    variant=variants[0];ending=variant['ending'];result=original
    for edit in manifest['ordered_literal_edits']:
        old=edit['before'].encode('cp1252');new=edit['after'].encode('cp1252')
        if ending=='CRLF':old=old.replace(b'\n',b'\r\n');new=new.replace(b'\n',b'\r\n')
        if result.count(old)!=1:raise ValueError('Changed original RIA12 active constitutive seam: '+name)
        result=result.replace(old,new,1)
    if hashlib.sha256(result).hexdigest()!=variant['corrected_sha256']:
        raise ValueError('Foreign corrected RIA12 active constitutive source: '+name)
    return result
