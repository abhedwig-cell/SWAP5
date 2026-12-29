"""Preserve actual original-event observations and expected old-profile refusals."""
import argparse,hashlib,importlib.util,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def retain(work):
 assert not git('status','--porcelain=v1','--untracked-files=all');directory=work/'energy26-original-events-O2-v1/events';r=json.loads((directory/'RESULT.json').read_bytes());assert r['actual_source']=='263bdd9f7129140f1479f50333efb7c23cee0d50' and r['production_source_compiles']==r['original_legacy_compiles']==r['actual_B1_steps_executed']==r['original_project_periods_executed']==0 and not r['new_event_heat_model_implemented'] and not r['new_event_heat_model_qualified'] and r['old_declared_E24_profile_correctly_refuses_unowned_event']
 members={'local/'+p.relative_to(directory).as_posix():p.read_bytes() for p in directory.rglob('*') if p.is_file()}
 for folder,prefix in [('tests/nomacro_energy26','method'),('integration/nomacro-energy26','contract')]:
  for p in (ROOT/folder).iterdir():
   if p.is_file():members[prefix+'/'+p.name]=p.read_bytes()
 for p in (ROOT/'tests/nomacro_energy26').iterdir():
  if p.name!='retain_event.py':assert p.read_bytes().replace(b'\r\n',b'\n')==git('cat-file','blob',r['actual_source']+':tests/nomacro_energy26/'+p.name)
 source=git('rev-parse','HEAD').decode().strip();mf=dict(schema='SWAP5_ENERGY26_ORIGINAL_EVENT_CHECKPOINT01',retention_source=source,actual_neutral_caller_source=r['actual_source'],role='Actual original capacity versus harvest stock/accounting chronology; seeded admitted warm heat-state API, no B1 step. Two expected E24 out-of-contract refusals retained, not new event-heat qualification. LIQUID_EXPORT arithmetic is conditional on an explicit proposed policy; the original thermal phase is not inferred.',new_event_heat_model_implemented=False,new_event_heat_model_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,files={n:dict(bytes=len(b),sha256=H(b)) for n,b in members.items()});members['MANIFEST.json']=(json.dumps(mf,indent=2)+'\n').encode();out=io.BytesIO()
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for n,b in sorted(members.items()):z.writestr(n,b)
 body=out.getvalue();assert len(body)<30*1024**2;parent='5f70a6fb7e689adbb37be36848ee44ad114e4cf0';path='integration/nomacro-energy26/RAW/ENERGY26_ORIGINAL_EVENT_CHECKPOINT01.zip';spec=importlib.util.spec_from_file_location('writer',ROOT/'tests/nomacro_energy13/retain_raw.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w);stage=w.put_files(parent,{path:body},'refs/heads/codex/nomacro-energy26-event-staging','Preserve actual original canopy capacity and delayed harvest event observations');commit=git('commit-tree',git('rev-parse',stage+'^{tree}').decode().strip(),'-p',parent,'-p',source,'-m','Retain original event probe and expected refusal roles without energy promotion').decode().strip();actual=git('cat-file','blob',commit+':'+path);assert actual==body
 with zipfile.ZipFile(io.BytesIO(actual)) as z:
  assert z.testzip() is None
  for n,pin in mf['files'].items():b=z.read(n);assert H(b)==pin['sha256'] and len(b)==pin['bytes']
 git('update-ref','refs/heads/codex/nomacro-energy26-data01',commit,'0'*40);result=dict(data_commit=commit,path=path,sha256=H(body),bytes=len(body),members=len(members),actual_probe_source=r['actual_source'],new_event_heat_model_qualified=False);(work/'energy26-capacity-event-contract-v1/EVENT_CHECKPOINT_RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);a=p.parse_args();retain(a.work)
