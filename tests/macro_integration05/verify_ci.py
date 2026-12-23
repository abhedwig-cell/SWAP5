"""Read original selected CI ZIP bytes, coherent compiler closure and native images."""
import argparse,io,json,zipfile
from pathlib import Path
from evidence import H,ROOT,batch_images,call,native,paired
from composition import fixture

def verify(raw,source):
 z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip()is None
 get=lambda p:json.loads(z.read(p));top=get('result.json');assert top['complete']and top['source_head']==source
 assert len(top['commands'])==6 and all(c['returncode']==0 for c in top['commands'])
 records={};files={};paths=set()
 for opt in ('O0','O2'):
  for kind in ('default','composition','cold'):
   p=get(opt+'-'+kind+'/result.json');assert p['complete']and p['source_head']==source;records[opt,kind]=p
  paths|=set(records[opt,'default']['sources'])
 available=batch_images(paths);compiler=None;inventories=[]
 for opt in ('O0','O2'):
  d,c,r=(records[opt,k]for k in ('default','composition','cold'))
  if compiler is None:compiler=d['compiler_sha256']
  assert compiler==d['compiler_sha256']==c['compiler_sha256']==r['compiler_sha256']
  for path,digest in d['sources'].items():assert digest in available[path],path
  assert len(d['objects'])==len(d['sources'])==183 and len(d['runs'])==19
  assert c['objects'][:-2]==[dict(row,reused_verified=True)for row in d['objects'][:-1]]
  assert c['generated_source_sha256']==H(z.read(opt+'-composition/composition.f90'))
  assert z.read(opt+'-composition/composition.f90').decode().replace('\r\n','\n')==fixture()
  assert r['coherent_build_receipt_sha256']==H(z.read(opt+'-composition/result.json'))and r['executable_sha256']==c['executable_sha256']and r['compiler_calls']==0
  for kind,p in (('default',d),('composition',c),('cold',r)):
   for q in p['runs'].values():call(q)
   for q in p.get('objects',[]):
    if 'compile'in q:call(q['compile'],60 if 'serialized_reference_backend'in q['source']else 20)
   if 'link'in p:call(p['link'])
   for name,row in p['files'].items():
    value=z.read(opt+'-'+kind+'/'+name);assert len(value)==row['bytes']and H(value)==row['sha256']
   if kind!='cold':
    assert '-'+opt in p['flags']
    for flag in ('-ffp-contract=off','-march=x86-64','-mtune=generic'):assert flag in p['flags']
  before=[z.read(opt+'-composition/'+n)for n in ('direct-off.bin','composition-off-before.bin','composition-off-after.bin')];assert before[0]==before[1]==before[2]
  assert native(z.read(opt+'-composition/composition-macro-before.bin'))==native(z.read(opt+'-composition/composition-macro-after.bin'))
  inventories+=paired(c['runs']['off-on-off']['stdout'])
  for name in ('exchange','drainage'):assert native(z.read(opt+'-cold/'+name+'-hot.bin'))==native(z.read(opt+'-cold/'+name+'-cold.bin'))
  files[opt]={kind:records[opt,kind]['files']for kind in ('composition','cold')}
 assert files['O0']==files['O2']
 return dict(complete=True,original_artifact_sha256=H(raw),source_head=source,compiler_sha256=compiler,current_compiled_production_and_fixture_units_exact=183,actual_native_routes=50,O0_O2_complete_images_exact=True,paired_inventory_rows=inventories,files=files['O0'],model_executions_by_reader=0,compiler_executions_by_reader=0,canonical_admitted=False)

def main():
 p=argparse.ArgumentParser();p.add_argument('--artifact',type=Path,required=True);p.add_argument('--source',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 result=verify(a.artifact.read_bytes(),a.source);assert not a.output.exists();a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
