"""Small actual production normalization caller, measured O0/O2 closure and provenance."""
import argparse,copy,hashlib,importlib.util,json,os,shutil,struct,subprocess,sys,time,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'app/hybrid_water'))
from fortran_build import closure
from macro_material_general07 import document_from_packet,prepare_material
H=lambda b:hashlib.sha256(b).hexdigest()


def qualify(build,out,opt):
 build.mkdir(parents=True,exist_ok=False);out.mkdir(parents=True,exist_ok=False)
 fc=Path(shutil.which('gfortran')or'C:/msys64/ucrt64/bin/gfortran.exe')
 flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-I'+str(build),'-J'+str(build)]
 if opt=='O0':flags+=['-g','-fcheck=all','-ffpe-trap=invalid,zero,overflow']
 env={**os.environ,'PATH':str(fc.parent)+os.pathsep+os.environ.get('PATH',''),'GIT_NO_LAZY_FETCH':'1','PYTHONDONTWRITEBYTECODE':'1'}
 r=dict(source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),optimization=opt,compiler_sha256=H(fc.read_bytes()),flags=flags,objects=[],runs=[],compiler_calls=0,native_calls=0,complete=False,scope='Material normalization only; no hydraulic trajectory or field qualification')
 def persist():(out/'RESULT.json').write_text(json.dumps(r,indent=2)+'\n')
 def command(argv):
  start=time.monotonic()
  try:
   q=subprocess.run(list(map(str,argv)),cwd=build,env=env,capture_output=True,timeout=20);c=dict(returncode=q.returncode,stdout=q.stdout.decode(errors='replace'),stderr=q.stderr.decode(errors='replace'),censored=False)
  except subprocess.TimeoutExpired as e:c=dict(returncode=None,stdout=(e.stdout or b'').decode(errors='replace'),stderr=(e.stderr or b'').decode(errors='replace'),censored=True)
  c.update(argv=list(map(str,argv)),seconds=time.monotonic()-start,limit_seconds=20);return c
 sources,_=closure('tests/macro_general07/material_probe.f90')
 # HeadCalc is a deliberate external addition by the application builder. This
 # material-only caller has no hydraulic solver call, so its closure excludes it.
 sources=[p for p in sources if p!=ROOT/'src/legacy/b1_10_port/headcalc.f90']
 persist()
 for i,path in enumerate(sources):
  obj=build/(str(i).zfill(3)+'-'+path.stem+'.o');c=command([fc,*flags,'-c',path,'-o',obj]);row=dict(source=path.relative_to(ROOT).as_posix(),source_sha256=H(path.read_bytes()),object=str(obj),command=c);r['objects'].append(row);r['compiler_calls']+=1;persist()
  assert c['returncode']==0 and not c['censored'],row
  row['object_sha256']=H(obj.read_bytes())
 exe=build/('material_probe.exe'if os.name=='nt'else'material_probe');rsp=build/'link.rsp';rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"'for x in[*flags,*[x['object']for x in r['objects']],'-o',exe]))
 r['link']=command([fc,'@'+str(rsp)]);persist();assert r['link']['returncode']==0 and not r['link']['censored'];r['executable_sha256']=H(exe.read_bytes())
 spec=importlib.util.spec_from_file_location('raw',ROOT/'tests/macro_release06/data.py');raw=importlib.util.module_from_spec(spec);spec.loader.exec_module(raw);e=raw.Evidence()
 old=e.read('builds/O0/build006/input/native-input/material.bin');(out/'original50701.bin').write_bytes(old);old_id=struct.unpack_from('<q',old,32)[0]
 d=document_from_packet(old,'Git '+raw.DATA+':builds/O0/build006/input/native-input/material.bin')
 new,receipt=prepare_material(d);(out/'transfer50702.json').write_text(json.dumps(d,indent=2)+'\n');(out/'transfer50702.bin').write_bytes(new);r['transfer']=receipt
 assert new[48:-4]==old[48:-4],'Literal physical packet values changed'
 different=copy.deepcopy(d);different['provenance']['role']='manufactured-verification';different['provenance']['reference']='Declared general07 five-cell normalization verification; not an original field project'
 different['dimensions']=dict(nodes=5,layers=1,domains=2);different['layer']=[1]*5;different['dz_cm']=[20.0]*5
 different['soil_layers']=d['soil_layers'][:1];different['shrinkage_layers']=d['shrinkage_layers'][:1]
 different['v5_sorptivity']={k:v[:1]for k,v in d['v5_sorptivity'].items()}
 different['values']['initial_groundwater_cm']=-50.0;different['values']['static_macropore_bottom_cm']=-100.0
 different['static_macropore_cm']=[.8,.8,.7,.5,.1];different['diameter_cm']=[.5]*5
 different['domain_fractions']=[[.5,.5],[.5,.5],[.5,.5],[1.,0.],[1.,0.]];different['potential_bottom_nodes']=[5,3]
 case,case_receipt=prepare_material(different);(out/'manufactured50702.json').write_text(json.dumps(different,indent=2)+'\n');(out/'manufactured50702.bin').write_bytes(case);r['manufactured']=case_receipt
 def run(label,path,identity,mode,accept):
  target=out/(label+'.normalized');c=command([exe,path,identity,mode,target]);r['runs'].append(dict(label=label,expected_accept=accept,command=c));r['native_calls']+=1;persist()
  assert c['returncode']==0 and not c['censored'],c
  assert ('MATERIAL_READY'in c['stdout'])==accept and target.exists()==accept,(label,c)
  if accept:return target.read_bytes()
 legacy=run('default-original',out/'original50701.bin',old_id,'default',True)
 transfer=run('explicit-transfer',out/'transfer50702.bin',receipt['material_id'],'allow',True)
 assert legacy==transfer,'Actual complete original normalized material/state changed'
 run('default-refuses-new-schema',out/'transfer50702.bin',receipt['material_id'],'default',False)
 normalized=run('explicit-five-cell',out/'manufactured50702.bin',case_receipt['material_id'],'allow',True)
 assert struct.unpack_from('<2i',normalized)==(5,2)
 bad=bytearray(case);struct.pack_into('<q',bad,0,50701);struct.pack_into('<I',bad,len(bad)-4,zlib.crc32(bad[:-4]));(out/'wrong-old-layout.bin').write_bytes(bad)
 run('old-schema-new-layout-refused',out/'wrong-old-layout.bin',case_receipt['material_id'],'allow',False)
 controls=[]
 for label,edit in [('missing-provenance',lambda x:x.pop('provenance')),('bad-domains',lambda x:x['dimensions'].update(domains=0)),('negative-fraction',lambda x:x['domain_fractions'][0].__setitem__(0,-.5)),('wrong-layer',lambda x:x['layer'].__setitem__(0,2)),('missing-coefficient',lambda x:x['v5_sorptivity'].pop('alpha'))]:
  x=copy.deepcopy(different);edit(x)
  try:prepare_material(x)
  except(ValueError,KeyError):controls.append(label)
  else:raise AssertionError(label)
 r.update(complete=True,original_normalized_material_and_state_bit_exact=True,manufactured_dimensions=dict(nodes=5,layers=1,domains=2),source_refusals=controls,files={p.name:H(p.read_bytes())for p in out.iterdir()if p.is_file()and p.name!='RESULT.json'},public_project_qualified=False,field_qualified=False);persist();print(json.dumps({k:v for k,v in r.items()if k not in ('objects','runs','files')}))


if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--build',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();qualify(a.build.resolve(),a.output.resolve(),a.opt)
