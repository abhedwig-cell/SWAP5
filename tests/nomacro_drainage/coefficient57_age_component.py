"""Process57 actual original AGE initialization and coefficient witness controls.

This is an original initialization component, not a full native model restart.
"""
from pathlib import Path
from types import SimpleNamespace
import argparse,hashlib,json,math,os,shutil,struct,subprocess,sys,time
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'app/hybrid_water'))
import external_coefficients55 as owner
H=lambda raw:hashlib.sha256(raw).hexdigest()

def main():
 p=argparse.ArgumentParser();p.add_argument('--provider',type=Path,required=True);p.add_argument('--inputs',type=Path,required=True);p.add_argument('--build',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--fresh-source-provider',action='store_true');p.add_argument('--expected-age',type=int,choices=[0,100],required=True);a=p.parse_args()
 g=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=g('rev-parse','HEAD').decode().strip();assert not g('status','--porcelain=v1','--untracked-files=all','--ignored')
 prepraw=(a.provider/'PREPARED.json').read_bytes();prep=json.loads(prepraw)
 if a.fresh_source_provider:
  import user_prepare
  assert user_prepare.validate(a.provider)==prep and prep['original_model_executions']==0 and prep['active_macro_executions']==0
 else:assert H(prepraw)=='a2f529bc5d69c9e15bdda4c7aeb643a48685b50e10c2c1fce9eb639faf8a2da5'
 for name,digest in prep['provider_files'].items():assert H((a.provider/name).read_bytes())==digest
 compiler=Path(shutil.which('gfortran'));assert H(compiler.read_bytes())==prep['toolchain']['gfortran']['sha256']
 assert a.build.is_dir() and not list(a.build.iterdir());a.output.mkdir()
 inputs={p.relative_to(a.inputs).as_posix():p.read_bytes() for p in a.inputs.rglob('*') if p.is_file()}
 project=SimpleNamespace(input_directory=str(a.inputs),nodes=113,input_inventory=tuple(sorted((name,H(raw)) for name,raw in inputs.items())))
 selected=owner.selection(a.inputs);assert selected['layers']==5 and selected['n_entries']==1000 and selected['selectors']['SWSOLU']==2
 source=owner.native_source(project);(a.build/(owner.MODULE+'.f90')).write_text(source,encoding='ascii')
 original=(a.provider/'build/swap-selected/MOD_MvG_functions.f90').read_bytes();corrected=owner.derivative_source(original);(a.build/'MOD_MvG_functions.f90').write_bytes(corrected)
 template=(R/'tests/nomacro_drainage/coefficient55_original_sampler.f90').read_text()
 template=template.replace('use ieee_arithmetic,only:ieee_is_finite','use ieee_arithmetic,only:ieee_is_finite\nuse '+owner.MODULE+',only:coefficient_capture_inputs,coefficient_checkpoint\nuse variables,only:t1900')
 template=template.replace('paramvg,watcon,moiscap,hconduc,dhconduc','paramvg,watcon,moiscap,hconduc,dhconduc,con_slope,cofgen')
 template=template.replace('use MOD_swap_base,only:swmacro,swtill','use MOD_swap_base,only:swmacro,swtill,swsolu\nuse MOD_solute,only:ageml\nuse variables,only:theta\nuse MOD_grid,only:dz')
 template=template.replace('integer::lay,node,j','integer::lay,node,j,unit,ios\ncharacter(32)::mode\ncharacter::trailing\nreal(8)::delta,left_k,right_k,expected_derivative')
 begin=template.index('do lay=1,numlay')
 template=template[:begin]+'''call get_command_argument(1,mode)
if(swsolu/=2)error stop 'Expected original AGE initialization'
if(.not.all(ieee_is_finite(ageml(1:numnod))).or.any(ageml(1:numnod)/=EXPECTED_AGE))error stop 'Original AGE initialization differs from controlled profile'
write(*,'(a,1x,i0,3(1x,es25.17e3))')'PROCESS57_ORIGINAL_AGE_INITIALIZED',numnod,minval(ageml(1:numnod)),maxval(ageml(1:numnod)),sum(ageml(1:numnod)*theta(1:numnod)*dz(1:numnod))
call coefficient_capture_inputs()
if(mode=='changed-input')con_slope(1,1)=con_slope(1,1)+1d0
if(mode=='changed-scalar')cofgen(1,1)=cofgen(1,1)+1d0
if(mode=='changed-dimension')n_entries=n_entries-1
call coefficient_capture_inputs()
if(mode=='write')then
 open(newunit=unit,file='component-native.bin',access='stream',form='unformatted',status='new',action='write')
 call coefficient_checkpoint(unit,.false.,t1900)
 close(unit)
else
 open(newunit=unit,file='candidate.bin',access='stream',form='unformatted',status='old',action='read')
 call coefficient_checkpoint(unit,.true.,t1900)
 read(unit,iostat=ios)trailing
 if(.not.is_iostat_end(ios))error stop 'Trailing coefficient component bytes'
 close(unit)
end if
do lay=1,numlay
 node=0
 do j=1,numnod
  if(layer(j)==lay)then
   node=j;exit
  end if
 end do
 if(node==0)error stop 'Missing original horizon'
 do j=1,3
  head=-.555d0
  if(j==2)head=-3.17d0
  if(j==3)head=-31.7d0
  w=watcon(node,head);c=moiscap(node,head);k=hconduc(node,head,w,1d0)
  dk=dhconduc(node,head,w,c,1d0);delta=abs(head)*1d-6
  left_k=hconduc(node,head-delta,watcon(node,head-delta),1d0)
  right_k=hconduc(node,head+delta,watcon(node,head+delta),1d0)
  expected_derivative=(right_k-left_k)/(2d0*delta)
  if(.not.all(ieee_is_finite([w,c,k,dk,expected_derivative])))error stop 'Nonfinite coefficient component'
  if(abs(dk-expected_derivative)>1d-7*max(1d0,abs(dk)))error stop 'Corrected coefficient derivative differs from FD'
  write(*,'(a,2(1x,i0),6(1x,es25.17e3))')'COEFFICIENT55_CORRECTED_DERIVATIVE',lay,j,head,w,c,k,dk,expected_derivative
 end do
end do
write(*,'(a)')'PROCESS57_ORIGINAL_AGE_INITIALIZER_AND_INPUT_COMPONENT_PASS'
write(*,'(a)')'NO_DYNAMIC_SWAP_TASK_OR_MODEL_PERIOD_EXECUTED'
end program
'''
 template=template.replace('EXPECTED_AGE',str(a.expected_age)+'d0')
 (a.build/'driver.f90').write_text(template,encoding='ascii')
 q=dict(status='RUNNING_COMPILED_COEFFICIENT_INPUT_COMPONENT',actual_source=head,optimization=a.optimization,original_provider_sha256=H(prepraw),provider_role='MIXED_ORIGINAL_SDK_WITH_ACTUAL_RECOMPILED_COEFFICIENT_MODULE_AND_DRIVER',original_module_sha256=H(original),corrected_module_sha256=H(corrected),native_provider_sha256=H(source.encode('ascii')),input_inventory=dict(project.input_inventory),compiler_sha256=H(compiler.read_bytes()),compiler_and_link_commands=[],contexts=[],model_days=0,expected_controlled_age_days=a.expected_age,actual_original_AGE_initialized=True,full_native_model_restart_claimed=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8')
 def run(cmd,cwd,role):
  started=time.perf_counter();v=subprocess.run(list(map(str,cmd)),cwd=cwd,capture_output=True,timeout=180);index=len(q['compiler_and_link_commands'])+len(q['contexts']);base=role+'-'+str(index)
  (a.output/(base+'.stdout')).write_bytes(v.stdout);(a.output/(base+'.stderr')).write_bytes(v.stderr)
  return v,dict(command=list(map(str,cmd)),cwd=str(cwd),role=role,returncode=v.returncode,seconds=time.perf_counter()-started,stdout=base+'.stdout',stderr=base+'.stderr',stdout_sha256=H(v.stdout),stderr_sha256=H(v.stderr))
 flags=['-'+a.optimization,'-fcheck=all','-ffree-line-length-none','-ffp-contract=off','-march=x86-64','-mtune=generic','-I.','-I'+str(a.provider/'build/swap-obj'),'-I'+str(a.provider/'build/ttutil-obj')]
 save()
 for name in ['MOD_MvG_functions',owner.MODULE,'driver']:
  v,item=run([compiler,*flags,'-c',name+'.f90'],a.build,'compile');q['compiler_and_link_commands'].append(item);save();v.check_returncode()
 objects=[a.build/'MOD_MvG_functions.o' if p.name=='MOD_MvG_functions.o' else p for p in sorted((a.provider/'build/swap-obj').glob('*.o')) if p.name!='swap_main.o'];exe=a.build/'coefficient57-age-native.exe'
 v,item=run([compiler,'-fcheck=all','-o',exe,a.build/'driver.o',a.build/(owner.MODULE+'.o'),*objects,a.provider/'build/ttutil-obj/libttutil.a'],a.build,'link');q['compiler_and_link_commands'].append(item);save();v.check_returncode();q['executable_sha256']=H(exe.read_bytes())
 def context(role,payload=None,mode='read',expected=None):
  work=a.output/role;work.mkdir()
  for name,raw in inputs.items():dest=work/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
  if payload is not None:(work/'candidate.bin').write_bytes(payload)
  v,item=run([exe,mode],work,role)
  item.update(expected_refusal=expected,actual_outcome_matches=False,input_binding=owner.binding(project));q['contexts'].append(item);save()
  if expected is None:assert v.returncode==0 and b'PROCESS57_ORIGINAL_AGE_INITIALIZER_AND_INPUT_COMPONENT_PASS' in v.stdout
  else:assert v.returncode!=0 and expected.encode() in v.stdout+v.stderr
  item['actual_outcome_matches']=True;save();return work
 first=context('positive-write',mode='write');good=(first/'component-native.bin').read_bytes();words=6*selected['n_entries']*selected['layers']+12*project.nodes;assert len(good)==16*words+owner.FOOTER.size
 context('positive-own-read',good)
 mutations=[('wrong-tag',0,b'X','Foreign external coefficient native input binding'),('wrong-domain',8,struct.pack('<i',54),'Foreign external coefficient native input binding'),('wrong-domain-mirror',48,struct.pack('<i',54),'Foreign external coefficient native input binding'),('wrong-binding',88,b'0' if good[88:89]!=b'0' else b'1','Foreign external coefficient native input binding'),('wrong-binding-mirror',152,b'X','Foreign external coefficient native input binding'),('wrong-clock',216,struct.pack('<d',-1.),'Foreign external coefficient native clock'),('nonfinite-clock',216,struct.pack('<d',math.nan),'Foreign external coefficient native clock'),('wrong-clock-mirror',224,struct.pack('<d',-1.),'Foreign external coefficient native clock'),('wrong-size',232,struct.pack('<i',0),'Foreign external coefficient native input binding')]
 for role,offset,replacement,error in mutations:
  offset+=16*words;context(role,good[:offset]+replacement+good[offset+len(replacement):],expected=error)
 altered=bytearray(good);altered[0]^=1;context('changed-array-witness',bytes(altered),expected='Foreign original external coefficient array witness')
 altered[8*words]^=1;context('changed-both-array-witnesses',bytes(altered),expected='Foreign original external coefficient array witness')
 context('truncated',good[:-1],expected='Incomplete external coefficient input witness');context('trailing',good+b'x',expected='Trailing coefficient component bytes')
 for mode,error in [('changed-input','Changed original external coefficient input'),('changed-scalar','Changed external coefficient scalar parameters'),('changed-dimension','Foreign original external coefficient dimensions')]:context(mode,good,mode,expected=error)
 q.update(status='REAL_COMPILED_COEFFICIENT_DERIVATIVE_AND_STATIC_INPUT_WITNESS_COMPONENT_PASS_NOT_FULL_RUNTIME_ADMISSION',positive_components=2,genuine_compiled_refusals=len(q['contexts'])-2,derivative_observations_per_positive=15);save()
 assert g('rev-parse','HEAD').decode().strip()==head and not g('status','--porcelain=v1','--untracked-files=all','--ignored');print(q['status'],a.optimization,q['genuine_compiled_refusals'],flush=True)

if __name__=='__main__':main()
