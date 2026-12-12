"""Actual compiled RIA12 immutable-domain controls; zero model days."""
from pathlib import Path
import argparse,hashlib,json,struct,subprocess,sys,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_scheduled_subsurface')]
from explicit_bottom9_runtime import m
SHA=lambda b:hashlib.sha256(b).hexdigest()


def controls(profile,reference,out):
  head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
  q=json.loads((profile/'RESULT.json').read_text())
  assert q['status']=='ACTUAL_IMPLICIT_RIA12_PHYSICAL_NATIVE_COLD_PASS_NOT_ADMITTED'
  project=m.e.load(q['input_root'],original_output=True,time_step_policy=q['time_step_policy'],water_polish_policy=q['water_polish_policy']);build=Path(q['build_root']);meta,inputs=m.validate_bundle(build,reference,project)
  source=profile/'trajectory/accepted-column-1-day-15.zip';original_digest=SHA(source.read_bytes())
  with zipfile.ZipFile(source) as z:raw=z.read('macro.bin')
  from experimental_project import switches
  from implicit_ria12_noheat_state import POLICY
  item=q['selected'];assert item['policy']==POLICY and item['heat']==0 and item['snow']==0
  actual=switches((Path(q['input_root'])/'swap.swp').read_text(encoding='cp1252'))
  # Original SWHEA0 never reads the SWCALT input token; module default stays0.
  original_base=(Path(reference)/'build/swap-src/SWAP/swap_base.f90').read_bytes()
  original_text=original_base.decode('cp1252').replace('\r\n','\n')
  assert 'integer, save :: swcalt     = 0' in original_text
  assert "if (swhea == 1) call rdsinr ('swcalt', 1, 2, swcalt)" in original_text
  assert actual['SWHEA']==0
  header=struct.pack('<14i',1,project.nodes,2,int(project.solute),item['bottom'],item['drainage'],0,0,0,16,1,item['mean'],12,12)
  assert raw.endswith(header*2) and raw.count(header*2)==1
  flags=len(raw)-len(header)*2;parameters=flags-704;mirror=parameters+352
  assert parameters>8 and raw[parameters:mirror]==raw[mirror:flags]
  attacks=[('foreign-magic',b'S5BAD999'+raw[8:]),('truncated',raw[:-1]),('trailing',raw+b'x')]
  for index in range(14):
   value=bytearray(raw)
   for start in [flags,flags+56]:struct.pack_into('<i',value,start+4*index,struct.unpack_from('<i',raw,start+4*index)[0]+1)
   attacks.append(('paired-domain-'+str(index),bytes(value)))
  for label,pair,payload in [('paired-parameter-bit',True,bytes([raw[parameters]^1])+raw[parameters+1:parameters+16]),('paired-parameter-nan',True,(0x7fff<<112|1).to_bytes(16,'little')),('parameter-witness',False,bytes([raw[parameters]^1])+raw[parameters+1:parameters+16])]:
   value=bytearray(raw)
   for start in [parameters,mirror] if pair else [parameters]:value[start:start+16]=payload
   attacks.append((label,bytes(value)))
  out.mkdir()
  result=dict(status='RUNNING_ACTUAL_RIA12_NATIVE_CONTROLS',actual_source=head,actual_controller_raw_sha256=SHA(Path(__file__).read_bytes()),controller_in_Git_at_execution=True,actual_profile_source=q['actual_source'],actual_binary_producer_source=q['actual_binary_producer_source'],actual_BUILD_sha256=SHA((build/'BUILD.json').read_bytes()),original_checkpoint_sha256=original_digest,original_swap_base_raw_sha256=SHA(original_base),inactive_SWCALT_read=False,original_initialized_SWCALT=0,model_days=0,compiler_executions=0,canonical_admission=False,refusals=[])
  save=lambda:(out/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');save()
  for label,mutant in [('genuine-own-positive',None),*attacks]:
   target=out/label;target.mkdir();origin=target/'origin';receipt=m.h.verify_checkpoint(source,15,meta['binding'],origin)
   if mutant is not None:(origin/'macro.bin').write_bytes(mutant)
   worker=target/'original';m.h.prepare_column(inputs,worker,m.h.ColumnStart('original',15,origin,receipt),True,True,project)
   child=subprocess.run([str(m.h.executable(build,'day_donor')),'./swap.swp'],cwd=worker,input=b'0 0\n',capture_output=True,timeout=20)
   (target/'donor.stdout').write_bytes(child.stdout);(target/'donor.stderr').write_bytes(child.stderr)
   assert b'HYBRID_DAY_RETURN' not in child.stdout
   if mutant is None:
    assert child.returncode in (0,100) and not child.stderr and b'HYBRID_READY' in child.stdout
    result['genuine_own_positive_ready']=True
   else:
    assert child.returncode not in (0,100) and b'ERROR STOP' in child.stderr and b'HYBRID_READY' not in child.stdout,(label,child.returncode)
    result['refusals'].append(dict(attack=label,mutant_sha256=SHA(mutant),returncode=child.returncode,stderr_sha256=SHA(child.stderr)))
   save()
  assert len(result['refusals'])==20 and SHA(source.read_bytes())==original_digest
  result['status']='ACTUAL_RIA12_NATIVE_OWN_POSITIVE_AND20_REFUSALS_PASS_ZERO_MODEL_DAYS';save();return result


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ['profile','reference-work','output']:p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();print(controls(a.profile,a.reference_work,a.output)['status'],flush=True)
