"""Retain standalone O0/O2 event state controls without application promotion."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def retain(work):
 assert not git('status','--porcelain=v1','--untracked-files=all');members={};inventory={};duplicates={};known={};reports={}
 for opt in ('O0','O2'):
  directory=work/('energy26-event-state-'+opt+'-v1')/'component';r=json.loads((directory/'RESULT.json').read_bytes());assert r['actual_source']=='6ca587d2331c1c1864789235b1f955deef3ef483' and r['refusal_controls']==83 and r['fresh_event_frames']==11 and r['old_compiled_client_full_output_exact'] and not r['full_event_application_qualified'];reports[opt]=r
  for p in sorted(directory.rglob('*')):
   if not p.is_file():continue
   assert not p.is_symlink();n='local/'+opt+'/'+p.relative_to(directory).as_posix();b=p.read_bytes();pin=H(b);inventory[n]=dict(bytes=len(b),sha256=pin)
   if pin in known:duplicates[n]=dict(**inventory[n],retained_member=known[pin])
   else:members[n]=b;known[pin]=n
 for folder,prefix in [('app/soil_energy26','component'),('tests/nomacro_energy26','method'),('integration/nomacro-energy26','contract')]:
  for p in (ROOT/folder).iterdir():
   if p.is_file():members[prefix+'/'+p.name]=p.read_bytes()
 members['ORIGINAL_LOCAL_INVENTORY.json']=(json.dumps(inventory,indent=2)+'\n').encode();members['IDENTICAL_INTERNAL_FILES.json']=(json.dumps(duplicates,indent=2)+'\n').encode();source=git('rev-parse','HEAD').decode().strip();mf=dict(schema='SWAP5_ENERGY26_STANDALONE_EVENT_COMPONENT_CHECKPOINT01',retention_source=source,actual_compiled_component_source='6ca587d2331c1c1864789235b1f955deef3ef483',role='Standalone explicit LIQUID_EXPORT immediate capacity and deferred observed harvest-reset state transitions, 83 refusal/canonical-owner-and-caller retry controls and11 fresh 100-digit event balances per O0/O2. Actual old compiled E24 state client remains exact. No application delivery, B1 step, original project period or global science qualification is inferred.',full_event_application_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,files={n:dict(bytes=len(b),sha256=H(b)) for n,b in members.items()});members['MANIFEST.json']=(json.dumps(mf,indent=2)+'\n').encode();buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for n,b in sorted(members.items()):z.writestr(n,b)
 body=buf.getvalue();assert len(body)<30*1024**2;parent='9693511d6fb58c5b16f4367da53ff624c1498240';path='integration/nomacro-energy26/RAW/ENERGY26_EVENT_COMPONENT_CHECKPOINT01.zip';spec=importlib.util.spec_from_file_location('writer',ROOT/'tests/nomacro_energy13/retain_raw.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w);stage=w.put_files(parent,{path:body},'refs/heads/codex/nomacro-energy26-component-staging','Preserve actual standalone event state and unchanged compiled caller controls');commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',parent,'-p',source,'-m','Retain standalone O0 O2 event heat/refusal evidence without application or global promotion').decode().strip();actual=git('cat-file','blob',commit+':'+path);assert actual==body
 with zipfile.ZipFile(io.BytesIO(actual)) as z:
  assert z.testzip() is None
  for n,pin in mf['files'].items():b=z.read(n);assert H(b)==pin['sha256'] and len(b)==pin['bytes']
 git('update-ref','refs/heads/codex/nomacro-energy26-data01',commit,parent);r=dict(data_commit=commit,path=path,sha256=H(body),bytes=len(body),members=len(members),original_files=len(inventory),identical_files=len(duplicates),actual_compiled_source='6ca587d2331c1c1864789235b1f955deef3ef483',full_event_application_qualified=False);(work/'energy26-capacity-event-contract-v1/COMPONENT_CHECKPOINT_RESULT.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);a=p.parse_args();retain(a.work)
