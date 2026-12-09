"""Read exact retained local/native E46 fixtures; no closed owner/model call."""
import hashlib,io,json,pathlib,zipfile
from tests.nomacro_energy39.retained import archive,WIN,UBUNTU
H=lambda b:hashlib.sha256(b).hexdigest()
DATA='eb9567d4239ab544c697599d85f87dfe25511716'
CURRENT='integration/nomacro-energy46/RAW/ENERGY46_CURRENT_RAW_V1.zip'
SHA='70f5c05cbfdb3b49a75ae373ef639547d545f4bfc1b0ac38b0c161ec7f6c299a'
PINS={(WIN,'O0'):('16289111718','a418805df3b351505acc0f6e9e70011336768f5023d735096db2a756658f313f'),(WIN,'O2'):('16290251073','fe52ad0ce2c59c5e6f43616b679633e5d944be0ca15346fc62b5f070d01313a5'),(UBUNTU,'O0'):('16291155536','d0bcba0fbe2618444ef5933a3a7044531c8cbd388c5ecea550c9000a6b119d78'),(UBUNTU,'O2'):('16290456023','3abe7155f4dc2e782e1761fb61206544db6b3b3fb696310f16595d8110540010')}

def native_archive(pin,opt):
 raw=archive(DATA,CURRENT,SHA);aid,sha=PINS[pin,opt];body=raw.read('native-main/'+aid+'.zip');assert H(body)==sha;z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None;return z,dict(data=DATA,archive_sha256=SHA,compiler_sha256=pin,optimization=opt,original_HTTP_id=int(aid),original_HTTP_sha256=sha)

def mapped(name):
 if name.startswith('inputs-v1/'):return 'inputs/'+name.removeprefix('inputs-v1/')
 if name.startswith('local-O0-v1/'):return 'trial/'+name.removeprefix('local-O0-v1/')
 assert name=='LOCAL_O0_V1_EXECUTION.json';return 'trial/EXECUTION.json'

def recover(output,pin,opt):
 z,record=native_archive(pin,opt);output.mkdir(exist_ok=False);names=['inputs-v1/INPUT.dat','inputs-v1/CASES.json','LOCAL_O0_V1_EXECUTION.json','local-O0-v1/RESULT.json','local-O0-v1/full/STATE-000028.bin','local-O0-v1/refusal/PARENTS.txt','local-O0-v1/refusal/STDOUT.txt'];record['files']={}
 for name in names:
  b=z.read(mapped(name));p=output/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);record['files'][name]=dict(bytes=len(b),sha256=H(b),original_HTTP_member=mapped(name))
 old=json.loads(z.read('build/BUILD.json'));assert old['actual_source']=='070057a109ee79c2a8a98cc34e103db7f87c802b' and old['compiler_sha256']==pin and old['optimization']==opt
 record.update(status='EXACT_ORIGINAL_E46_NATIVE_FIXTURES_RECOVERED_NO_MODEL_OR_COMPILER',original_actual_compilation_source=old['actual_source'],compiler_executions=0,model_executions=0);(output/'RETAINED_NATIVE_FIXTURE.json').write_text(json.dumps(record,indent=2)+'\n');return record

def reader(retained):
 marker=retained/'RETAINED_NATIVE_FIXTURE.json'
 if marker.exists():
  record=json.loads(marker.read_bytes());z,pin=native_archive(record['compiler_sha256'],record['optimization']);assert all(record[k]==v for k,v in pin.items())
  def old(name):
   b=(retained/name).read_bytes();assert b==z.read(mapped(name));assert H(b)==record['files'][name]['sha256'];return b
  return old
 history=archive(DATA,'integration/nomacro-energy46/RAW/ENERGY46_HISTORY_RAW_V1.zip','bedd9ab0fd65696a5db2114a251a058dcfe1c7b251fb9955f50ed17f4617c6dc');inventory=json.loads(history.read('ORIGINAL_FILE_INVENTORY.json'))
 def old(name):
  b=(retained/name).read_bytes();p=inventory['audit/'+name];assert len(b)==p['bytes'] and H(b)==p['sha256'];return b
 return old
