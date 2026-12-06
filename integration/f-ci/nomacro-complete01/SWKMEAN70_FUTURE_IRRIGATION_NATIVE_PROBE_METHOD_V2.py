"""One actual finite future-forcing corruption, three zero-day native initializations."""
from pathlib import Path
from datetime import date
import argparse,hashlib,json,math,re,struct,subprocess,sys,zipfile
E=Path(__file__).parent;R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');P='integration/f-ci/nomacro-complete01/'
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m
from mean7_dispatch61 import validate_candidate
H=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--selection-data',required=True);a=p.parse_args()
g=lambda *v:subprocess.check_output(['git',*v],cwd=R)
selection=json.loads(g('cat-file','blob',a.selection_data+':'+P+'SWKMEAN70_FUTURE_IRRIGATION_NATIVE_PROBE_SELECTION_V2.json'))
assert H(Path(__file__).read_bytes())==selection['actual_method_sha256']
head=g('rev-parse','HEAD').decode().strip();assert head==selection['actual_HEAD'] and not g('status','--porcelain=v1','--untracked-files=all','--ignored')
profile=E/'m70-cde-type2-file-O0-pilot-v3';bundle=E.parent/'m70-fixed-irrigation-B-O0-v3/bundle';reference=Path('C:/Users/Veldh012/swap5-coverage-evidence/J_windows_provider');inputs=E/'mean7-irrigation70-source-inputs-v1/cde-type2-file'
project=m.e.load(inputs,original_output=True,water_polish_policy='mean7-fixed-irrigation-strict-water-1e-12-polish70-v1');meta,case=m.validate_bundle(bundle,reference,project)
build=(bundle/'BUILD.json').read_bytes();source=profile/'trajectory/accepted-column-1-day-4.zip';original=source.read_bytes()
with zipfile.ZipFile(source) as z:raw=z.read('macro.bin');receipt=json.loads(z.read('checkpoint.json'))['receipt']
validate_candidate(raw,receipt,project)
irrig=(bundle/'irrigation.f90').read_bytes();assert H(irrig)==meta['identity']['donor_generated']['irrigation.f90']
text=irrig.decode('cp1252').replace('\r\n','\n');first=text.index('   subroutine hybrid_irrigation_checkpoint(');last=text.index('   end subroutine',first);body=text[first:last];wire=body[body.index('read(unit,iostat=ios)'):body.index('if(ios/=0)')];fields=re.findall(r'hybrid_irrigation_snapshot%(\w+)',wire)
assert fields[21:26]==['irconc','irdate','irrate','irdepth','ir_z']
dates=[float((date.fromisoformat(s)-date(1900,1,1)).days+1) for s in ('2002-03-30','2002-04-02')];needle=struct.pack('<2d',*dates);assert raw.count(needle)==1
assert 'irrate  = 0.1d0*24.0d0*irrate' in text
at=raw.index(needle)+8*36600+8;value=struct.unpack_from('<d',raw,at)[0];assert value==0.1*24.0*6.0
changed=bytearray(raw);struct.pack_into('<d',changed,at,math.nextafter(value,math.inf));assert bytes(changed)!=raw
validate_candidate(bytes(changed),receipt,project)
out=E/'m70-original-native-future-irrate-probe-v2';out.mkdir()
q=dict(status='RUNNING_ORIGINAL_FUTURE_IRRIGATION_TABLE_NATIVE_PROBE',actual_observer_HEAD=head,actual_method_git_data=a.selection_data,actual_method_sha256=H(Path(__file__).read_bytes()),actual_BUILD_sha256=H(build),actual_original_checkpoint_sha256=H(original),actual_irrigation_source_sha256=H(irrig),actual_private_wire_fields=fields,future_irrigation_rate_byte_offset=at,original_future_rate=value,changed_future_rate=math.nextafter(value,math.inf),mean7_footer_and_complete_input_binding_unchanged=True,python_mean7_structural_validation_accepts_corruption=True,controls=[],physical_model_days=0,compiler_executions=0,canonical_admission=False)
save=lambda:(out/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
for role,native in [('genuine-before',raw),('finite-future-IRRATE-one-ULP',bytes(changed)),('genuine-after',raw)]:
 target=out/role;target.mkdir();origin=target/'origin';verified=m.h.verify_checkpoint(source,4,meta['binding'],origin);(origin/'macro.bin').write_bytes(native)
 worker=target/'original';m.h.prepare_column(case,worker,m.h.ColumnStart('original',4,origin,verified),True,True,project)
 run=subprocess.run([str(m.h.executable(bundle,'day_donor')),'./swap.swp'],cwd=worker,input=b'0 0\n',capture_output=True,timeout=30)
 (target/'donor.stdout').write_bytes(run.stdout);(target/'donor.stderr').write_bytes(run.stderr);assert b'HYBRID_DAY_RETURN' not in run.stdout
 ready=b'HYBRID_READY' in run.stdout
 if role.startswith('genuine'):assert ready and run.returncode==100 and b'Swap normal completion!' in run.stdout
 q['controls'].append(dict(role=role,native_sha256=H(native),ready=ready,returncode=run.returncode,stdout_sha256=H(run.stdout),stderr_sha256=H(run.stderr)));save()
assert source.read_bytes()==original and (bundle/'BUILD.json').read_bytes()==build and g('rev-parse','HEAD').decode().strip()==head
gap=q['controls'][1]['ready'];q.update(status='REAL_COMPILED_FINITE_FUTURE_IRRIGATION_RATE_CHANGED_WITH_UNCHANGED_INPUT_BINDING_REACHED_READY_GAP_NOT_QUALIFIED' if gap else 'REAL_COMPILED_FINITE_FUTURE_IRRIGATION_RATE_CORRUPTION_REFUSED_BEFORE_READY',original_checkpoint_and_BUILD_unchanged=True);save();print(json.dumps(dict(status=q['status'],controls=q['controls'],physical_model_days=0,compiler_executions=0)))
