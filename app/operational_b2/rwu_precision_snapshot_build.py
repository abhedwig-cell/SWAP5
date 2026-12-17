"""Prepare one no-query native RWU snapshot observer; never launch a model."""
import argparse,hashlib,json,os,shutil,subprocess
from pathlib import Path

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def once(s,a,b):
 if s.count(a)!=1:raise ValueError((a[:100],s.count(a)))
 return s.replace(a,b,1)

SELECTOR='''integer function rwu_precision_snapshot_role(potential)result(role)
 real(8),intent(in)::potential
 logical,save::loaded=.false.,enabled=.false.,seen(2)=.false.
 character(32)::value
 integer::status
 role=0
 if(.not.loaded)then
  call get_environment_variable('SWAP_RWU_SNAPSHOT_ON',value,status=status)
  enabled=status==0.and.trim(value)=='1';loaded=.true.
 endif
 if(.not.enabled)return
 if(potential==9.9999997610371736d-7.and..not.seen(1))role=1
 if(potential==1.0000000679284587d-6.and..not.seen(2))role=2
 if(role>0)seen(role)=.true.
end function
'''

INPUT='''   snapshot_role=rwu_precision_snapshot_role(Tpot)
   if(snapshot_role>0)then
    write(6,*)'RWU12STATE_INPUT_ROLE_NL_MICRO_OPT',snapshot_role,NL,iMicro,fl_optrtz
    write(6,*)'RWU12STATE_INPUT_TPOT',Tpot
    write(6,*)'RWU12STATE_INPUT_DZ',DZ
    write(6,*)'RWU12STATE_INPUT_H',H
    write(6,*)'RWU12STATE_INPUT_LRV',Lrv
    write(6,*)'RWU12STATE_INPUT_ALPTOT',alptot
    write(6,*)'RWU12STATE_CONTROL',Tol_2,myTolX,TolConv,factor,Ntrial
    write(6,*)'RWU12STATE_FLAGS',swAlpTot,swTypeTred,swDoSatRel,swO2EcT,sw_mxdrought,swHydrLift
    write(6,*)'RWU12STATE_PARAMETERS',RootRadius,RootRadius2,RootXylem,RootCoefA,RootCoefA2, &
     Kroot,Lstem,Lstem_A0,Lstem_A1,PLhalf,CampA,RootEff
    write(6,*)'RWU12STATE_TABLE_SHAPE',shape(M_table),shape(K_table)
    write(6,*)'RWU12STATE_MTABLE_DEFINED431',M_table(1:431,:)
    write(6,*)'RWU12STATE_KTABLE_DEFINED431',K_table(1:431,:)
   endif
'''
OUTPUT='''   if(snapshot_role>0)then
    write(6,*)'RWU12STATE_OUTPUT_ROLE_TPOT',snapshot_role,Tpot
    write(6,*)'RWU12STATE_OUTPUT_UPW',Upw
    write(6,*)'RWU12STATE_OUTPUT_TACT_ALPHA_CHECK',Tact,Tact1,Tact2,Alpha_micro_tot,check
    write(6,*)'RWU12STATE_SELECTED_LAST_FXP',xp,rwu_snapshot_last_arg,fxp
    write(6,*)'RWU12STATE_BRACKET',xp1,fxp1,xp2,fxp2,k,Neq1,xTpot
    write(6,*)'RWU12STATE_WORK_X',X(1:Neq1)
    write(6,*)'RWU12STATE_WORK_PAV',Pav(1:Neq1)
    write(6,*)'RWU12STATE_WORK_Q',Q(1:Neq1)
    write(6,*)'RWU12STATE_WORK_JLAYER',jLayer(1:Neq1)
   endif
'''

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--donor',required=True,type=Path);ap.add_argument('--out',required=True,type=Path)
 a=ap.parse_args();donor=a.donor.resolve();out=a.out.resolve();assert not any(out.iterdir())
 ready=json.loads((donor/'BUILD_READY.json').read_text());base=donor.parent/'operational-b2-warm-double-scalar-budget-O2'
 b=json.loads((base/'BUILD_OPERATIONAL.json').read_text());assert ready['source_ref']==b['source_ref']
 assert sha(ready['exe'])==ready['exe_sha256']
 for folder in ['gnu','ttutil','operational_sources','b2_sources']:
  shutil.copytree(donor/folder,out/folder,ignore=shutil.ignore_patterns('*.exe'))
 source=out/'gnu/source/RWU_micro.f90';s=source.read_text();before=sha(source)
 s=once(s,'   contains\n','   real(8),save::rwu_snapshot_last_arg=0\n   contains\n')
 start=s.index('subroutine RWU_micro(');end=s.index('end subroutine RWU_micro',start)
 body=s[start:end]
 body=once(body,'integer                                   :: it\n','integer                                   :: it\ninteger::snapshot_role\n')
 body=once(body,'case (Rate)\n','case (Rate)\n'+INPUT)
 body=once(body,'case default\n',OUTPUT+'\ncase default\n')
 s=s[:start]+body+s[end:]
 s=once(s,'if (iMicro == 1) then\n   ! initial guess\n','rwu_snapshot_last_arg=xp\nif (iMicro == 1) then\n   ! initial guess\n')
 s=once(s,'end module mod_RWU_micro\n',SELECTOR+'\nend module mod_RWU_micro\n');source.write_text(s,newline='\n')
 # Exact old statement stream after removing only output observer additions.
 stripped=s.replace('   real(8),save::rwu_snapshot_last_arg=0\n','',1).replace('integer::snapshot_role\n','',1)
 stripped=stripped.replace(INPUT,'',1).replace(OUTPUT+'\n','',1).replace('rwu_snapshot_last_arg=xp\n','',1).replace(SELECTOR+'\n','',1)
 assert stripped==(donor/'gnu/source/RWU_micro.f90').read_text()
 oldcmd=next(c for c in b['commands'] if '-c'in c and Path(c[c.index('-c')+1]).name.lower()=='rwu_micro.f90')
 def relocate(v):return str(v).replace(str(base),str(out)).replace(base.as_posix(),out.as_posix())
 cmd=[relocate(v) for v in oldcmd]
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env['PATH']='C:/msys64/ucrt64/bin;'+env['PATH']
 rsp=out/'link_objects.rsp';rsp.write_text(relocate((base/'link_objects.rsp').read_text()))
 exe=out/'gnu/observer.exe';commands=[cmd,[b['compiler'],'@'+str(rsp),'-o',str(exe)]]
 for command in commands:
  cp=subprocess.run(command,cwd=out/'gnu',env=env,capture_output=True,timeout=300)
  with(out/'compile.log').open('ab') as log:log.write(cp.stdout+cp.stderr)
  if cp.returncode:raise RuntimeError(cp.stderr.decode(errors='replace'))
 changed={'rwu_micro.o','mod_b2_shared_surface_energy.o','mod_operational_b2_ground_closure.o'}
 objects={p.name:sha(p) for p in (out/'gnu').glob('*.o')}
 assert len(objects)==273
 assert all(v==sha(base/'gnu'/n) for n,v in objects.items() if n.lower() not in changed)
 assert sha(out/'gnu/mod_b2_shared_surface_energy.o')==sha(donor/'gnu/mod_b2_shared_surface_energy.o')
 assert sha(out/'gnu/mod_operational_b2_ground_closure.o')==sha(donor/'gnu/mod_operational_b2_ground_closure.o')
 report={'scope':'NO_QUERY_RWU_INPUT_SNAPSHOT_ONLY_NO_MODEL_STARTED','source_ref':b['source_ref'],
  'base_executable_sha256':b['executable_sha256'],'base_build_sha256':sha(base/'BUILD_OPERATIONAL.json'),
  'donor_build_sha256':sha(donor/'BUILD_READY.json'),'exe':str(exe),'exe_sha256':sha(exe),'script_sha256':sha(__file__),
  'rwu_preimage_sha256':before,'rwu_postimage_sha256':sha(source),'observer_strip_statement_exact':True,
  'unchanged_objects':{n:v for n,v in objects.items() if n.lower() not in changed},
  'changed_objects':{n:v for n,v in objects.items() if n.lower() in changed},'commands':commands,
  'required_Tpot':[9.9999997610371736e-7,1.0000000679284587e-6],
  'selector':'one-shot exact Tpot bits + SWAP_RWU_SNAPSHOT_ON=1; no Root/phase/operator queries',
  'compiled_overrides':{n:sha(out/'gnu/source'/n) for n in ['RWU_micro.f90','mod_b2_shared_surface_energy.f90','mod_operational_b2_ground_closure.f90']}}
 (out/'BUILD_READY.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps({'status':'BUILD_READY','exe':str(exe),'sha256':sha(exe)}))
if __name__=='__main__':main()
