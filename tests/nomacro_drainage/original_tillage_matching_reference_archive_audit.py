"""Independent original/reference source, IEEE witness and native identity audit."""
from contextlib import ExitStack
from pathlib import Path
import argparse,hashlib,json,re,struct,subprocess
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
R=Path(__file__).resolve().parents[2]
PRODUCER='e0e573ffc339539c3c4e40af931831af7e0c30ae'
BASE='b9200802b93ff8d9bbbdf5d078c28052a11e6dff'
ORIGINAL='731a873e0aa5ac25626a6d392c1668e66e57ee3fdc1d94b3eab127b8e343a486'
REFERENCE='4341b1c364ae7ba03e7362d118b136bcc1669c2f19c8ba2609e435983d251ab0'
RAW='a0a48a0d6566d7365dc8ee77f310f517dc122e82259c5dbae86407034e95177e'
ROOT='reference/swap-4.3.1/patches/NOMACRO-TILLAGE-MATCHING-READS-01/'
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda ref,path:subprocess.check_output(['git','show',ref+':'+path],cwd=R)
OLD=(b'   Rho_match(1:nlay)   = TAB_Rho_match(iTT1(itype):iTT2(itype))\r\n'
 b'   N_match(1:nlay)     = TAB_N_match(iTT1(itype):iTT2(itype))\r\n'
 b'   Slope_match(1:nlay) = (ParamVG(6,1:nlay) - N_match(1:nlay)) / (Rho_cons(1:nlay) - Rho_match(1:nlay))\r\n')
NEW=b'   if (i_n_model == 3) then\r\n'+OLD+b'   end if\r\n'


