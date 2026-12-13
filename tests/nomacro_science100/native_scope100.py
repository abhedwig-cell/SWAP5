"""Only new original input profiles; all admitted source/evidence/defaults remain literal."""
import json,os,subprocess
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
R=Path(__file__).resolve().parents[2];BASE='8acaedad2ddcb977d4b7ed7cd05769e586700c14';SELECT='tests/nomacro_science100/SELECT_NATIVE100.json'
def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def scope():
 actor=git('rev-parse','HEAD').decode().strip();s=json.loads((R/SELECT).read_bytes());assert s['baseline']==BASE and not git('status','--porcelain') and not git('for-each-ref','--format=%(refname)','refs/replace')
 needed=[BASE,s['qualified_parent'],s['local100_custody']['data'],s['original95_custody']['data'],s['native99_custody']['data'],'20ceb67b57c3a37603d55e86490bfce40c3b9fd2','56d633c3fbaf78b7ca2c353476cf0fdb9558a465','b0ce091d622d0f7ff5d0538d99ee9122ef852e5d','5a438b8fc9102cde40ec6f8ebc590ce533649d4a']
 if os.environ.get('GITHUB_ACTIONS')=='true':
  missing=[x for x in needed if subprocess.run(['git','cat-file','-e',x+'^{commit}'],cwd=R,capture_output=True,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'}).returncode]
  if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=R,check=True)
 assert git('show','-s','--format=%P',actor).decode().split()==[s['qualified_parent']] and git('diff','--name-only',s['qualified_parent'],actor).decode().splitlines()==[SELECT]
 current,before=tree(actor),tree(BASE)
 for path,entry in before.items():assert current.get(path)==entry,('Changed admitted source/input/evidence/closed owner',path)
 assert set(current)-set(before)==set(s['source_sha256'])|{SELECT}
 for path,body in blobs(actor,sorted(s['source_sha256'])).items():assert H(body)==s['source_sha256'][path]
 a=RetainedArchive(s['local100_custody']);assert a.manifest['physical_controls_refused']==156 and a.manifest['program_reuse_descriptor_controls_refused']==10 and a.manifest['actual_model_processes']==12 and a.manifest['new_compiles']==a.manifest['new_links']==0 and a.manifest['original99_case1_reexecutions']==0
 assert s['new_native_compiles_per_context']==s['new_native_links_per_context']==0 and s['new_native_model_processes_per_context']==6 and s['whole_SWAP_energy_qualified'] is False and s['excluded_pair_actual_selections']==0
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');return actor,s
