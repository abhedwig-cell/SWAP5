"""Frozen existing native fixtures: old default/current/default-vs-local word parity."""
import argparse,hashlib,importlib.util,json,re,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
REFERENCE='39799f7e3ab'
DRIVERS=('caloric_surface_driver','transfer_phase_driver','clear_surface_driver')
def sha(b):return hashlib.sha256(b).hexdigest()
def split_fields(s):
 return re.split(r',(?=(?:[^()]*\([^()]*\))*[^()]*$)',s)
def comparison_module(paths):
 registry={}
 for p in paths:
  lines=p.read_text().splitlines();i=0
  while i<len(lines):
   m=re.match(r'\s*type\s*(?:,[^:]+)?::\s*(\w+)\s*$',lines[i],re.I)
   if not m:i+=1;continue
   body=[];i+=1
   while i<len(lines) and not re.match(r'\s*end\s*type',lines[i],re.I):body.append(lines[i]);i+=1
   registry[m[1].lower()]=body;i+=1
 code=['module mod_surface_word_compare',' use iso_fortran_env,only:int64',' use mod_b2_shared_surface_energy,only:b2_surface_result_t',
  ' implicit none','contains',' subroutine assert_surface_words(a,b)',' type(b2_surface_result_t),intent(in)::a,b']
 checks=0
 def walk(typ,prefix=''):
  nonlocal checks
  for line in registry[typ.lower()]:
   line=line.split('!')[0]
   if '::' not in line:continue
   decl,fields=line.split('::',1);decl=decl.strip().lower()
   if not decl.startswith(('real','integer','logical','character','type(')):continue
   for field in split_fields(fields):
    field=field.split('=')[0].strip();m=re.match(r'(\w+)(\(.*\))?$',field)
    if not m:raise RuntimeError('Unparsed native result declaration '+line)
    path=prefix+m[1];aa='a%'+path;bb='b%'+path;array=m[2] is not None
    if decl.startswith('type('):walk(re.search(r'type\((\w+)\)',decl)[1],path+'%');continue
    checks+=1;label=path
    if 'allocatable' in decl:
     code.append(f" if(allocated({aa}).neqv.allocated({bb}))error stop 'allocated {label}'")
     code.append(f' if(allocated({aa}))then')
    if array:code.append(f" if(any(shape({aa})/=shape({bb})))error stop 'shape {label}'")
    if decl.startswith('real'):
     n=f'size({aa})' if array else '1'
     code.append(f" if(any(transfer({aa},[0_int64],{n})/=transfer({bb},[0_int64],{n})))error stop 'words {label}'")
    elif decl.startswith('logical'):
     expr=f'{aa}.neqv.{bb}';code.append(f" if({'any('+expr+')' if array else expr})error stop 'logical {label}'")
    else:
     expr=f'{aa}/={bb}';code.append(f" if({'any('+expr+')' if array else expr})error stop 'value {label}'")
    if 'allocatable' in decl:code.append(' endif')
 walk('b2_surface_result_t');code+=[' end subroutine','end module']
 return '\n'.join(code)+'\n',checks
def paired_driver(raw):
 text=re.sub(r'&\s*\n\s*','',raw.decode())
 text=text.replace(' implicit none',' use mod_surface_word_compare,only:assert_surface_words\n implicit none\n type(b2_surface_request_t)::geometry_request\n type(b2_surface_result_t)::geometry_paired',1)
 calls=0
 def replace(m):
  nonlocal calls
  args=m[1].split(',');req=args[0].strip();result=args[1].strip();calls+=1
  # Remaining optional actual expressions are kept exactly as in the fixture.
  tail=','.join(args[2:]);tail=','+tail if tail else ''
  return m[0]+f'\n geometry_request={req}\n geometry_request%prepare_transfer_geometry=.true.\n call trial_b2_shared_surface(geometry_request,geometry_paired{tail})\n call assert_surface_words({result},geometry_paired)'
 text=re.sub(r'call trial_b2_shared_surface\(([^\n]*?)\)',replace,text,flags=re.I)
 if 'program transfer_phase_driver' in text.lower():
  text=text.replace(' use mod_surface_word_compare,only:assert_surface_words',
   ' use mod_b2_atmospheric_transfer,only:b2_transfer_geometry_t,prepare_b2_transfer_geometry,B2_TRANSFER_OK\n use mod_surface_word_compare,only:assert_surface_words',1)
  text=text.replace(' type(b2_surface_result_t)::geometry_paired',
   ' type(b2_surface_result_t)::geometry_paired,geometry_failure,geometry_repeated\n type(b2_transfer_geometry_t)::failed_geometry\n integer::geometry_status',1)
  fallback='''
 ! Explicit constructor failure must run the same original unprepared refusal.
 geometry_request=r;geometry_request%transfer_parameters%wind_m_s=0
 call prepare_b2_transfer_geometry(geometry_request%transfer_parameters,failed_geometry,geometry_status)
 if(geometry_status==B2_TRANSFER_OK)error stop 'fixture needs constructor refusal'
 call trial_b2_shared_surface(geometry_request,geometry_failure)
 geometry_request%prepare_transfer_geometry=.true.
 call trial_b2_shared_surface(geometry_request,geometry_paired)
 if(geometry_failure%produced.or.geometry_paired%produced)error stop 'invalid wind accepted'
 call assert_surface_words(geometry_failure,geometry_paired)
 ! A discarded/failed numerical request cannot poison later valid trials.
 geometry_request=r;geometry_request%prepare_transfer_geometry=.true.
 call trial_b2_shared_surface(r,geometry_repeated)
 call trial_b2_shared_surface(geometry_request,geometry_paired)
 call assert_surface_words(geometry_repeated,geometry_paired)
 if(.not.geometry_paired%produced)error stop 'valid retry after failed preparation'
'''
  index=text.lower().rindex('end program');text=text[:index]+fallback+text[index:]
 return text.encode(),calls
