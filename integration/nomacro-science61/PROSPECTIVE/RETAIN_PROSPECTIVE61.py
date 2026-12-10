"""Retain original prospective equations, reference refusal and exact recovery roles."""
import hashlib,json,os,subprocess
from pathlib import Path
R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');W=Path(__file__).resolve().parent
def git(*a,body=None,env=None):return subprocess.check_output(['git',*a],cwd=R,input=body,env=env)
code='44eeb87b9c3080344f82eece74d479e4a71d09a4';meta='4fbb67ab986fefae575e744a61038f453ee41bc2'
assert git('rev-parse','HEAD').decode().strip()==meta and not git('status','--porcelain')
changed=git('diff','--name-only',code,meta).decode().splitlines();assert len(changed)==4 and all(p.startswith('integration/nomacro-science60/')for p in changed)
audit=json.loads((W/'PROSPECTIVE_PROFILE_SOURCE_AUDIT_V1.json').read_bytes())
for path,pin in audit['files'].items():
 b=git('show',meta+':'+path);assert b==git('show',code+':'+path)and len(b)==pin['bytes']and hashlib.sha256(b).hexdigest()==pin['sha256']
(W/'PROSPECTIVE_BASELINE_RECONCILIATION_V1.json').write_text(json.dumps(dict(actual_code60_M=code,actual_metadata60_M=meta,only_four_own_metadata_changed=True,all_prospective_physical_sources_literal=True,original_pending_metadata_note_retains_historical_role=True,actual_code60_custody='1d159db925ebca5d2ea4cdc73f29fd70458d5531',no_closed_source_owner_at_metadata_HEAD=True,root_task_active=True),indent=2))
ref='refs/heads/codex/nomacro-science61-prospective-contract';assert subprocess.run(['git','show-ref','--verify','--quiet',ref],cwd=R).returncode==1
env={**os.environ,'GIT_INDEX_FILE':str(W/'prospective61.index')};git('read-tree','--empty',env=env);files={}
for p in sorted(W.iterdir()):
 if not p.is_file()or p.suffix=='.index':continue
 body=p.read_bytes();oid=git('hash-object','-w','--stdin',body=body).decode().strip();dest='integration/nomacro-science61/PROSPECTIVE/'+p.name;git('update-index','--add','--cacheinfo','100644,'+oid+','+dest,env=env);files[dest]=dict(bytes=len(body),sha256=hashlib.sha256(body).hexdigest(),blob=oid)
manifest=dict(role='Prospective variable-length profile source audit, explicit complete equations and pure mathematical feasibility only. Original exact-reference refusal retained; correct qualified60 pure observer control gives zero difference without rerunning the three profile roots. No Fortran61 producer or profile/field evidence.',actual_baseline=meta,files=files,implemented=False,qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
body=json.dumps(manifest,indent=2).encode();oid=git('hash-object','-w','--stdin',body=body).decode().strip();git('update-index','--add','--cacheinfo','100644,'+oid+',integration/nomacro-science61/PROSPECTIVE/MANIFEST.json',env=env);tree=git('write-tree',env=env).decode().strip();commit=git('commit-tree',tree,'-p',meta,'-p','6384709873e7a88d8b241b1485a8e40b6ee86c62','-p','458cf4501f6445ceb92053b3d31d551e324fde6a',body=b'Retain prospective variable-length thermal profile contract and original mathematical control roles\n').decode().strip();git('update-ref',ref,commit,'0'*40)
for dest,row in files.items():
 b=git('show',commit+':'+dest);assert len(b)==row['bytes']and hashlib.sha256(b).hexdigest()==row['sha256']and git('rev-parse',commit+':'+dest).decode().strip()==row['blob']
git('push','origin',ref+':'+ref);assert git('ls-remote','origin',ref).decode().split()[0]==commit
receipt=dict(data=commit,ref=ref,manifest='integration/nomacro-science61/PROSPECTIVE/MANIFEST.json',files=len(files),all_actual_Git_bytes_read_back=True,implemented=False,qualified=False,whole_SWAP_energy_qualified=False);(W/'PROSPECTIVE_CUSTODY_V1.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt,indent=2))
