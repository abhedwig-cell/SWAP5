"""Read the actual closed wet caller objects for the exact compiler/variant."""
import hashlib,io,json,os,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def wet_caller(opt,pin):
 local=pin=='d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371'
 data='a71c5b310f08c3e66dd62c5350146cb8ebf5086f' if local else 'b154ec055d51863fed87be504a56875e7f4f5e82';path='integration/nomacro-energy22/RAW/'+('ENERGY22_COUPLED_CHECKPOINT01.zip' if local else 'ENERGY22_RAW_V1.zip')
 raw=subprocess.check_output(['git','cat-file','blob',data+':'+path],cwd=ROOT);assert H(raw)==('03f3d51796a114d60d13d3ef170d41799583133b0f5eb72eebeefe05a66d8204' if local else '818c91025a91724ae472ca1c633f6ba11c317429c41664ab97b83ed1f69231b0');z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;provenance=dict(data=data,path=path,sha256=H(raw),HTTP=None)
 if local:prefix='local/'+opt+'/coupled/';expected='85e9215c112a30aea2ebf7242f290da3c96b4fdd'
 else:
  hosts={'863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6':'Windows','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e':'Ubuntu'};assert pin in hosts
  ids={('Windows','O0'):('16160206593','dab30bb2c367bb3131843265c9e8620bf2eec96041c9c7c6bf3f5dd6bd29dced'),('Windows','O2'):('16160775667','1f46a4ad158f0c2ea24d6fcb4c1bedc8a20e68622485b02d110b197e43b09abe'),('Ubuntu','O0'):('16159667322','16c284d2cf797dabeee789ac65ce74c6c7af51fee11cc100794d2c02f0997a9a'),('Ubuntu','O2'):('16158808661','9fbc4a93c1fdd04af5d3543d79d18cf7d48496ca9f7162e7ae5c6cb6cfd3a5c0')}
  artifact,digest=ids[(hosts[pin],opt)];body=z.read('audit/'+artifact+'.zip');assert H(body)==digest;z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;prefix='coupled/';expected='15243a18e8e653907068ecd36c6ac343b697fb23';provenance['HTTP']=dict(id=artifact,sha256=digest,actual_source=expected)
 report=json.loads(z.read(prefix+'RESULT.json'));assert report['compiler_sha256']==pin and report['optimization']==opt and report['actual_source']==expected and report['positive_controls']==9 and report['refusal_controls']==24
 return z,prefix,provenance