def native(raw,phase,model,variant):
 header=struct.unpack_from('<8s64s64s8id',raw)
 magic=(b'SW5TIP01' if phase=='initial' else b'SW5TIL01') if variant=='original' else (b'SW5TMI01' if phase=='initial' else b'SW5TMP01')
 source=ORIGINAL if variant=='original' else REFERENCE
 assert header[:3]==(magic,source.encode(),b'a'*64) and header[3:11]==(1,2,1 if phase=='initial' else 2,2,model,2,2,2) and header[11]==2.0
 assert struct.unpack_from('<8i',raw,176)==(1,2)*4
 count=(13 if phase=='initial' else 19)+(0 if model!=3 else (4 if phase=='initial' else 10))
 assert len(raw)==208+8*count and struct.unpack_from('<'+'d'*count,raw,208)==(1.,2.,3.)+(1.,2.)*((count-3)//2)
 return dict(bytes=len(raw),sha256=SHA(raw),actual_magic=magic.decode(),actual_source_header=source)


def production_inverse(original,reference):
 assert reference.count(REFERENCE.encode())==original.count(ORIGINAL.encode())==4
 assert reference.count(NEW)==1 and original.count(OLD)==1
 inverse=reference.replace(REFERENCE.encode(),ORIGINAL.encode()).replace(b'SW5TMI01',b'SW5TIP01').replace(b'SW5TMP01',b'SW5TIL01').replace(NEW,OLD,1)
 assert inverse==original


def diagnostic_inverse(compiled,production):
 decl=b'   public :: hybrid_tillage_matching_probe\r\n';assert compiled.count(decl)==1
 remaining=compiled.replace(decl,b'',1);start=b'   subroutine hybrid_tillage_matching_probe(';end=b'   end subroutine hybrid_tillage_matching_probe\r\n\r\n'
 assert remaining.count(start)==remaining.count(end)==1
 lo=remaining.index(start);hi=remaining.index(end,lo)+len(end);body=remaining[lo:hi]
 assert body.count(b'call Change_Tillage_Info(1)')==1 and b'call ieee_get_flag(ieee_invalid,raised)' in body
 assert b"sentinel=transfer(int(z'7ff0000000000001',int64),0d0)" in body
 assert b'TAB_Rho_match=sentinel; TAB_N_match=sentinel' in body
 assert not re.search(rb'call\s+(?:DoTillage|Change_MvGpars)\s*\(',body,re.I)
 assert remaining[:lo]+remaining[hi:]==production


def audit(revision):
 with ExitStack() as stack:
  proof=GitArchiveSource(R,revision);store=Archive(proof,'ORIGINAL_TILLAGE_MATCHING35_WINDOWS_RAW_V1',stack);assert store.record['sha256']==RAW
  prior=Archive(GitArchiveSource(R,BASE),'ORIGINAL_TILLAGE_WORKSPACE34_WINDOWS_RAW_V1',stack)
  sdk=Archive(GitArchiveSource(R,'bd9b3b2e74e93fccb8bbcc8b06822efcd740f349'),'CLOSED_DEFAULT_CALENDAR_STATE14_ORIGINAL_MIXED_J_SDK_RAW_V5',stack)
  original=sdk.get('original-provider-build/swap-selected/tillage.f90');corrected=git(PRODUCER,ROOT+'reference-tillage.f90')
  assert SHA(original)==ORIGINAL and SHA(corrected)==REFERENCE and git(PRODUCER,ROOT+'original-tillage.f90')==original
  assert original.count(OLD)==1 and original.replace(OLD,NEW,1)==corrected
  q=json.loads(store.get('observations/RESULT.json'));assert q['actual_source']==PRODUCER and q['compiler_executions']==8 and q['link_executions']==4 and q['model_days']==q['model_executions']==0
  assert q['technical_warm_executions']==q['technical_cold_executions']==24 and q['technical_negative_executions']==192 and len(q['contexts'])==24 and len(q['foreign_reference_refusals'])==24
  paths=['app/hybrid_water/original_tillage_matching_reference.py','tests/nomacro_drainage/original_tillage_matching_reference_probe.py','app/hybrid_water/original_tillage_workspace_checkpoint.py','tests/nomacro_drainage/original_tillage_workspace_state_probe.py']
  for path in paths:assert git(revision,path)==git(PRODUCER,path),'Changed actual compiled diagnostic source: '+path
  assert SHA(git(PRODUCER,paths[0]))==q['actual_reference_generator_sha256'] and SHA(git(PRODUCER,paths[1]))==q['actual_controller_sha256']
  results=[];natives={};seen=set();diagnostics={'original_invalid_inactive':0,'reference_avoided_inactive':0,'model3_invalid_role_preserved':0}
  for opt in ['O0','O2']:
   productions={}
   for variant in ['original','reference']:
    prefix='builds/'+opt+'/'+opt+'-'+variant+'/'
    production=store.get(prefix+'production-tillage.f90');compiled=store.get(prefix+'tillage.f90');productions[variant]=production;diagnostic_inverse(compiled,production)
    if variant=='original':assert production==prior.get('builds/'+opt+'/tillage.f90')
    meta=json.loads(store.get(prefix+'BUILD.json'));assert meta['actual_source']==PRODUCER and meta['variant']==variant
    assert SHA(production)==meta['production_generated_sha256'] and SHA(compiled)==meta['instrumented_generated_sha256']
    assert SHA(store.get(prefix+'technical-state.exe'))==meta['executable_sha256'] and len(meta['unchanged_original_objects'])==61
    for name,digest in meta['unchanged_original_objects'].items():assert SHA(sdk.get('original-provider-build/swap-obj/'+name))==digest
    driver=store.get(prefix+'technical_driver.f90');assert b'call hybrid_tillage_matching_probe(raised,poisoned)' in driver and not re.search(rb'call\s+DoTillage\s*\(',driver,re.I)
    commands=meta['commands'];assert len(commands)==63 and all(v['returncode']==0 for v in commands)
    for index,command in enumerate(commands):
     out=store.get(prefix+'command-'+str(index)+'.stdout');err=store.get(prefix+'command-'+str(index)+'.stderr');assert not err
     if command['kind']=='compiler':
      assert command['command'][1]=='-'+opt and all(flag in command['command'] for flag in ['-fsignaling-nans','-frounding-math','-fno-fast-math','-ffp-contract=off'])
     elif command['kind']=='link':assert not any(Path(v).name=='swap_main.o' for v in command['command'])
     elif command['kind']=='technical_negative':assert b'WORKSPACE_NATIVE_CORRUPTION_REFUSED_NO_MUTATION' in out
     else:
      assert command['kind'] in ['technical_warm','technical_cold'] and b'ORIGINAL_TILLAGE_COMPLETE_WORKSPACE_DEFINED_STATE_NATIVE_PASS' in out
      args=command['command'];phase,model=args[1],int(args[2])
      if phase=='initial':
       if model==3:assert b'MODEL3_INVALID_SENTINEL_ROLE_PRESERVED_NOT_PHYSICAL_QUALIFICATION' in out;diagnostics['model3_invalid_role_preserved']+=1
       elif variant=='original':assert b'ORIGINAL_INACTIVE_MATCHING_READ_IEEE_INVALID_AND_POISONED_SLOPE_WITNESS' in out;diagnostics['original_invalid_inactive']+=1
       else:assert b'REFERENCE_INACTIVE_MATCHING_READ_AND_DERIVED_SLOPE_AVOIDED' in out;diagnostics['reference_avoided_inactive']+=1
    for item in [v for v in q['contexts'] if v['optimization']==opt and v['variant']==variant]:
     phase,model=item['phase'],item['model'];key=(opt,variant,phase,model);assert key not in seen;seen.add(key);name=phase+'-'+str(model)+'.bin';raw=store.get(prefix+name);checked=native(raw,phase,model,variant)
     assert checked['sha256']==item['native_sha256'] and checked['bytes']==item['native_bytes'] and store.get(prefix+name+'.cold.bin')==raw
     if variant=='original':assert raw==prior.get('builds/'+opt+'/'+name)
     controls={'magic':b'X'+raw[1:],'source':raw[:8]+b'0'+raw[9:],'binding':raw[:72]+b'b'+raw[73:],'schema':raw[:136]+struct.pack('<i',2)+raw[140:],'allocation_bound':raw[:140]+struct.pack('<i',2147483647)+raw[144:],'nonfinite':raw[:168]+struct.pack('<d',float('nan'))+raw[176:],'truncated':raw[:-1],'trailer':raw+b'X'}
     for role,poison in controls.items():assert store.get(prefix+phase+'-'+str(model)+'-'+role+'.bin')==poison and SHA(poison)==item['all_eight_native_corruption_roles'][role]
     natives[key]=raw;results.append(dict(optimization=opt,variant=variant,phase=phase,model=model,native=checked,fresh_cold_exact=True))
   production_inverse(productions['original'],productions['reference'])
  assert seen=={(o,v,p,m) for o in ['O0','O2'] for v in ['original','reference'] for p in ['initial','post'] for m in [1,2,3]}
  assert diagnostics==dict(original_invalid_inactive=8,reference_avoided_inactive=8,model3_invalid_role_preserved=8)
  for item in q['foreign_reference_refusals']:
   o,v,p,m=item['optimization'],item['variant'],item['phase'],item['model'];other='reference' if v=='original' else 'original';own=natives[(o,v,p,m)];foreign=natives[(o,other,p,m)]
   assert own[:72]!=foreign[:72] and own[72:]==foreign[72:] and SHA(foreign)==item['actual_foreign_sha256'] and item['returncode']==0
   prefix='builds/'+o+'/'+o+'-'+v+'/foreign-'+p+'-'+str(m)
   assert b'WORKSPACE_NATIVE_CORRUPTION_REFUSED_NO_MUTATION' in store.get(prefix+'.stdout') and not store.get(prefix+'.stderr')
  for name in store.names:store.get(name)
 return dict(status='INDEPENDENT_WINDOWS_ORIGINAL_REFERENCE_IEEE_INVALID_READ_WITNESSES_SOURCE_INVERSES_NATIVE_AND_ALL_REFUSAL_ROLES_PASS',archive_source=revision,actual_compiler_source=PRODUCER,original_source=ORIGINAL,reference_source=REFERENCE,actual_IEEE_diagnostic_roles=diagnostics,contexts=results,actual_fresh_native_cold_contexts=24,actual_native_corruption_refusals=192,actual_foreign_reference_refusals=24,old_native_envelopes_rebound=False,compiler_executions=0,model_executions=0,active_physical_tillage_admitted=False,functional_completeness='PARTIAL_DENOMINATOR_UNKNOWN',scientific_equivalence='NOT_QUALIFIED')


if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--revision',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=audit(a.revision)
 with a.output.open('x',encoding='utf8') as f:f.write(json.dumps(q,indent=2)+'\n')
 print(q['status'],flush=True)
