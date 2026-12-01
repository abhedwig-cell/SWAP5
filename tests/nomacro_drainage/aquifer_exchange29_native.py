"""Active-exchange native controls with original TTUTIL input-bit oracle."""
from pathlib import Path
import argparse,hashlib,json,re,struct,subprocess,sys,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water'),str(R/'tests/nomacro_scheduled_subsurface')]
from ria12_temperature_routes_native_controls import controls as ria_controls
from ria12_active_native_layout import layout
from ria12_aquifer_composition_inputs import replace_token
from explicit_bottom9_runtime import m
SHA=lambda b:hashlib.sha256(b).hexdigest()


def controls(profile,reference,oracle,out,day=15,*,aquifer_oracle):
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
 q=json.loads((profile/'RESULT.json').read_bytes());assert q['status']=='ACTUAL_IMPLICIT_RIA12_PHYSICAL_NATIVE_COLD_PASS_NOT_ADMITTED'
 assert q['selected']['kind']=='cde_aquifer';out.mkdir()
 ria=ria_controls(profile,reference,oracle,out/'ria',day)
 project=m.e.load(q['input_root'],original_output=True,time_step_policy=q['time_step_policy'],water_polish_policy=q.get('water_polish_policy',m.h.ALWAYS_WATER_POLISH));build=Path(q['build_root']);meta,inputs=m.validate_bundle(build,reference,project)
 source=profile/('trajectory/accepted-column-1-day-'+str(day)+'.zip');source_sha=SHA(source.read_bytes())
 with zipfile.ZipFile(source) as z:raw=z.read('macro.bin')
 assert raw[:8]==b'S5RAQC01' and raw.count(b'S5AQIN01')==1
 position=raw.index(b'S5AQIN01');assert struct.unpack_from('<4i',raw,position+8)==(1,5,1,5)
 original_input=(Path(q['input_root'])/'swap.swp').read_bytes();keys=['DAQUIF','POROS','KFSAT','DECSAT','CDRAINI'];values=[]
 for key in keys:
  tokens=re.findall(rb'(?mi)^[ \t]*'+key.encode()+rb'[ \t]*=[ \t]*([^\s!]+)',original_input);assert len(tokens)==1;values.append(float(tokens[0].decode().replace('D','e').replace('d','e')))
 from aquifer_exchange29_input_reference import read as original_input_bits
 expected=original_input_bits(Path(q['input_root'])/'swap.swp',aquifer_oracle,out/'original-aquifer-reader')
 assert raw[position+24:position+64]==raw[position+64:position+104]==expected
 ria_layout=layout(raw,q['selected'],project.nodes);assert ria_layout['parameter_offset']==position+104
 domain=struct.pack('<14i',*([1,project.nodes,0,1,1,0,1]*2));assert raw.count(domain)==1;domain_position=raw.index(domain)
 state_position=48+8*(project.nodes+2);state=struct.unpack_from('<6dq',raw,state_position)
 rows=[json.loads(line) for line in (profile/'trajectory/daily.jsonl').read_bytes().splitlines()];row=next(v for v in rows if v['day']==day)
 assert list(state[:6])==row['aquifer_state'][:6] and state[6]==int(row['aquifer_state'][6])
 attacks=[]
 for index,key in enumerate(keys):
  for paired in [False,True]:
   mutant=bytearray(raw)
   for base in [position+24,position+64] if paired else [position+24]:mutant[base+index*8]^=1
   attacks.append(('input-'+str(index)+'-'+str(int(paired)),bytes(mutant),dict(kind='paired-original-input-bit' if paired else 'original-input-witness-bit',key=key)))
 for index in range(7):
  mutant=bytearray(raw)
  for base in [domain_position,domain_position+28]:
   old=struct.unpack_from('<i',raw,base+index*4)[0];struct.pack_into('<i',mutant,base+index*4,old+1)
  attacks.append(('domain-'+str(index),bytes(mutant),dict(kind='paired-original-aquifer-domain',field=index)))
 for index in range(6):
  mutant=bytearray(raw);struct.pack_into('<Q',mutant,state_position+index*8,0x7ff8000000000001);attacks.append(('nonfinite-'+str(index),bytes(mutant),dict(kind='nonfinite-original-aquifer-state',field=index)))
 for index,value in [(0,-1.),(1,state[1]+1.),(2,state[2]+1.),(4,-1.),(5,-1.)]:
  mutant=bytearray(raw);struct.pack_into('<d',mutant,state_position+index*8,value);attacks.append(('invalid-'+str(index),bytes(mutant),dict(kind='invalid-original-aquifer-state',field=index)))
 mutant=bytearray(raw);struct.pack_into('<q',mutant,state_position+48,-1);attacks.append(('invalid-limits',bytes(mutant),dict(kind='negative-original-aquifer-limits')))
 attacks.append(('missing-input-binding',raw[:position]+raw[position+104:],dict(kind='missing-original-input-binding')))
 result=dict(status='RUNNING_ACTUAL_COMPOSED_AQUIFER_NATIVE_CONTROLS',actual_source=head,actual_controller_sha256=SHA(Path(__file__).read_bytes()),actual_binary_producer=q['actual_binary_producer_source'],actual_BUILD_sha256=SHA((build/'BUILD.json').read_bytes()),original_checkpoint_sha256=source_sha,actual_checkpoint_day=day,actual_RIA_control_result=ria,actual_aquifer_input_bits_sha256=SHA(expected),actual_input_binding_position=position,actual_aquifer_domain_position=domain_position,actual_original_aquifer_state_position=state_position,refusals=[],input_refusals=[],compiler_executions=0,model_executions=0,model_days=0,canonical_admission=False)
 save=lambda:(out/'RESULT.json').write_bytes((json.dumps(result,indent=2)+'\n').encode());save()
 def startup(label,mutant=None,input_key=None):
  target=out/'aq'/label;target.mkdir(parents=True);origin=target/'origin';receipt=m.h.verify_checkpoint(source,day,meta['binding'],origin)
  if mutant is not None:(origin/'macro.bin').write_bytes(mutant)
  worker=target/'original';m.h.prepare_column(inputs,worker,m.h.ColumnStart('original',day,origin,receipt),True,True,project)
  if input_key:
   path=worker/'swap.swp';before=path.read_bytes();tokens=re.findall(rb'(?mi)^[ \t]*'+input_key.encode()+rb'[ \t]*=[ \t]*([^\s!]+)',before);assert len(tokens)==1
   new={'DAQUIF':b'111.0','POROS':b'0.5','KFSAT':b'0.3','DECSAT':b'2.0','CDRAINI':b'0.3'}[input_key];changed,edit=replace_token(before,input_key,tokens[0],new);path.write_bytes(changed)
  child=subprocess.run([str(m.h.executable(build,'day_donor')),'./swap.swp'],cwd=worker,input=b'0 0\n',capture_output=True,timeout=20)
  (target/'donor.stdout').write_bytes(child.stdout);(target/'donor.stderr').write_bytes(child.stderr);assert b'HYBRID_DAY_RETURN' not in child.stdout
  if label=='own-positive':assert child.returncode in (0,100) and not child.stderr and b'HYBRID_READY' in child.stdout
  else:assert child.returncode not in (0,100) and b'ERROR STOP' in child.stderr and b'HYBRID_READY' not in child.stdout,(label,child.returncode)
  return dict(attack=label,returncode=child.returncode,actual_stdout_sha256=SHA(child.stdout),actual_stderr_sha256=SHA(child.stderr),mutant_sha256=SHA(mutant) if mutant is not None else None)
 result['genuine_own_positive']=startup('own-positive');save()
 for label,mutant,meaning in attacks:
  result['refusals'].append(dict(startup(label,mutant),**meaning));save()
 for key in keys:result['input_refusals'].append(dict(startup('foreign-'+key.lower(),input_key=key),original_input_key=key));save()
 assert SHA(source.read_bytes())==source_sha
 result.update(status='ACTUAL_COMPOSED_RIA_AQUIFER_NATIVE_STATE_INPUT_WITNESS_AND_ORIGINAL_READER_CONTROLS_PASS',actual_native_own_positives=2,actual_compiled_native_refusals=len(ria['refusals'])+len(result['refusals'])+len(result['input_refusals']));save();return result


if __name__=='__main__':
 p=argparse.ArgumentParser()
 for name in ['profile','reference-work','oracle','aquifer-oracle','output']:p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--checkpoint-day',type=int,choices=[2,15],default=15);a=p.parse_args();print(controls(a.profile,a.reference_work,a.oracle,a.output,a.checkpoint_day,aquifer_oracle=a.aquifer_oracle)['status'],flush=True)
