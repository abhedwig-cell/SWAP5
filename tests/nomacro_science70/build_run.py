"""Small real generic transaction; reuse only exact typed core/compiler products."""
import argparse,hashlib,json,os,shutil,struct,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'app/hybrid_water'))
from fortran_build import closure
H=lambda b:hashlib.sha256(b).hexdigest();HEX=lambda v:struct.pack('>d',v).hex().upper()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def seed_bytes():
 folder='integration/nomacro-science66/'
 seed=json.loads(git('show','HEAD:'+folder+'INPUTS/original_warm_day1_seed.json'))['original_receipt']['receipt']
 decoded=json.loads(git('show','HEAD:'+folder+'INPUT_DECODER_LOCAL_RESULT_V1.json'))['materials']
 thermal=json.loads(git('show','HEAD:'+folder+'ORIGINAL_MATERIAL_OBSERVATION_V1.json'))
 assert thermal['original_material_four_contexts_exact'] and thermal['all_34_original_porosity_and_geometry_values_match_day1_seed']
 si=thermal['converted_material'];props=[seed['time'],si['water_cp_J_kg_K'],si['gas_density_kg_m3'],si['gas_cp_J_kg_K']]
 lines=['SCIENCE66_ORIGINAL_WARM_NATIVE_BITS_V1','34',' '.join(HEX(v) for v in props)]
 for i in range(34):
  m={k:v['actual_value'] for k,v in decoded[0 if i<14 else 1].items()};assert HEX(seed['theta_sat'][i])==HEX(m['OSAT'])
  cof=[0.0]*24;cof[:10]=[m['ORES'],m['OSAT'],m['KSATFIT'],m['ALFA'],m['LEXP'],m['NPAR'],1.0-1.0/m['NPAR'],m['ALFA'],m['H_ENPR'],m['KSATEXM']]
  cof[10]=.999;cof[11]=.99*m['KSATFIT'];cof[21]=-1e6;cof[22]=1e-12
  values=[seed['pressure_head_cm'][i],seed['theta'][i],seed['temperature_C'][i],seed['dz_cm'][i],si['background_capacity_J_m2_K'][i],*cof]
  assert len(values)==29;lines.append(' '.join(HEX(v) for v in values))
 return ('\n'.join(lines)+'\n').encode()
