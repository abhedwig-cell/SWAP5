"""Independent original source/codec/native/SDK audit; never execute old owners."""
from contextlib import ExitStack
from pathlib import Path
import argparse,hashlib,json,re,struct,subprocess
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
R=Path(__file__).resolve().parents[2]
SDK='bd9b3b2e74e93fccb8bbcc8b06822efcd740f349'
OLD='637e75151e31f6b8c06efcf037be78dcf8848868'
PRODUCER='9665f990bef14faa65f04c72d9d83e78212a2f52'
ORIGINAL='731a873e0aa5ac25626a6d392c1668e66e57ee3fdc1d94b3eab127b8e343a486'
RAW='b61fddf7854619e21d1f4665ecb618eed78003853ddc937cdda16f587c932c8a'
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda ref,path:subprocess.check_output(['git','show',ref+':'+path],cwd=R)


def remove(raw,start,end):
 assert raw.count(start)==raw.count(end)==1
 lo=raw.index(start);hi=raw.index(end,lo)+len(end)
 return raw[:lo]+raw[hi:]


def subroutine(raw,name):
 start=b'   subroutine '+name+b'(';end=b'   end subroutine '+name+b'\r\n'
 assert raw.count(start)==raw.count(end)==1
 lo=raw.index(start);hi=raw.index(end,lo)+len(end)
 return raw[lo:hi]


def source_inverse(raw,previous,original):
 for name in ['hybrid_tillage_write_initial','hybrid_tillage_read_initial','hybrid_tillage_write_post_event','hybrid_tillage_read_post_event']:
  assert subroutine(raw,name.encode())==subroutine(previous,name.encode()),'Changed original native codec: '+name
 remaining=remove(raw,b'   public :: hybrid_tillage_workspace_allocated\r\n',b'   public :: hybrid_tillage_workspace_allocated\r\n')
 remaining=remove(remaining,b'   logical function hybrid_tillage_workspace_allocated',b'   end function hybrid_tillage_workspace_allocated\r\n\r\n')
 remaining=remove(remaining,b'   ! Explicit pre-event checkpoint;',b'   public :: hybrid_tillage_write_initial, hybrid_tillage_read_initial\r\n')
 remaining=remove(remaining,b'   logical function hybrid_tillage_initial_valid',b'   end subroutine hybrid_tillage_read_initial\r\n\r\n')
 remaining=remove(remaining,b'   ! Explicit post-event checkpoint;',b'   public :: hybrid_tillage_write_post_event, hybrid_tillage_read_post_event\r\n')
 remaining=remove(remaining,b'   logical function hybrid_tillage_valid',b'   end subroutine hybrid_tillage_read_post_event\r\n\r\n')
 assert remaining==original,'Changed literal original physics/declarations'


