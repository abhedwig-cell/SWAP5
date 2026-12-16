"""Selected boundary64 C; inherit six genuine B contexts, never rebind their producers."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
REUSE=[('gwcde','reactive-cde-ordinary-groundwater1','v1','v2'),('gwage','age-log81-groundwater1','v4','v4'),('uwater','water-log81-undrained6','v1','v1'),('ucde','reactive-cde-ordinary-undrained6','v1','v1'),('uage','age-ordinary-undrained6','v1','v1'),('flux','water-ordinary-flux2','v1','v1')]


def main():
 p=argparse.ArgumentParser()
 for key in ('inputs','reference-work','build-root','output'):p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--optimization',choices=('O0','O2'),required=True)
 p.add_argument('--reuse-prototypes',type=Path)
 a=p.parse_args();assert a.build_root.is_dir() and not list(a.build_root.iterdir()) and not a.output.exists();a.output.mkdir()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 selection=json.loads((R/'integration/f-ci/nomacro-complete01/SWKMEAN64_BROAD_C_RUNTIME_SELECTION_V1.json').read_bytes())
 assert selection['execute_C'] is True
 assert not subprocess.check_output(['git','diff','--name-only',selection['actual_reviewed_production_source'],head,'--','app','src','tools','reference'],cwd=R)
 raw=(a.inputs/'INPUTS.json').read_bytes();manifest=json.loads(raw);assert len(manifest['cases'])==40 and H(raw)==selection['input_manifest_sha256']
 q=dict(status='RUNNING_SELECTED_BOUNDARY64_C',actual_source=head,optimization=a.optimization,actual_input_manifest_sha256=H(raw),contexts=[],commands=[],new_primary_days=0,inherited_primary_days=0,new_own_cold_windows=0,old_qualified_periods_reexecuted=0,canonical_admission=False)
 save=lambda:(a.output/'CAMPAIGN.json').write_text(json.dumps(q,indent=2)+'\n')
 save()
 def run(script,args,role,cap):
  assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()==head
  cmd=list(map(str,[sys.executable,'-B',R/'tests/nomacro_drainage'/script,*args]));row=dict(role=role,command=cmd);q['commands'].append(row);save();tick=time.perf_counter()
  try:
   with (a.output/(role+'.stdout')).open('xb') as out,(a.output/(role+'.stderr')).open('xb') as err:cp=subprocess.run(cmd,cwd=R,stdout=out,stderr=err,timeout=cap)
   row['returncode']=cp.returncode;cp.check_returncode()
  except subprocess.TimeoutExpired:row.update(returncode=None,wall_censored=True);raise
  finally:row['seconds']=time.perf_counter()-tick;save()
 try:
  for item in manifest['cases']:
   name=item['name'];inputs=a.inputs/name;assert {n:H((inputs/n).read_bytes()) for n in item['input_inventory']}==item['input_inventory']
   match=[v for v in REUSE if v[1]==name] if a.reuse_prototypes and a.optimization=='O0' else []
   if match:
    tag,_,bv,pv=match[0];E=a.reuse_prototypes
    native_raw=(E/'SWKMEAN64_SIX_INDEPENDENT_NATIVE_SCIENCE_V2.json').read_bytes();public_raw=(E/'SWKMEAN64_INDEPENDENT_SIX_PUBLIC_AND_FOOTER_CONTROL_RAW_READ_V1.json').read_bytes()
    assert H(native_raw)==selection['before_C_reports']['SWKMEAN64_SIX_INDEPENDENT_NATIVE_SCIENCE_V2.json'] and H(public_raw)==selection['before_C_reports']['SWKMEAN64_INDEPENDENT_SIX_PUBLIC_AND_FOOTER_CONTROL_RAW_READ_V1.json']
    science=next(v for v in json.loads(native_raw)['contexts'] if v['name']==name);public=next(v for v in json.loads(public_raw)['contexts'] if v['name']==name)
    profile=E/('mean64-'+tag+'-O0-prototype-'+pv);prior=json.loads((profile/'RESULT.json').read_bytes());br=(E.parent/('m64-'+tag+'-O0-'+bv)/'bundle/BUILD.json').read_bytes()
    assert prior['actual_BUILD_sha256']==science['actual_BUILD_sha256']==public['actual_BUILD_sha256']==H(br)
    assert prior['input_inventory']==item['input_inventory']
    assert prior['actual_source']==('09dd589937d6d937158abf89536519fdc535de9a' if tag=='gwcde' else '2987efa74809b2cea6ef4e32789e85a76fa0791b')
    q['contexts'].append(dict(name=name,role='INHERITED_GENUINE_WINDOWS_O0_B_WITHOUT_REPLAY',actual_model_producer=prior['actual_source'],actual_BUILD_sha256=H(br),original_profile=str(profile),original_profile_sha256=H((profile/'RESULT.json').read_bytes()),accepted_original_raw=selection['raw_B'],accepted_original_public_raw=selection['raw_public']))
    q['inherited_primary_days']+=4;save();print('BOUNDARY64_INHERITED_B',name,flush=True);continue
   build=a.build_root/name;build.mkdir();profile=a.output/(name+'-primary')
   run('mean7_boundary64_feedback.py',['--inputs',inputs,'--reference-work',a.reference_work,'--build',build,'--output',profile,'--optimization',a.optimization],name+'-primary-and-cold',600)
   q['new_primary_days']+=4;q['new_own_cold_windows']+=1;save()
   work=a.build_root/(name+'-readonly');work.mkdir();witness=a.output/(name+'-native')
   run('mean7_boundary64_native_probe.py',['--inputs',inputs,'--reference-work',a.reference_work,'--build',build/'bundle','--profile',profile,'--work',work,'--output',witness],name+'-zero-day-native',180)
   run('mean7_boundary64_native_science.py',['--inputs',inputs,'--build',build/'bundle','--profile',profile,'--witness',witness,'--output',a.output/(name+'-independent-native.json')],name+'-independent-native',90)
   result=json.loads((profile/'RESULT.json').read_bytes());assert result['actual_source']==head
   q['contexts'].append(dict(name=name,role='NEW_SELECTED_C_PRIMARY_COLD_NATIVE_AND_INDEPENDENT_LAWS',actual_model_producer=head,actual_BUILD_sha256=result['actual_BUILD_sha256'],profile=str(profile)));save();print('BOUNDARY64_C_CONTEXT_PASS',a.optimization,name,flush=True)
  assert len(q['contexts'])==40 and q['new_primary_days']+q['inherited_primary_days']==160
  q['status']='FORTY_SELECTED_BOUNDARY64_C_CONTEXTS_LEDGER_NATIVE_POINT_LAWS_AND_EXACT_COLD_PASS_NOT_ADMITTED'
 except Exception as error:q.update(status='FAILED_OR_CENSORED_BOUNDARY64_C_ACTUAL_ROLES_RETAINED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],a.optimization,flush=True)


if __name__=='__main__':main()
