"""Materialize genuine retained FMQ30 drivers; never execute historical source gates."""
import argparse,hashlib,json,re,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2]
AUTH='48ee2841d783ee023c29391a7ea1e5d7ee0d20e0'
SCAFFOLD='26cc6e0ace986dc40db7635de7192958a1c0b868'
BASE='2478f7a770519604740b775ba6b7552ca31294d7'
H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir()
 path='tests/fmq/run_fmq30_parallel_root_uptake_qualification.sh';raw=subprocess.check_output(['git','show',AUTH+':'+path],cwd=R);shell=raw.decode()
 original=subprocess.check_output(['git','cat-file','blob',SCAFFOLD],cwd=R);(a.output/'v1_regression.f90').write_bytes(original);target=a.output/'root_attack.f90';target.write_bytes(original)
 start='python3 - "$BUILD/root_attack.f90" <<\'PY\'\n';assert shell.count(start)==1;program=shell.split(start,1)[1].split('\nPY\n',1)[0]
 # Literal accepted FMQ30 v2 correction: replace END PROGRAM before PROGRAM.
 first="one('program test_fmq26_parallel_v1_admission','program test_fmq30_parallel_root_uptake','program')"
 second="one('end program test_fmq26_parallel_v1_admission','end program test_fmq30_parallel_root_uptake','end program')"
 assert program.count(first+'\n'+second)==1;program=program.replace(first+'\n'+second,second+'\n'+first,1)
 (a.output/'retained_driver_derivation.py').write_text(program+'\n');argv=sys.argv
 try:sys.argv=['retained_driver_derivation.py',str(target)];exec(compile(program,str(a.output/'retained_driver_derivation.py'),'exec'),{'__name__':'__main__'})
 finally:sys.argv=argv
 common=re.search(r'(?m)^COMMON=\(([^\n]+)\)',shell)[1].split();sources=re.search(r'(?ms)^MODULE_SRC=\(\n(.*?)^\)',shell)[1].split()
 # Existing dependency completion understands the newly extracted module.
 ordered=subprocess.check_output([sys.executable,'-B',str(R/'tests/support/augment_bartholomeus_backend_sources.py'),'--all',*sources],cwd=R,text=True).splitlines()
 baseline={}
 for name in ('mod_fmr_parallel_worker_pool.f90','mod_fmr_parallel_root_uptake_pool.f90'):
  relative='src/runtime/'+name;body=subprocess.check_output(['git','show',BASE+':'+relative],cwd=R);destination=a.output/('baseline-'+name);destination.write_bytes(body);baseline[relative]=dict(path=str(destination),sha256=H(body),ref=BASE)
 j=dict(authority=AUTH,authority_path=path,authority_sha256=H(raw),scaffold_blob=SCAFFOLD,derivation_sha256=H(program.encode()),drivers={n:H((a.output/n).read_bytes())for n in ('v1_regression.f90','root_attack.f90')},baseline_pool_sources=baseline,ordered_sources=ordered,flags=common,environment=dict(OMP_DYNAMIC='FALSE',OMP_THREAD_LIMIT='4',OMP_PROC_BIND='spread',OMP_PLACES='cores'),model_executions=0,compiler_executions=0,scope='Genuine retained real physical drivers, accepted v2 derivation. Baseline pool implementations and changed pools must use one identical coherent dependency closure. No fixed historical HEAD source guard is executed.')
 (a.output/'WORKER15_PREPARED.json').write_text(json.dumps(j,indent=2)+'\n');print('WORKER15_RETAINED_REAL_DRIVERS_PREPARED_NO_COMPILATION')
if __name__=='__main__':main()
