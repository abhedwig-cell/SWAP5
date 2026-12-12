"""Fresh real Git attributes plus exact indexed text-byte identity.

No Git EOL statistics or source namespace is synthesized. The indexed blob ID
proves the entire permitted text spelling. Opaque/-text payloads cannot enter
this conversion. Unusual text still uses the existing actual Git EOL reader.
"""
import hashlib,subprocess
PLAIN_BYTES=bytes([9,10,*range(32,127),*range(128,256)])


def attributes(repository,paths):
    assert len(paths)==len(set(paths))
    if not paths:return {},0
    raw=subprocess.check_output(['git','check-attr','-z','--stdin','text','eol'],cwd=repository,
                                input=b''.join(p.encode()+b'\0' for p in paths))
    fields=raw.split(b'\0');assert fields.pop()==b'' and len(fields)==6*len(paths)
    result={}
    for index in range(0,len(fields),3):
        path,key,value=(v.decode() for v in fields[index:index+3])
        assert path in paths and key in ['text','eol'] and key not in result.setdefault(path,{})
        result[path][key]=value
    assert set(result)==set(paths) and all(set(v)=={'text','eol'} for v in result.values())
    return result,1


def indexed_text(raw,path,digest,actual_attributes):
    blob=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
    assert actual_attributes['text']!='unset','Changed opaque scientific bytes: '+path
    assert b'\0' not in raw,'Changed opaque scientific bytes: '+path
    canonical=raw.replace(b'\r\n',b'\n')
    assert blob(canonical)==digest,'Changed actual indexed text body: '+path
    # The proof is narrower than the old index-LF condition. It derives LF only
    # for plain text; caller falls back to real Git statistics for other text.
    if b'\n' not in canonical or canonical.translate(None,PLAIN_BYTES):
        return False
    return True