def native(raw,phase,model):
 header=struct.unpack_from('<8s64s64s8id',raw)
 assert header[:3]==(b'SW5TIP01' if phase=='initial' else b'SW5TIL01',ORIGINAL.encode(),b'a'*64)
 assert header[3:11]==(1,2,1 if phase=='initial' else 2,2,model,2,2,2) and header[11]==2.0
 assert struct.unpack_from('<8i',raw,176)==(1,2)*4
 count=(13 if phase=='initial' else 19)+(0 if model!=3 else (4 if phase=='initial' else 10))
 expected=(1.,2.,3.)+(1.,2.)*((count-3)//2)
 assert len(raw)==208+8*count and struct.unpack_from('<'+'d'*count,raw,208)==expected
 return dict(actual_bytes=len(raw),actual_sha256=SHA(raw),complete_explicit_native_layout=True)


def audit(revision):
 with ExitStack() as stack:
  proof=GitArchiveSource(R,revision);store=Archive(proof,'ORIGINAL_TILLAGE_WORKSPACE34_WINDOWS_RAW_V1',stack);assert store.record['sha256']==RAW
  sdk=Archive(GitArchiveSource(R,SDK),'CLOSED_DEFAULT_CALENDAR_STATE14_ORIGINAL_MIXED_J_SDK_RAW_V5',stack)
  old=Archive(GitArchiveSource(R,OLD),'ORIGINAL_TILLAGE_COMPOSED32_WINDOWS_RAW_V2',stack)
  original=sdk.get('original-provider-build/swap-selected/tillage.f90');assert SHA(original)==ORIGINAL
  q=json.loads(store.get('observations/RESULT.json'));assert q['actual_source']==PRODUCER and q['compiler_executions']==4 and q['link_executions']==2
  assert q['model_days']==q['model_executions']==0 and q['technical_warm_executions']==q['technical_cold_executions']==12 and q['technical_negative_executions']==96 and len(q['contexts'])==12
  for path in ['app/hybrid_water/original_tillage_workspace_checkpoint.py','app/hybrid_water/original_tillage_initial_checkpoint.py','app/hybrid_water/original_tillage_checkpoint.py','tests/nomacro_drainage/original_tillage_workspace_state_probe.py']:assert git(revision,path)==git(PRODUCER,path),'Changed actual qualified component source: '+path
  assert q['actual_generator_sha256']==SHA(git(PRODUCER,'app/hybrid_water/original_tillage_workspace_checkpoint.py'))
  assert q['actual_controller_sha256']==SHA(git(PRODUCER,'tests/nomacro_drainage/original_tillage_workspace_state_probe.py'))
  reports=[];seen=set()
  for opt in ['O0','O2']:
   prefix='builds/'+opt+'/'
   generated=store.get(prefix+'tillage.f90');assert SHA(generated)==q['generated_sha256'];source_inverse(generated,old.get(prefix+'tillage.f90'),original)
   meta=json.loads(store.get(prefix+'BUILD.json'));assert meta['actual_source']==PRODUCER and meta['generated_sha256']==SHA(generated)
   assert SHA(store.get(prefix+'technical-state.exe'))==meta['executable_sha256']
   assert len(meta['unchanged_original_objects'])==61
   for name,digest in meta['unchanged_original_objects'].items():assert SHA(sdk.get('original-provider-build/swap-obj/'+name))==digest
   driver=store.get(prefix+'technical_driver.f90');assert b'NumLay=3;NumNod=3' in driver and b'hybrid_tillage_workspace_allocated()' in driver and not re.search(rb'call\s+DoTillage\s*\(',driver,re.I)
   commands=meta['commands'];assert len(commands)==63 and all(v['returncode']==0 for v in commands)
   assert sum(v['kind']=='compiler' for v in commands)==2 and sum(v['kind']=='link' for v in commands)==1
   for index,command in enumerate(commands):
    out=store.get(prefix+'command-'+str(index)+'.stdout');err=store.get(prefix+'command-'+str(index)+'.stderr');assert not err
    if command['kind']=='technical_negative':assert b'WORKSPACE_NATIVE_CORRUPTION_REFUSED_NO_MUTATION' in out
    elif command['kind'] in ['technical_warm','technical_cold']:assert b'ORIGINAL_TILLAGE_COMPLETE_WORKSPACE_DEFINED_STATE_NATIVE_PASS' in out
    elif command['kind']=='compiler':assert command['command'][1]=='-'+opt
    elif command['kind']=='link':assert not any(Path(v).name=='swap_main.o' for v in command['command'])
   for item in [v for v in q['contexts'] if v['optimization']==opt]:
    phase,model=item['phase'],item['original_i_n_model'];key=(opt,phase,model);assert key not in seen;seen.add(key)
    name=phase+'-'+str(model)+'.bin';raw=store.get(prefix+name);checked=native(raw,phase,model)
    assert checked['actual_sha256']==item['native_sha256'] and checked['actual_bytes']==item['native_bytes'] and store.get(prefix+name+'.cold.bin')==raw
    if model==3:assert raw==old.get(prefix+('state.bin' if phase=='initial' else 'post-state.bin'))
    controls={'magic':b'X'+raw[1:],'source':raw[:8]+b'0'+raw[9:],'binding':raw[:72]+b'b'+raw[73:],'schema':raw[:136]+struct.pack('<i',2)+raw[140:],'allocation_bound':raw[:140]+struct.pack('<i',2147483647)+raw[144:],'nonfinite':raw[:168]+struct.pack('<d',float('nan'))+raw[176:],'truncated':raw[:-1],'trailer':raw+b'X'}
    for role,poison in controls.items():assert store.get(prefix+phase+'-'+str(model)+'-'+role+'.bin')==poison and SHA(poison)==item['corruption_refusals'][role]
    reports.append(dict(optimization=opt,phase=phase,model=model,native=checked,fresh_cold_exact=True,all_eight_exact_corruption_roles=True))
  assert seen=={(o,p,m) for o in ['O0','O2'] for p in ['initial','post'] for m in [1,2,3]}
  for name in store.names:store.get(name)
 return dict(status='INDEPENDENT_WINDOWS_ORIGINAL_WORKSPACE_SOURCE_CODEC_SDK_NATIVE_AND_ALL_REFUSAL_ROLES_PASS',archive_source=revision,actual_compiler_source=PRODUCER,contexts=reports,actual_cold_contexts=12,actual_corruption_refusals=96,original_physical_source_and_four_codecs_literal=True,compiler_executions=0,model_executions=0,physical_tillage_qualified=False,canonical_admission=False,functional_completeness='PARTIAL_DENOMINATOR_UNKNOWN',scientific_equivalence='NOT_QUALIFIED')


if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--revision',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=audit(a.revision)
 with a.output.open('x',encoding='utf8') as f:f.write(json.dumps(q,indent=2)+'\n')
 print(q['status'],flush=True)
