"""Read exact admitted E20 compiler-coherent component bytes; no model replay."""
import hashlib,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
NATIVE={
 ('Windows','O0'):('16144967641','36a83931e22cc695e520f0e14affcaef8662c2a61319e515647eab80c6c46a4b'),
 ('Windows','O2'):('16144813122','d0c03e064517cf1ddd487feac1f2e0288e7f0b7aa05292f93cf4fcd36b386cf3'),
 ('Ubuntu','O0'):('16144039128','cf01378ab67b3225d1d1813ea57a17299d472ce5f6093439b1813d3384e22860'),
 ('Ubuntu','O2'):('16145131711','5adf801fb4ef2d0490903ba683fb199ae40d174f11421cc87bab1be362e3408c')}

def archive(opt,compiler_hash):
    local=compiler_hash=='d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371'
    if local:
        data='270ba9a29f8a2e01aee7e7b5a6f7811b6f806b97';path='integration/nomacro-energy20/RAW/ENERGY20_LOCAL_CHECKPOINT01.zip';pin='deb37fb876d90779d5d9bb6690503ede83bb4c108a59be937c5cac36aa8ab56b'
    else:
        data='bbbedeb4dff088f30931bf3e71029712f0ed28b9';path='integration/nomacro-energy20/RAW/ENERGY20_RAW_V1.zip';pin='66b27248eeeb8001c57a1e1e9fa66e6e21948a060414cd652fb30a15bb7c1237'
    raw=subprocess.check_output(['git','cat-file','blob',data+':'+path],cwd=ROOT);assert H(raw)==pin
    z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
    provenance=dict(data=data,path=path,sha256=pin,original_HTTP=None)
    if local:prefix='local/'+opt+'/component-v1/'
    else:
        hosts={'863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6':'Windows','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e':'Ubuntu'}
        assert compiler_hash in hosts,'No accepted compatible E20 compiler; do not mix .mod providers'
        artifact,digest=NATIVE[hosts[compiler_hash],opt];body=z.read('audit/'+artifact+'.zip');assert H(body)==digest
        provenance['original_HTTP']=dict(artifact=artifact,sha256=digest,host=hosts[compiler_hash])
        z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;prefix='component/'
    receipt=json.loads(z.read(prefix+'RESULT.json'));assert receipt['compiler_sha256']==compiler_hash and receipt['optimization']==opt
    return z,prefix,receipt,provenance

def recover(output,opt,compiler_hash,paths):
    output.mkdir(exist_ok=False);z,prefix,receipt,provenance=archive(opt,compiler_hash);pins={}
    for path in paths:
        for suffix in ('.o','.mod'):
            name=Path(path).stem+suffix;body=z.read(prefix+name);(output/name).write_bytes(body);pins[name]=H(body)
    (output/'RESULT.json').write_bytes(z.read(prefix+'RESULT.json'))
    (output/'REUSED_ACCEPTED_COMPONENT_BYTES.json').write_text(json.dumps(dict(role='Exact original E20 compiler/source/object bytes, no E21 source projection',archive=provenance,original_producer_source=receipt['actual_source'],members=pins),indent=2)+'\n',encoding='utf8')
    return provenance