def run(output,opt,drivers=None,paired_only=False):
 output.mkdir(parents=True,exist_ok=True)
 spec=importlib.util.spec_from_file_location('deps',ROOT/'tests/support/augment_bartholomeus_backend_sources.py')
 deps=importlib.util.module_from_spec(spec);spec.loader.exec_module(deps)
 old_shared=subprocess.check_output(['git','show',REFERENCE+':src/process/mod_b2_shared_surface_energy.f90'],cwd=ROOT)
 reports=[]
 selected=drivers or DRIVERS
 for driver in selected:
  paths,_=deps.strict_closure(ROOT,['tests/b2-native/'+driver+'.f90']);helper,checks=comparison_module(paths)
  raw=(ROOT/'tests/b2-native'/(driver+'.f90')).read_bytes();paired,calls=paired_driver(raw);modes={}
  for mode in ('reference','default','paired'):
   out=output/driver/mode;out.mkdir(parents=True,exist_ok=True);files=[];hashes={}
   if paired_only and mode!='paired':
    record=json.loads((out/'receipt.json').read_text());assert record['status']=='PASS'
    for p in paths:
     name=p.relative_to(ROOT).as_posix();data=p.read_bytes()
     if name=='src/process/mod_b2_shared_surface_energy.f90' and mode=='reference':data=old_shared
     assert record['source_sha256'][name]==sha(data),'Changed reused native dependency '+name
    assert sha((out/'fixture.exe').read_bytes())==record['exe_sha256']
    modes[mode]=record;continue
   for i,p in enumerate(paths):
    data=p.read_bytes();name=p.relative_to(ROOT).as_posix()
    if name=='src/process/mod_b2_shared_surface_energy.f90' and mode=='reference':data=old_shared
    if p.name==driver+'.f90':
     if mode=='paired':
      h=out/'word_compare.f90';h.write_text(helper);files.append(str(h));hashes[h.name]=sha(h.read_bytes());data=paired
    q=out/f's{i:03}.f90';q.write_bytes(data);files.append(str(q));hashes[name]=sha(data)
   exe=out/'fixture.exe';cmd=['gfortran','-'+opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-fcheck=all',
    '-ffpe-trap=invalid,zero,overflow',*files,'-o',str(exe)]
   record={'command':cmd,'source_sha256':hashes,'status':'BUILDING'}
   def save():(out/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
   save();start=time.perf_counter();b=subprocess.run(cmd,cwd=out,capture_output=True,text=True)
   record.update(compile_s=time.perf_counter()-start,compile_returncode=b.returncode,compile_stderr=b.stderr);save()
   if b.returncode:raise RuntimeError(b.stderr)
   start=time.perf_counter();q=subprocess.run([str(exe)],cwd=out,capture_output=True,text=True,timeout=120)
   record.update(native_s=time.perf_counter()-start,returncode=q.returncode,stdout=q.stdout,stderr=q.stderr,exe_sha256=sha(exe.read_bytes()))
   record['status']='PASS' if q.returncode==0 and '=PASS' in q.stdout else 'FAIL';save()
   if record['status']!='PASS':raise RuntimeError(q.stdout+q.stderr)
   modes[mode]=record
  # Ignore ONLY the two CPU times, retaining the same row's physical defects
  # and probe counts as part of the exact prior-default comparison.
  def physical(s):
   lines=[]
   for line in s.splitlines():
    if line.strip().startswith('REDUCED_COMPARISON '):
     words=line.split();words[3:5]=['CPU_REFERENCE','CPU_INTERPOLATED'];line=' '.join(words)
    lines.append(line)
   return lines
  assert physical(modes['reference']['stdout'])==physical(modes['default']['stdout'])==physical(modes['paired']['stdout'])
  reports.append({'driver':driver,'native_result_fields_compared_per_call':checks,'instrumented_call_sites':calls,
   'old_default_and_opt_in_physical_stdout_word_exact':True,'modes':modes})
  (output/'proof.json').write_text(json.dumps({'scope':'NATIVE_COMPONENT_CALORIC_WORD_PARITY_NOT_FULL_MODEL_SPEEDUP','opt':opt,
   'old_shared_reference':REFERENCE,'status':'PASS' if len(reports)==len(selected) else 'RUNNING','reports':reports},indent=2)+'\n')
  print(opt,driver,'PASS',checks,'native result fields',calls,'paired sites',flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--opt',choices=['O0','O2'],required=True)
 p.add_argument('--driver',choices=DRIVERS,action='append')
 p.add_argument('--paired-only',action='store_true',help='Reuse byte-verified previous reference/default executables and receipts')
 a=p.parse_args();run(a.output.resolve(),a.opt,a.driver,a.paired_only)
