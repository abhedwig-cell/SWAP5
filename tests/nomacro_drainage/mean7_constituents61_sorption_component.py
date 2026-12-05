"""Real original CDE call with genuine original/corrected and failed controls."""
from pathlib import Path
import argparse,hashlib,json,math,os,re,shutil,subprocess,sys,time
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'app/hybrid_water'))
import mean7_constituents61_sorption_polish as owner
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for key in ['provider','inputs','parent-solute','build','output']:p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--fresh-source-provider',action='store_true');a=p.parse_args()
 git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 raw=(a.provider/'PREPARED.json').read_bytes();prep=json.loads(raw)
 if a.fresh_source_provider:
  import user_prepare
  assert user_prepare.validate(a.provider)==prep and prep['original_model_executions']==0 and prep['active_macro_executions']==0
 else:assert H(raw)=='a2f529bc5d69c9e15bdda4c7aeb643a48685b50e10c2c1fce9eb639faf8a2da5'
 for name,digest in prep['provider_files'].items():assert H((a.provider/name).read_bytes())==digest
 compiler=Path(shutil.which('gfortran'));assert H(compiler.read_bytes())==prep['toolchain']['gfortran']['sha256']
 assert a.build.is_dir() and not list(a.build.iterdir()) and not a.output.exists();a.output.mkdir()
 original=a.parent_solute.read_bytes().decode('cp1252').replace('\r\n','\n');assert H(original.encode('cp1252'))==owner.PARENT_LF_SHA256
 corrected=owner.source(original);assert owner.parent(corrected)==original
 limit=corrected.replace('mean7inverse61_iterations>256','mean7inverse61_iterations>0');assert limit!=corrected and limit.replace('mean7inverse61_iterations>0','mean7inverse61_iterations>256')==corrected
 anchor='                        cml(i) = cmsy(i)/(theta(i)+dummy)\n';assert corrected.count(anchor)==1
 negative=corrected.replace(anchor,anchor+'                        cml(i)=-1d0\n',1)
 variants=[('original-relative-stop',original,None),('corrected-stock-stop',corrected,None),('exhaustion-negative',limit,'Mean7 constituent61 CDE stock inverse exhausted'),('negative-concentration-control',negative,'Mean7 constituent61 nonfinite/negative CDE inverse')]
 inputs={p.relative_to(a.inputs).as_posix():p.read_bytes() for p in a.inputs.rglob('*') if p.is_file()}
 text=inputs['swap.swp'].decode('cp1252')
 original_input_inventory={k:H(v) for k,v in inputs.items()}
 # This zero-day component links the original SDK, which does not know the
 # later S_CONC output extension. Only its unused output list is normalized.
 text,count=re.subn(r"(?mi)^([ \t]*INLIST_CSV[ \t]*=[ \t]*)'[^']*'",r"\1'WATBAL'",text)
 assert count==1
 inputs['swap.swp']=text.encode('cp1252')
 def scalar(key):
  found=re.findall(r'(?mi)^\s*'+key+r'\s*=\s*([^!\r\n]+)',text);assert len(found)==1;values=found[0].split();assert len(values)==1;return float(values[0])
 assert scalar('SWSP')==1 and scalar('FREXP')==0.9
 cref,exponent=scalar('CREF'),scalar('FREXP')
 from mean7_table60 import grid
 layers,_=grid(text);assert len(layers)==34
 found=re.findall(r'(?mi)^\s*KF\s*=\s*([^!\r\n]+)',text);assert len(found)==1
 kf=list(map(float,found[0].split()));assert len(kf)==2 and all(v>0 for v in kf)
 q=dict(status='RUNNING_REAL_ORIGINAL_MEAN7_CDE_SORPTION_PROCESS_CONTRACT_NOT_ADMITTED',actual_controller_source=head,optimization=a.optimization,original_provider_sha256=H(raw),original_complete_solute_LF_sha256=H(original.encode('cp1252')),corrected_complete_solute_LF_sha256=H(corrected.encode('cp1252')),actual_driver_sha256=H((R/'tests/nomacro_drainage/mean7_constituents61_sorption_driver.f90').read_bytes()),provider_role='MIXED_ORIGINAL_SDK_WITH_ACTUALLY_RECOMPILED_CDE_MODULE_AND_DRIVER_NOT_ALL_O0_OR_O2',input_inventory={k:H(v) for k,v in inputs.items()},commands=[],contexts=[],model_days=0,full_native_model_restart_claimed=False,canonical_admission=False)
 q.update(original_input_inventory=original_input_inventory,component_output_only_adjustment="INLIST_CSV='WATBAL' for original SDK zero-day initialization; all physical parameters and tables unchanged",full_original_output_qualified=False)
 save=lambda:(a.output/'RESULT.json').write_bytes(json.dumps(q,indent=2).encode()+b'\n');save()
 def run(cmd,cwd,label):
  start=time.perf_counter();v=subprocess.run(list(map(str,cmd)),cwd=cwd,capture_output=True,timeout=120)
  (a.output/(label+'.stdout')).write_bytes(v.stdout);(a.output/(label+'.stderr')).write_bytes(v.stderr)
  info=dict(command=list(map(str,cmd)),cwd=str(cwd),returncode=v.returncode,seconds=time.perf_counter()-start,stdout=label+'.stdout',stderr=label+'.stderr',stdout_sha256=H(v.stdout),stderr_sha256=H(v.stderr));return v,info
 flags=['-'+a.optimization,'-fcheck=all','-ffree-line-length-none','-ffp-contract=off','-march=x86-64','-mtune=generic','-I.','-I'+str(a.provider/'build/swap-obj'),'-I'+str(a.provider/'build/ttutil-obj')]
 objects=[p for p in sorted((a.provider/'build/swap-obj').glob('*.o')) if p.name not in ('swap_main.o','solute.o')]
 for name,source,refusal in variants:
  build=a.build/name;build.mkdir();(build/'solute.f90').write_text(source,encoding='cp1252');(build/'driver.f90').write_bytes((R/'tests/nomacro_drainage/mean7_constituents61_sorption_driver.f90').read_bytes())
  for module in ['solute','driver']:
   v,info=run([compiler,*flags,'-c',module+'.f90'],build,name+'-compile-'+module);q['commands'].append(info);save();v.check_returncode()
  exe=build/'mean7-cde61-sorption.exe';v,info=run([compiler,'-fcheck=all','-o',exe,build/'driver.o',build/'solute.o',*objects,a.provider/'build/ttutil-obj/libttutil.a'],build,name+'-link');q['commands'].append(info);save();v.check_returncode()
  work=a.output/name;work.mkdir()
  for filename,body in inputs.items():dest=work/filename;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(body)
  v,info=run([exe],work,name+'-execute');item=dict(role=name,actual_compiled_source_LF_sha256=H(source.encode('cp1252')),actual_executable_sha256=H(exe.read_bytes()),expected_refusal=refusal,actual_source_is_negative_variant=refusal is not None,**info);q['contexts'].append(item);save()
  if refusal is not None:
   assert v.returncode!=0 and refusal.encode() in v.stdout+v.stderr and b'MEAN7_CDE61_REAL_ORIGINAL_PROCESS_COMPLETED' not in v.stdout
   item['expected_genuine_compiled_refusal']=True;save();continue
  assert v.returncode==0 and b'MEAN7_CDE61_REAL_ORIGINAL_PROCESS_COMPLETED' in v.stdout
  before=[];after=[]
  for line in v.stdout.decode('utf8').splitlines():
   fields=line.split()
   if fields and fields[0] in ('MEAN7_CDE61_INVERSE_BEFORE','MEAN7_CDE61_INVERSE_AFTER'):
    row=[int(fields[1]),*map(float,fields[2:])];assert len(row)==7 and all(map(math.isfinite,row));(before if fields[0].endswith('BEFORE') else after).append(row)
  assert len(before)==len(after)==34
  forward=[theta*cml+density*kf[layer-1]*cref*(cml/cref)**exponent for (i,theta,cml,cmsy,dz,density,stock),layer in zip(after,layers)]
  l1=math.fsum(abs(m-cmsy)*row[4] for m,row in zip(forward,after) for cmsy in [row[3]])
  stock=after[0][-1];assert all(row[-1]==stock for row in after)
  conserved=math.fsum(row[3]*row[4] for row in after);assert abs(conserved-stock)<=1e-10
  item.update(actual_before=before,actual_after=after,integrated_absolute_forward_stock_residual_mg_cm2=l1,actual_conserved_stock_mg_cm2=stock)
  if name=='original-relative-stop':assert l1>1e-10
  else:assert l1<=1e-10
  save();print('REAL_MEAN7_CDE61_PROCESS',a.optimization,name,l1,flush=True)
 original_result,corrected_result=q['contexts'][:2]
 assert [r[3] for r in original_result['actual_after']]==[r[3] for r in corrected_result['actual_after']]
 assert original_result['actual_conserved_stock_mg_cm2']==corrected_result['actual_conserved_stock_mg_cm2']
 q.update(status='REAL_ORIGINAL_MEAN7_CDE_SORPTION_PROCESS_OLD_DEFECT_CORRECTED_STOCK_AND_TWO_GENUINE_FAILURE_CONTROLS_PASS',original_CMSY_and_conserved_stock_bit_exact_across_numerical_methods=True,original_relative_stopping_refused_by_independent_mass_law=True,corrected_stock_closure_pass=True,genuine_compiled_failure_controls=2);save()
 assert git('rev-parse','HEAD').decode().strip()==head and not git('status','--porcelain=v1','--untracked-files=all','--ignored');print(q['status'],flush=True)


if __name__=='__main__':main()
