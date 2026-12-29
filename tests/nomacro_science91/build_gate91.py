"""Bounded before/after thermal checkpoint domain probe; no physical model steps."""
import argparse,gzip,json,os,shutil,struct,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
BASE='e5919a774119dd69ed7ac1f78cfecb78cc01d468'
GATE='app/hybrid_water/original_output_thermal_domain.f90'
PIN=dict(data='036c8edbc5811d60e6c048d7bf01a1b591497c25',path='integration/nomacro-science91/RAW/SCIENCE91_LOCAL_ORIGINAL_THERMAL_COMPONENT_BOUNDARY_DIAGNOSTIC_V1.zip',bytes=229904,sha256='00b23e40e8b1fc7d3a0efa8f0669f8cc7478c679d208a45ceca41cc5c77c1774')
def build(out,opt):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain') and out.is_dir() and not any(out.iterdir())
 old=git('show',BASE+':'+GATE);new=git('show','HEAD:'+GATE);assert old.count(b'numnod<1.or.')==1 and new==old.replace(b'numnod<1.or.',b'numnod<2.or.',1)
 ar=RetainedArchive(PIN);common={n:ar.read('local-O0/'+n) for n in ['arrays_selected.f90','variables.f90','declarations.f90']}
 units={**common,'driver91.f90':git('show','HEAD:tests/nomacro_science91/checkpoint_gate91.f90'),'baseline_gate91.f90':old,'current_gate91.f90':new}
 for name,b in units.items():(out/name).write_bytes(b)
 fc=Path(shutil.which('gfortran'));flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];version=subprocess.run([str(fc),'--version'],capture_output=True,check=True)
 report=dict(actual_source=actor,baseline_source=BASE,optimization=opt,compiler=str(fc),compiler_sha256=H(fc.read_bytes()),compiler_version=version.stdout.decode(),flags=flags,source_units={n:dict(bytes=len(b),sha256=H(b)) for n,b in units.items()},retained_declaration_source=PIN,all_context_units_fresh_current_compiler=True,historical_compiler_objects_reused=False,actual_compiles=0,actual_links=0,actual_gate_programs=0,original_thermal_steps=0,original_water_crop_steps=0,original_project_periods=0,excluded_pair_actual_selections=0)
 (out/'PROSPECTIVE_GATE_BUILD91.json').write_text(json.dumps(report,indent=2)+'\n')
 def compile(name):
  q=subprocess.run([str(fc),*flags,'-c',name],cwd=out,capture_output=True);(out/(name+'.compile.stdout')).write_bytes(q.stdout);(out/(name+'.compile.stderr')).write_bytes(q.stderr);assert q.returncode==0,(name,q.stderr.decode(errors='replace'));report['actual_compiles']+=1
 for n in ['arrays_selected.f90','variables.f90','declarations.f90','baseline_gate91.f90','driver91.f90']:compile(n)
 baseline_mod=(out/'hybrid_output_thermal_domain.mod').read_bytes();(out/'BASELINE_PUBLIC_INTERFACE.mod.gz').write_bytes(baseline_mod);compile('current_gate91.f90');current_mod=(out/'hybrid_output_thermal_domain.mod').read_bytes()
 baseline_text=gzip.decompress(baseline_mod);current_text=gzip.decompress(current_mod)
 assert baseline_text.splitlines()[0].endswith(b'created from baseline_gate91.f90') and current_text.splitlines()[0].endswith(b'created from current_gate91.f90')
 assert baseline_text.count(b'baseline_gate91.f90')==1 and baseline_text.replace(b'baseline_gate91.f90',b'current_gate91.f90',1)==current_text,'Public checkpoint interface changed beyond actual source filename'
 report['fresh_public_mod_interface_exact_after_only_actual_source_filename']=True;report['public_mod_raw_bytes_exact']=baseline_mod==current_mod;report['public_mod_sha256']={'baseline':H(baseline_mod),'current':H(current_mod)}
 exes={}
 for phase in ['baseline','current']:
  exe=out/(phase+('91.exe' if os.name=='nt' else '91'));cmd=[str(fc),*flags,'arrays_selected.o','variables.o','declarations.o','driver91.o',phase+'_gate91.o','-o',str(exe)]
  q=subprocess.run(cmd,cwd=out,capture_output=True);(out/(phase+'.link.stdout')).write_bytes(q.stdout);(out/(phase+'.link.stderr')).write_bytes(q.stderr);assert q.returncode==0,q.stderr.decode(errors='replace');report['actual_links']+=1;exes[phase]=exe
 rows=[];endian='<' if sys.byteorder=='little' else '>'
 for phase in ['baseline','current']:
  for n in [1,2]:
   for mode in ['write','read']:
    label=f'{phase}-N{n}-{mode}';path=out/(f'{phase}-N{n}.bin' if mode=='write' else f'baseline-N{n}.bin')
    before=path.read_bytes() if path.exists() else None
    q=subprocess.run([str(exes[phase]),str(n),mode,str(path)],cwd=out,capture_output=True,timeout=60);report['actual_gate_programs']+=1
    (out/(label+'.stdout')).write_bytes(q.stdout);(out/(label+'.stderr')).write_bytes(q.stderr)
    refused=phase=='current' and n==1
    if refused:assert q.returncode!=0 and b'Invalid original thermal output domain' in q.stderr and b'ACTUAL91_THERMAL_DOMAIN_GATE_RETURNED' not in q.stdout
    else:assert q.returncode==0 and b'ACTUAL91_THERMAL_DOMAIN_GATE_RETURNED' in q.stdout and not q.stderr
    if mode=='read':assert path.read_bytes()==before
    elif refused:assert not path.read_bytes(),'Refused checkpoint published payload'
    else:
     body=path.read_bytes();assert len(body)==88;words=struct.unpack(endian+'22i',body);expected=[1,n,0,0,0,1,0,0,1,2];assert list(words)==[80,*expected,*expected,80]
    rows.append(dict(label=label,N=n,phase=phase,operation=mode,returncode=q.returncode,refused=refused,stdout_sha256=H(q.stdout),stderr_sha256=H(q.stderr),actual_path=path.name))
 assert (out/'current-N2.bin').read_bytes()==(out/'baseline-N2.bin').read_bytes()
 report.update(status='BOUNDED91_THERMAL_CHECKPOINT_MINIMUM_ALIGNED_WITH_EXISTING_DOMAIN',rows=rows,baseline_successful_gate_calls=4,current_N1_early_refusals=2,current_N2_successful_gate_calls=2,current_N2_full_payload_exact_baseline=True,gate_payloads={p.name:dict(bytes=p.stat().st_size,sha256=H(p.read_bytes())) for p in out.glob('*.bin')},whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',B1_patch_selected=False,production_B1_heat_defect_established=False)
 assert report['actual_compiles']==6 and report['actual_links']==2 and report['actual_gate_programs']==8 and actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 (out/'GATE_BUILD91.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ['source_units','rows','compiler_version','gate_payloads']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.output,a.opt)
