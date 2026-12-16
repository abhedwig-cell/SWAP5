"""Preserve new original science outputs once; reference frozen providers by hash."""
from pathlib import Path
import argparse,hashlib,io,json,subprocess,zipfile
ROOT=Path(__file__).resolve().parents[2];P='integration/nomacro-science07';H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a,input=None):return subprocess.check_output(['git','-c','gc.auto=0',*a],cwd=ROOT,input=input)
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--work-root',type=Path,required=True);a=parser.parse_args();W=a.work_root;E=W/'evidence';actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all')
 files={}
 for opt in ['O0','O2']:
  root=W/('science07-local-'+opt+'-v1')
  for path in root.rglob('*'):
   if not path.is_file():continue
   relative=path.relative_to(root)
   if relative.parts[0] in ['provider','hupsel-build']:continue
   assert not path.is_symlink();files[opt+'/'+relative.as_posix()]=path.read_bytes()
 for path in E.glob('SCIENCE07_*.json'):files['reports/'+path.name]=path.read_bytes()
 for path in (ROOT/'tests/nomacro_science07').glob('*'):
  if path.is_file():files['methods/'+path.name]=path.read_bytes()
 files['retention-source/ENERGY_FINDING.md']=(ROOT/P/'ENERGY_FINDING.md').read_bytes()
 manifest=dict(retention_source=actor,raw_roles_preserved=True,source_or_failure_roles_rebound=False,frozen_provider_and_original_bundles='See each optimization RETAINED_MEMBERS.json, exact original Git archive refs and member hashes; these duplicate provider copies are not stored again.',original_setup_and_reader_roles=['Initial local bundle setup lacked the frozen restart publisher; no model day was accepted in that attempt.','Second forced attempt stopped at the original exclusive macro.bin writer; original stderr and completed control remain preserved.','Initial independent operand reader treated round-trip decimal prints as different real values; corrected reader reconstructs actual binary64 operands before high precision algebra. No model or tolerance was changed.','Older successful initial-window probes lacked the dirty-trial witness; V2 reports bind the later complete observation.'],files={n:dict(bytes=len(b),sha256=H(b)) for n,b in sorted(files.items())})
 files['MANIFEST.json']=json.dumps(manifest,indent=2).encode()+b'\n';target=E/'SCIENCE07_ORIGINAL_LOCAL_RESIDUAL_ENERGY_AND_INTERNAL_REFUSAL_RAW_V1.zip';assert not target.exists()
 with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for n,b in sorted(files.items()):z.writestr(n,b)
 with zipfile.ZipFile(target) as z:
  assert z.testzip() is None
  for n,b in files.items():assert z.read(n)==b
 proof=dict(status='ALL_NEW_RAW_MEMBERS_CRC_AND_SHA_READ_BACK',retention_source=actor,archive=target.name,sha256=H(target.read_bytes()),bytes=target.stat().st_size,members=len(files),manifest_sha256=H(files['MANIFEST.json']),original_provider_copies_referenced_not_repeated=True)
 # Build new directory trees in memory; no disposable index or extra checkout.
 additions={target.name:target.read_bytes(),'RAW_CUSTODY_V1.json':json.dumps(proof,indent=2).encode()+b'\n'}
 additions.update({n.split('/',1)[1]:b for n,b in files.items() if n.startswith('reports/')})
 def entries(spec):return {name:header for row in git('ls-tree','-z',spec).split(b'\0') if row for header,name in [row.split(b'\t',1)]}
 rows=entries(actor+':'+P)
 for n,b in additions.items():rows[n.encode()]=b'100644 blob '+git('hash-object','-w','--stdin',input=b).strip()
 tree=git('mktree','-z',input=b''.join(header+b'\t'+name+b'\0' for name,header in sorted(rows.items()))).decode().strip();parts=P.split('/')
 for index in range(len(parts)-1,-1,-1):
  parent='/'.join(parts[:index]);rows=entries(actor+':'+parent if parent else actor);rows[parts[index].encode()]=b'040000 tree '+tree.encode();tree=git('mktree','-z',input=b''.join(header+b'\t'+name+b'\0' for name,header in sorted(rows.items()))).decode().strip()
 data=git('commit-tree',tree,'-p',actor,'-p','cf1ea5a4cc20a41b497a2813cae7ccbe72f6acdc',input=b'Preserve exact original science07 local equation, energy and internal refusal evidence and prior source actors\n').decode().strip()
 for n,b in additions.items():assert git('cat-file','blob',data+':'+P+'/'+n)==b
 git('update-ref','refs/heads/codex/nomacro-science07-data01',data,'0'*40);proof['data_commit']=data
 (E/'SCIENCE07_GIT_CUSTODY_V1.json').write_text(json.dumps(proof,indent=2)+'\n',encoding='utf8');print(json.dumps(proof))
if __name__=='__main__':main()
