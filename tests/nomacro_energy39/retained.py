"""Recover six exact existing numerical units at the actual compiler/flags."""
import hashlib,json,pathlib,subprocess,sys,io,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2]
from tests.nomacro_energy34.retained import archive,WIN,UBUNTU
H=lambda b:hashlib.sha256(b).hexdigest();DATA='014b0fdc99f22d20bd1f3a9a62a8becd686647ea';SCI32='fd1cb3b01c0b754f25a10cc3c88e151b490b3db8';LOCAL='d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371'
PINS={(WIN,'O0'):'16239110669',(WIN,'O2'):'16238317726',(UBUNTU,'O0'):'16238261466',(UBUNTU,'O2'):'16238367588'}
def recover(output,pin,opt):
 assert (pin,opt) in PINS or pin==LOCAL
 cur=archive(DATA,'integration/nomacro-energy32/RAW/ENERGY32_CURRENT_RAW_V1.zip','517ce57dc70db313a7d51a5e5b1de02abd416e3f31da5f6620a27393cf8bffbb');members={};original_http=None
 if pin!=LOCAL:
  aid=PINS[(pin,opt)];body=cur.read('native/'+aid+'.zip');z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;prefix='energy32/primitive/';get=lambda n:z.read(prefix+n);names=[n.removeprefix(prefix) for n in z.namelist() if n.startswith(prefix) and not n.endswith('/')];original_http=dict(id=int(aid),sha256=H(body),actual_scientific_source=SCI32)
 else:
  hist=archive(DATA,'integration/nomacro-energy32/RAW/ENERGY32_HISTORY_RAW_V1.zip','913a534f678011068430bf5e6d26990174c793fc55c5cd102087b0d6977269de');inv=json.loads(hist.read('ORIGINAL_FILE_INVENTORY.json'));prefix='local-energy32-phase-soil-'+opt+'-v1/build/';nested={};names=[n.removeprefix(prefix) for n in inv if n.startswith(prefix)]
  def get(n):
   p=inv[prefix+n];s=p['storage']
   if s['kind']=='payload':b=hist.read(s['member'])
   elif s['kind']=='current_member':b=cur.read(s['member'])
   else:
    if s['container'] not in nested:nested[s['container']]=zipfile.ZipFile(io.BytesIO(cur.read(s['container'])))
    b=nested[s['container']].read(s['member'])
   assert len(b)==p['bytes'] and H(b)==p['sha256'];return b
 build=get('BUILD.json');meta=json.loads(build);assert meta['compiler_sha256']==pin and meta['optimization']==opt
 if pin!=LOCAL:assert meta['actual_source']==SCI32
 output.mkdir(exist_ok=False)
 for n in names:
  if n=='BUILD.json' or n in [str(i)+'.o' for i in range(6)] or n.endswith('.mod'):
   assert '/' not in n and '\\' not in n;b=get(n);(output/n).write_bytes(b);members[n]=dict(bytes=len(b),sha256=H(b),original_path=prefix+n)
 for i,(source,sha) in enumerate(list(meta['sources'].items())[:6]):
  b=subprocess.check_output(['git','cat-file','blob',meta['actual_source']+':'+source],cwd=ROOT);assert sha in (H(b),H(b.replace(b'\n',b'\r\n'))) and (ROOT/source).read_bytes().replace(b'\r\n',b'\n')==b;assert H((output/(str(i)+'.o')).read_bytes())==meta['objects'][str(i)+'.o']
 result=dict(status='SIX_ORIGINAL_NUMERICAL_UNITS_EXACT_NO_OLD_EXECUTIONS',actual_recovery_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),original_actual_compilation_source=meta['actual_source'],original_BUILD_sha256=H(build),compiler_sha256=pin,optimization=opt,original_HTTP=original_http,accepted_data=DATA,files=members,compiler_executions=0,model_periods_executed=0);(output/'REUSED.json').write_text(json.dumps(result,indent=2)+'\n');return result
