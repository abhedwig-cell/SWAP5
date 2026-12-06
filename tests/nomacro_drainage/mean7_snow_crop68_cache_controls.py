"""Actual compiled Snow cache and footer-relative root restore refusals; zero days."""
from pathlib import Path
import argparse,hashlib,json,math,struct,subprocess,sys,zipfile
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for key in ('inputs','reference-work','build','profile','science','output'):p.add_argument('--'+key,type=Path,required=True)
 a=p.parse_args();assert not a.output.exists();a.output.mkdir();project=m.e.load(a.inputs,original_output=True)
 meta,inputs=m.validate_bundle(a.build,a.reference_work,project);br=(a.build/'BUILD.json').read_bytes();prior=json.loads((a.profile/'RESULT.json').read_bytes());science=json.loads(a.science.read_bytes())
 assert science['actual_BUILD_sha256']==prior['actual_BUILD_sha256']==H(br)
 item=next(v for v in science['Snow_hydraulic_thermal_constituent']['observations'] if v['day']==2);at=item['thermal_cache_offset'];n=project.nodes
 source=a.profile/'trajectory/accepted-column-1-day-2.zip';original=source.read_bytes()
 with zipfile.ZipFile(source) as z:raw=z.read('macro.bin');receipt=json.loads(z.read('checkpoint.json'))['receipt']
 assert receipt['stock_end_cm'][2]>0 and item['original_complete_thermal_cache_bits_exact']
 variants=[('genuine',raw)]
 for name,index,value in [('heacon-nan',0,math.nan),('heacon-zero',0,0.),('heacap-nan',n,math.nan),('heacap-zero',n,0.),('tetop-nan',2*n,math.nan),('tebot-infinite',2*n+1,math.inf)]:
  b=bytearray(raw);struct.pack_into('<d',b,at+8*index,value);variants.append((name,bytes(b)))
 if not project.solute:
  root=len(raw)-332-96;b=bytearray(raw);struct.pack_into('<i',b,root+4,n+1);struct.pack_into('<i',b,root+36,n+1);variants.append(('root-both-foreign-node-domain',bytes(b)))
  b=bytearray(raw);struct.pack_into('<d',b,root+64,math.nan);struct.pack_into('<d',b,root+80,math.nan);variants.append(('root-both-nan-rate',bytes(b)))
 q=dict(status='RUNNING_ACTUAL_SNOW_CROP68_COMPILED_CACHE_RESTORE_CONTROLS',actual_observer=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),actual_model_producer=prior['actual_source'],actual_BUILD_sha256=H(br),original_checkpoint_sha256=H(original),independent_science_sha256=H(a.science.read_bytes()),controls=[],physical_model_days=0,compiler_executions=0,public_python_cache_preflight_qualified=False,canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_bytes(json.dumps(q,indent=2).encode()+b'\n');save()
 try:
  for name,value in variants:
   target=a.output/name;target.mkdir();origin=target/'origin';verified=m.h.verify_checkpoint(source,2,meta['binding'],origin);(origin/'macro.bin').write_bytes(value);worker=target/'original'
   m.h.prepare_column(inputs,worker,m.h.ColumnStart('original',2,origin,verified),True,True,project)
   cp=subprocess.run([str(m.h.executable(a.build,'day_donor')),'./swap.swp'],cwd=worker,input=b'0 0\n',capture_output=True,timeout=20);(target/'donor.stdout').write_bytes(cp.stdout);(target/'donor.stderr').write_bytes(cp.stderr)
   genuine=name=='genuine';assert (b'HYBRID_READY' in cp.stdout)==genuine and b'HYBRID_DAY_RETURN' not in cp.stdout
   if genuine:assert cp.returncode==100 and not cp.stderr
   else:assert cp.returncode!=0
   root_python=None
   if name.startswith('root-') or genuine and not project.solute:
    from snow_water_groundwater import selection
    from snow_water_groundwater_state import validate_candidate
    try:validate_candidate(value,receipt,project,selection(project))
    except ValueError as error:root_python=str(error)
    assert (root_python is None)==genuine
   q['controls'].append(dict(role=name,native_sha256=H(value),returncode=cp.returncode,diagnostic=cp.stderr.decode('utf-8',errors='replace'),root_python_refusal=root_python));save()
  assert source.read_bytes()==original and (a.build/'BUILD.json').read_bytes()==br
  q.update(status='ACTUAL_SNOW_CROP68_COMPILED_CACHE_REFUSALS_AND_FOOTER_RELATIVE_ROOT_READER_PASS_ZERO_MODEL_DAYS',compiled_refusals=len(variants)-1,genuine_initializations=1)
 except Exception as error:q.update(status='FAILED_ACTUAL_SNOW_CROP68_CACHE_CONTROLS_NOT_QUALIFIED',error=repr(error));raise
 finally:save()
 print(q['status'],len(variants)-1,flush=True)


if __name__=='__main__':main()
