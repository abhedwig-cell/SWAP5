"""Checked E21 observer/control extension to actual instantaneous interception."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='8bbe16b51e120527b56809f884e9ebe76083215b';H=lambda b:hashlib.sha256(b).hexdigest()
def render():
 original=subprocess.check_output(['git','cat-file','blob',BASE+':tests/nomacro_energy21/native.py'],cwd=ROOT).decode();text=original;changes=[]
 def replace(old,new,count=1):
  nonlocal text
  assert text.count(old)==count,(old,text.count(old),count);text=text.replace(old,new);changes.append(dict(old=old,new=new,count=count))
 for old,new in [('energy21','energy22'),('Energy21','Energy22'),('ENERGY21','ENERGY22'),('ORIGINAL21','ORIGINAL22')]:
  if text.count(old):replace(old,new,text.count(old))
 replace('count=0;active=0','count=0;active=0;wet_active=0;tiny_wet=0;large_wet=0')
 replace('len(scalars)==12','len(scalars)==20')
 replace("assert 0<=int(h[5])<=2 and scalars[1:7]==[0.]*6",'''assert (1<=int(h[5])<=2 if emerged else 0<=int(h[5])<=2) and scalars[4:7]==[0.]*3
            assert 0<=scalars[3]<=1 and scalars[1]==scalars[2]>=0
            gross,irrig,net,nird,bulk=map(ex,scalars[12:17]);inter=ex(scalars[1]);step=ex(dt)
            water=(gross+irrig-net-nird-inter)*step
            assert abs(water)<=min(D('1e-10'),128*ex(2**-52)*(gross+irrig+net+nird+inter)*step)
            wet=list(map(float,next(rows).split()));assert len(wet)==6
            I,Iv,Train,im,irain,ivapor=map(ex,wet)
            assert float(I)==scalars[1]*dt and I==Iv and im==0
            if emerged:assert Train==bulk
            else:assert I==Iv==0
            assert v[4]==(scalars[14]+scalars[15]+scalars[17])*dt
            assert v[6]==scalars[19]*dt and v[7]==scalars[18]
            wet_active+=I>0;tiny_wet+=I>0 and scalars[1]<1e-6;large_wet+=I>0 and scalars[1]>=1e-6''')
 replace('leaf=Ql+Hl*(Ta-Tl)+root-E*(latent+cv*Tl)','leaf=Ql+Hl*(Ta-Tl)+root+cl*I*Train-(E+Iv)*(latent+cv*Tl)\n            assert abs(irain-cl*I*Train)<=128*ex(2**-52)*max(D(1),abs(irain))\n            assert abs(ivapor-Iv*(latent+cv*Tl))<=128*ex(2**-52)*max(D(1),abs(ivapor))')
 replace('Es*(latent+cv*Ts)+E*(latent+cv*Tl)+cl*O*Ts','Es*(latent+cv*Ts)+(E+Iv)*(latent+cv*Tl)+cl*O*Ts-cl*I*Train')
 replace("assert next(rows,None) is None and count and active","assert next(rows,None) is None and count and active and wet_active")
 replace('actual_positive_root_frames=active,','actual_positive_root_frames=active,actual_wet_frames=wet_active,actual_below_original_small_frames=tiny_wet,actual_at_or_above_original_small_frames=large_wet,')
 replace("('TEND','2002-05-03')","('TEND','2002-05-04')")
 replace("row[1] in ('01','02')","row[1] in ('01','02','03')")
 replace("['18000.0','10.0','22.0','1.4','2.0','0.000','2.0','0.000']","['18000.0','10.0','22.0','1.4','2.0',{'01':'0.000','02':'0.000001','03':'0.200'}[row[1]],'2.0','0.000']")
 replace('assert changed==2','assert changed==3')
 replace('ENERGY22_DRY_SIMPLE_CROP_V1','ENERGY22_INSTANTANEOUS_WET_SIMPLE_CROP_V1')
 replace('New explicit warm dry May simple-crop emergence coupling control','New explicit warm May simple-crop emergence then actual tiny/moderate wet interception control')
 replace('TSTART May1/TEND May3','TSTART May1/TEND May4')
 replace('only May1/2 meteorology warm dry','only May1/2/3 meteorology controlled warm; May1 dry, May2 daily rainfall0.000001mm, May3 daily rainfall0.200mm; original Braden law and coefficient retained')
 replace("output/'cold',2,restart=first","output/'cold',3,restart=first")
 replace("accepted-column-1-day-2.zip","accepted-column-1-day-3.zip",2)
 replace("list(map(float,next(rows).split())))","list(map(float,next(rows).split())),list(map(float,next(rows).split())))")
 replace('unique_new_primary_days=2,cold_continuation_days=1','unique_new_primary_days=3,cold_continuation_days=2')
 replace("output/'full',2)","output/'full',3)")
 replace("ACTUAL_ORIGINAL_DRY_SIMPLE_CROP_ALL_STEP_COMPLETE_EXTERNAL_AND_FULL_NATIVE_COLD_LOCAL_PASS","ACTUAL_ORIGINAL_INSTANTANEOUS_INTERCEPTION_ALL_STEP_COMPLETE_EXTERNAL_AND_FULL_NATIVE_COLD_LOCAL_PASS")
 replace("if __name__=='__main__':",'''def run_reused(output,prepared,opt):
    # Actual retained input/provider/parent identities; no original model replay.
    output.mkdir(exist_ok=False)
    shutil.copytree(prepared/'case',output/'case');shutil.copyfile(prepared/'energy22.dat',output/'energy22.dat')
    (output/'REUSED_PREPARATION.json').write_text(json.dumps(dict(path=str(prepared),input_roles_sha256=H((prepared/'INPUT_ROLES.json').read_bytes()),parent_BUILD_sha256=H((prepared/'parent/BUILD.json').read_bytes()),original_failure_role='Initial un-emerged SWINTER0 domain refusal; zero accepted frames',provider_recompiles=0),indent=2)+'\\n')
    model.build(prepared/'parent',prepared/'provider/build',output/'energy',opt,output/'case',output/'energy22.dat')
    model.run(output/'energy',output/'case',output/'energy22.dat',output/'full',3)
    return finish(output)

if __name__=='__main__':''')
 reverse=text
 for q in reversed(changes):reverse=reverse.replace(q['new'],q['old'])
 assert reverse==original
 return text.encode(),dict(base=BASE,original_sha256=H(original.encode()),generated_sha256=H(text.encode()),complete_inverse=True,changes=changes)
if __name__=='__main__':
 body,record=render();(Path(__file__).with_name('native.py')).write_bytes(body);(ROOT/'integration/nomacro-energy22/NATIVE_OBSERVER_INVERSE_V1.json').write_text(json.dumps(record,indent=2)+'\n')
