"""Independent actual HTTP/native/interface readback, never rewrite producer paths."""
import argparse,hashlib,json,math,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--artifact',type=Path,required=True);p.add_argument('--unpacked',type=Path,required=True);p.add_argument('--source',required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--expected-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();u=a.unpacked
assert H(a.artifact.read_bytes())==a.expected_sha256
with zipfile.ZipFile(a.artifact)as z:
 for n in z.namelist():
  if not n.endswith('/'):assert z.read(n)==(u/n).read_bytes(),n
portable=json.loads((u/'PORTABLE.json').read_text());assert portable['complete']and portable['actual_public_full_period']and portable['source_head']==a.source and portable['optimization']==a.opt
assert all(c['returncode']==0 and not c['censored']for c in portable['commands'])
bundle=u/f'macro-release06-{a.opt}/build006';meta=json.loads((bundle/'APPLICATION.json').read_text());b=meta['build'];assert b['build_complete']and b['optimization']==a.opt and b['source_head']==a.source
for row in b['compile']:
 c=row['command'];assert c['returncode']==0 and not c['censored']and c['seconds']<=c['limit_seconds'];assert c['limit_seconds']==(60 if Path(row['source']).stem in('mod_fmr_serialized_reference_backend','mod_fmr_production_application_bootstrap')else 20)
assert b['link']['returncode']==0 and not b['link']['censored']and b['link']['seconds']<=20
run=u/'macro-release06-evidence/public-run';native=bundle/'native-build/project_window';audit_path=a.output.with_name(a.output.stem+'-period.json')
argv=[sys.executable,'-B',str(ROOT/'tests/macro_release06/audit_public_period.py'),'--bundle',str(bundle),'--run',str(run),'--source-ref',a.source,'--observed-executable',str(native),'--output',str(audit_path)]
q=subprocess.run(argv,cwd=ROOT,capture_output=True,timeout=60);assert q.returncode==0,(q.stdout.decode(errors='replace'),q.stderr.decode(errors='replace'))
period=json.loads(audit_path.read_text());reported=json.loads((u/'FULL_AUDIT.json').read_text());assert period==reported,'Actual independent period read differs from original producer report'
cold=[]
for before,after in[(2,3),(232,233),(365,366),(480,481)]:
 path=u/f'macro-release06-evidence/cold-{before}-{after}';record=json.loads((path/'RESULT.json').read_text());assert record['accepted_day']==after and all(x['returncode']==0 and not x['censored']and x['seconds']<=20 for x in record['day_routes'])
 assert(path/f'day-{after:04d}/native.bin').read_bytes()==(run/f'day-{after:04d}/native.bin').read_bytes()
 assert(path/'daily.csv').read_bytes().splitlines()==(run/'daily.csv').read_bytes().splitlines()[:after+1];cold.append([before,after])
refusals=json.loads((u/'macro-release06-evidence/preflight-refusals/RESULT.json').read_text());assert len(refusals['cases'])==8
for case in refusals['cases']:assert case['returncode']!=0 and case['native_calls']==0 and not case['output_published']
controls=[]
for label,independent in[('008',False),('independent009',True)]:
 folder=u/f'macro-release06-evidence/accepted-output-controls{label}-{a.opt}';r=json.loads((folder/'RESULT.json').read_text());assert r['complete']and r['independent_application']==independent and r['source_head']==a.source
 assert all(c['returncode']==0 and not c['censored']and c['seconds']<=20 for c in r['commands'])
 for name,digest in r['files'].items():assert H((folder/name).read_bytes())==digest
 build=u/f'macro-release06-{a.opt}/accepted-output-controls{label}';assert H((build/'controls.exe').read_bytes())==r['executable_sha256']and H((build/'accepted_output_controls.f90').read_bytes())==r['generated_source_sha256']
 if independent:
  assert(folder/'cold-initial.bin').read_bytes()==(folder/'hot-checkpoint.bin').read_bytes();assert(folder/'cold-final.bin').read_bytes()==(folder/'hot-final.bin').read_bytes()
  for c in r['commands'][2:]:
   line=next(line for line in c['stdout'].splitlines()if'INDEPENDENT_APPLICATION_PASS'in line);values=list(map(float,line.split()[2:]));assert len(values)==8
   assert abs(math.fsum([values[1],-values[0],-values[2],values[3]]))<=1e-9 and values[3]>0 and values[-1]==0
 else:
  assert(folder/'rain-reject-before.bin').read_bytes()==(folder/'rain-reject-after.bin').read_bytes();assert(folder/'rain-reject-bootstrap.bin').read_bytes()==(folder/'rain-positive-bootstrap.bin').read_bytes()
  assert(folder/'exchange-incumbent-bootstrap-physical.bin').read_bytes()==(folder/'exchange-incumbent-kernel-physical.bin').read_bytes()
 controls.append(dict(label=label,independent_configuration=independent,original_emitted_files=r['files']))
report=dict(scope='Original HTTP artifact, immutable producer source, executable, all481native/component inventories and affected interfaces independently reread. No compiler/model calls; no historical equivalence or canonical admission.',source=a.source,optimization=a.opt,artifact_sha256=a.expected_sha256,complete=True,period_audit_sha256=H(audit_path.read_bytes()),native_days=period['native_days'],whole_matrix_residual_cm=period['whole_matrix_residual_cm'],whole_macropore_residual_cm=period['whole_macropore_residual_cm'],maximum_original_initial_residual_cm=period['maximum_original_initial_residual_cm'],own_cold_full_native_and_period_CSV_exact=cold,eight_zero_native_refusals=True,controls=controls,model_calls=0,compiler_compilations=0,canonical_admitted=False)
a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k not in('native_days','controls')}))
