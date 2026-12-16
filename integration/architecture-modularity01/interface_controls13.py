"""Execute real all-or-none prepared project-source refusal contracts."""
import argparse,hashlib,json,os,subprocess,sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'app/hybrid_water'))
from macro_season13 import verify_bundle
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
SOURCE='''program source_interface13
 use,intrinsic::iso_fortran_env,only:int64
 use mod_fmr_project_sources
 use mod_fmr_macropore_v5_input_mapping
 use mod_fmr_production_application_bootstrap,only:fmr_production_application_config_t
 implicit none
 type(fmr_project_sources_t)::sources
 type(mapped_v5_water_input_t)::material
 type(fmr_production_application_config_t)::config,prepared
 integer::s
 call sources%initialize('/nonexistent-no-source-read13',1_int64,config,s,prepared_config=prepared)
 if(s==0.or.sources%last_day()/=0)error stop 'partial config accepted'
 call sources%initialize('/nonexistent-no-source-read13',1_int64,config,s,prepared_material=material)
 if(s==0.or.sources%last_day()/=0)error stop 'partial material accepted'
 call sources%initialize('/nonexistent-no-source-read13',1_int64,config,s,prepared,material)
 if(s==0.or.sources%last_day()/=0)error stop 'unready material accepted'
 material%ready=.true.;material%material_id=1_int64
 call sources%initialize('/nonexistent-no-source-read13',1_int64,config,s,prepared,material)
 if(s==0.or.sources%last_day()/=0)error stop 'unallocated configuration accepted'
 print *,'ACTUAL_OPTIONAL_SOURCE_INTERFACE_FOUR_REFUSALS_PASS'
end program
'''
def main():
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir();meta,_=verify_bundle(a.bundle);b=meta['build'];fc=b['compiler'];out=a.output;source=out/'source_interface13.f90';source.write_text(SOURCE);events=[];flags=[x for x in b['flags']if not x.startswith(('-I','-J'))]+['-I'+str(out),'-J'+str(out)]+['-I'+str(folder)for folder in dict.fromkeys(Path(x['object']).parent for x in reversed(b['compile']))];objects=[]
 for row in b['compile']:
  assert H(R/row['source'])==row['source_sha256'];assert H(row['object'])==row['object_sha256']
  if row['source']!='app/hybrid_water/macro_season13.f90':objects.append(row['object'])
 def run(label,argv):
  start=time.monotonic();q=subprocess.run(list(map(str,argv)),cwd=out,capture_output=True,timeout=20,env={**os.environ,'PATH':str(Path(fc).parent)+os.pathsep+os.environ.get('PATH','')});seconds=time.monotonic()-start;(out/(label+'.stdout')).write_bytes(q.stdout);(out/(label+'.stderr')).write_bytes(q.stderr);events.append(dict(label=label,argv=list(map(str,argv)),seconds=seconds,limit_seconds=20,returncode=q.returncode));assert q.returncode==0 and seconds<=20,q.stderr;return q.stdout
 run('compile',[fc,*flags,'-c',source,'-o',out/'main.o']);objects.append(out/'main.o');exe=out/'source_interface13.exe';rsp=out/'link.rsp';rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"'for x in [*flags,*objects,'-o',exe]));run('link',[fc,'@'+str(rsp)]);stdout=run('actual-four-refusals',[exe]);assert b'ACTUAL_OPTIONAL_SOURCE_INTERFACE_FOUR_REFUSALS_PASS'in stdout
 (out/'REPORT13.json').write_text(json.dumps(dict(status='ACTUAL_OPTIONAL_SOURCE_INTERFACE_FOUR_REFUSALS_PASS',events=events,source_sha256=H(source),executable_sha256=H(exe),solver_calls=0),indent=2)+'\n');print('ACTUAL_OPTIONAL_SOURCE_INTERFACE_FOUR_REFUSALS_PASS')
if __name__=='__main__':main()