def main(output,opt,cache,prototype,grids):
 actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
 output.mkdir(exist_ok=False);fc=Path(shutil.which('gfortran') or 'C:/msys64/ucrt64/bin/gfortran.exe').resolve()
 if cache is None:
  assert prototype is None
  m=dict(compiler_sha256=H(fc.read_bytes()),retained_data=None)
  variant=dict(objects={},module_files=[])
  common_flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-fopenmp','-fcheck=all','-fbacktrace','-ffpe-trap=invalid,zero,overflow']
 else:
  m=json.loads((cache/'MATERIALIZATION.json').read_bytes());assert H(fc.read_bytes())==m['compiler_sha256']
  for p,row in m['files'].items():assert len((cache/p).read_bytes())==row['bytes'] and H((cache/p).read_bytes())==row['sha256']
  variant=m['variants'][opt];common_flags=[f for f in variant['flags'] if not f.startswith(('-J','-I'))]
 flags=common_flags+['-J'+str(output),'-I'+str(output)]
 for p in variant['module_files']:shutil.copyfile(cache/p,output/Path(p).name)
 units,_=closure('tests/nomacro_science70/joint_driver70.f90')
 canonical={p.relative_to(ROOT).as_posix():H(git('show',actual+':'+p.relative_to(ROOT).as_posix())) for p in units}
 assert len(units)<=40 and 'src/legacy/b1_10_port/headcalc.f90' in canonical
 proto={}
 if prototype is not None:
  pr=json.loads((prototype/'COMPILE_ONLY.json').read_bytes());assert pr['compiler_sha256']==m['compiler_sha256'] and pr['status']=='THREE_NEW_GENERIC_CONTRACT_UNITS_COMPILE_ONLY_PASS_NOT_PHYSICAL_QUALIFICATION'
  assert [f for f in pr['flags'] if not f.startswith(('-J','-I'))]==common_flags
  for row in pr['events']:
   p=row['source'];assert row['returncode']==0
   if row['source_sha256']!=canonical[p]:continue
   obj=prototype/(Path(p).stem+'.o');assert H(obj.read_bytes())==row['object_sha256'];proto[p]=(obj,row)
  for p in prototype.glob('*.mod'):shutil.copyfile(p,output/p.name)
 seed=seed_bytes();(output/'original-warm34.bits').write_bytes(seed)
 report=dict(actual_source=actual,compiler=str(fc),compiler_sha256=m['compiler_sha256'],flags=flags,
  canonical_compiled_model_source_sha256=canonical,retained_core_data=m['retained_data'],core_materialization_sha256=H((cache/'MATERIALIZATION.json').read_bytes()) if cache else None,
  original_state_seed_sha256=H(seed),events=[],reused_objects={},status='BUILDING',standalone_original_HeadCalc_ABI_substitution=False,new_physical_qualification=False,excluded_pair_actual_selections=0)
 def save():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 def run(argv,kind,cwd=None,timeout=120):
  index=len(report['events']);start=time.monotonic();save()
  try:r=subprocess.run(list(map(str,argv)),cwd=cwd or output,capture_output=True,timeout=timeout,env={**os.environ,'OMP_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'})
  except subprocess.TimeoutExpired as e:
   (output/(str(index)+'.stdout')).write_bytes(e.stdout or b'');(output/(str(index)+'.stderr')).write_bytes(e.stderr or b'');report['events'].append(dict(kind=kind,command=list(map(str,argv)),status='CENSORED_TIMEOUT',timeout=timeout));save();raise
  (output/(str(index)+'.stdout')).write_bytes(r.stdout);(output/(str(index)+'.stderr')).write_bytes(r.stderr)
  report['events'].append(dict(kind=kind,command=list(map(str,argv)),returncode=r.returncode,seconds=time.monotonic()-start));save();r.check_returncode()
 save();objects=[]
 for i,path in enumerate(units):
  key=path.relative_to(ROOT).as_posix();obj=output/(str(i)+'.o')
  if key in variant['objects'] and canonical[key]==variant['objects'][key]['source_sha256']:
   row=variant['objects'][key];body=(cache/row['file']).read_bytes();assert H(body)==row['object_sha256'];obj.write_bytes(body)
   report['reused_objects'][key]=dict(role='Exact original qualified typed core',object_sha256=H(body),retained_data=m['retained_data'],source_sha256=canonical[key],original_source=variant['original_source'])
  elif key in proto:
   original,row=proto[key];body=original.read_bytes();obj.write_bytes(body);report['reused_objects'][key]=dict(role='Exact current compiled-only generic contract',object_sha256=H(body),source_sha256=canonical[key],actual_source=pr['actual_source'])
  else:run([fc,*flags,'-c',path,'-o',obj],'compile')
  objects.append(obj);save()
 exe=output/'joint66.exe';run([fc,*flags,*objects,'-o',exe],'link');report['executable_sha256']=H(exe.read_bytes());save()
 results=[]
 for nodes in grids:
  grid=output/('N'+str(nodes));grid.mkdir();hot=grid/'hot';cold=grid/'cold';hot.mkdir();cold.mkdir()
  identity=H(b'JOINT66_MODEL_V1\0'+json.dumps(canonical,sort_keys=True).encode()+b'\0'+str(nodes).encode()+b'\0'+seed)
  ids=[identity,H(('THERMAL66:'+identity).encode()),H(('SOIL66:'+identity).encode())]
  run([exe,'hot',*ids,'-',nodes,output/'original-warm34.bits',0,0,'zero'],'model_hot_N'+str(nodes),cwd=hot)
  run([exe,'cold',*ids,hot/'checkpoint.bin',nodes,output/'original-warm34.bits',0,0,'zero'],'model_cold_N'+str(nodes),cwd=cold)
  assert (hot/'final.bin').read_bytes()==(cold/'final.bin').read_bytes()
  expected=(80+11*nodes)*8;assert len((hot/'final.bin').read_bytes())==expected
  results.append(dict(nodes=nodes,context_ids=ids,full_own_cold_final_exact=True,native_bytes=expected,physics_independent_read_pending=True));report['grids']=results;save()
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 report.update(status='ACTUAL_GENERIC_WARM_TRANSACTIONS_EXECUTED_INDEPENDENT_READ_PENDING',compiled_closure_files=len(units),reused_core_objects=sum(r['role']=='Exact original qualified typed core' for r in report['reused_objects'].values()),model_component_processes=2*len(results));save()
 print(json.dumps({k:report[k] for k in ['status','actual_source','compiled_closure_files','reused_core_objects','model_component_processes','grids']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--core-cache',type=Path);p.add_argument('--prototype',type=Path);p.add_argument('--grids',nargs='+',type=int,choices=[1,2,4,34],default=[1,2,4,34]);a=p.parse_args();main(a.output.resolve(),a.optimization,a.core_cache,a.prototype,a.grids)
