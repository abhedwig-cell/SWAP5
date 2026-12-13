"""Exact prospective native99 source actor, with all admitted bytes preserved."""
import json,os,subprocess
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
R=Path(__file__).resolve().parents[2];BASE='bcc635cf4409815e49e9ef4238d5ba824cfa144f';SELECT='tests/nomacro_science99/SELECT_NATIVE99.json'
def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def scope():
 actor=git('rev-parse','HEAD').decode().strip();s=json.loads((R/SELECT).read_bytes());assert s['baseline']==BASE and not git('status','--porcelain') and not git('for-each-ref','--format=%(refname)','refs/replace')
 needed=[BASE,s['qualified_parent'],s['local99_custody']['data'],s['original95_custody']['data'],'20ceb67b57c3a37603d55e86490bfce40c3b9fd2','d6736f9fe89c933bbaa048efa566df0a32f85f25','658499a377f3026ec484f5b26c3540e67084c931']
 if os.environ.get('GITHUB_ACTIONS')=='true':
  missing=[x for x in needed if subprocess.run(['git','cat-file','-e',x+'^{commit}'],cwd=R,capture_output=True,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'}).returncode]
  if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=R,check=True)
 assert git('show','-s','--format=%P',actor).decode().split()==[s['qualified_parent']]
 assert git('diff','--name-only',s['qualified_parent'],actor).decode().splitlines()==[SELECT]
 current,before=tree(actor),tree(BASE)
 for p,entry in before.items():assert current.get(p)==entry,('Changed admitted source/input/evidence/closed owner',p)
 assert set(current)-set(before)==set(s['source_sha256'])|{SELECT}
 for p,body in blobs(actor,sorted(s['source_sha256'])).items():assert H(body)==s['source_sha256'][p]
 for path in ['src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90']:assert git('show',actor+':'+path)==git('show','20ceb67b57c3a37603d55e86490bfce40c3b9fd2:'+path)
 assert git('show',actor+':tests/nomacro_science99/original_warm_callback99.f90')==git('show','d6736f9fe89c933bbaa048efa566df0a32f85f25:tests/nomacro_science99/original_warm_callback99.f90')
 ar=RetainedArchive(s['local99_custody']);assert ar.manifest['physical_controls_refused']==76 and ar.manifest['selected_local_raw_pairs_exact']==258 and ar.manifest['actual_real_E08_water_refusals']==6 and not ar.manifest['whole_SWAP_energy_qualified']
 assert s['actual_compiles_per_context']==220 and s['actual_links_per_context']==2 and s['actual_original_model_processes_per_context']==3 and s['maximum_accepted_callbacks_per_original_process']==512 and s['whole_SWAP_energy_qualified'] is False and s['excluded_pair_actual_selections']==0
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');return actor,s
