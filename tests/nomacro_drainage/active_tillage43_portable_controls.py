"""Portable zero-day reader controls and fresh public endpoints on genuine archive origins."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,os,subprocess,sys
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
import user_prepare
DATA='149048c8581b1dac875e421a31e610836a44b73b'

def main():
 p=argparse.ArgumentParser();p.add_argument('--optimization',choices=('O0','O2'),required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir();temp=Path(os.environ['RUNNER_TEMP']);observed=temp/'observed-tillage43';observed.mkdir();provider=temp/'current-original-provider'
 # A fresh original source-only provider owns its actual current toolchain.
 # No old PREPARED or BUILD identity is overwritten or adopted.
 user_prepare.prepare(provider)
 source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();(a.output/'actual-source.txt').write_text(source+'\n')
 (a.output/'source').mkdir();subprocess.run(['git','archive','--format=zip','-o',str(a.output/'source/actual-control-source.zip'),'HEAD','app','src','tools','tests/nomacro_drainage','tests/nomacro_scheduled_subsurface','.github/workflows/nomacro-active-tillage43-controls.yml'],cwd=R,check=True)
 (a.output/'actual-PREPARED.json').write_bytes((provider/'PREPARED.json').read_bytes());(a.output/'actual-provider-compile.log').write_bytes((provider/'compile.log').read_bytes())
 with ExitStack() as stack:
  stem='TILLAGE43_UBUNTU_'+a.optimization+('_RECOVERY_ORIGINAL_V1' if a.optimization=='O0' else '_FIRST_ORIGINAL_V1');store=Archive(GitArchiveSource(R,DATA),stem,stack)
  for name in sorted(store.names):
   if name.startswith(('inputs/','builds/','observations/')):
    path=observed/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(store.get(name))
  batch=json.loads(store.get('observations/BATCH.json'))
  (a.output/'actual-original-artifact.json').write_text(json.dumps(dict(stem=stem,sha256=store.record['sha256'],actual_data=DATA,original_source_BUILD_or_path_fields_rewritten=False),indent=2)+'\n')
 script=R/'tests/nomacro_drainage/active_tillage43_portable_deep_reader.py'
 subprocess.run([sys.executable,'-B',str(script),'--optimization',a.optimization,'--observed',str(observed),'--reference-work',str(provider),'--output',str(a.output/'controls')],cwd=R,check=True)

if __name__=='__main__':main()
