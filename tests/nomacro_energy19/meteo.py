"""Compile literal original Penmon/astro/raero and exact constants, no providers."""
import argparse,hashlib,importlib.util,io,json,re,shutil,subprocess,time,zipfile
from decimal import Decimal as D,localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='bdd2eb5179b67fb511989d2b2fbab91e099b26d9';H=lambda b:hashlib.sha256(b).hexdigest()
def blob(ref,path):return subprocess.check_output(['git','cat-file','blob',ref+':'+path],cwd=ROOT)
def original():
 raw=blob(BASE,'reference/swap-4.3.1/source-archives/SWAP.ZIP');assert H(raw)=='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
 z=zipfile.ZipFile(io.BytesIO(raw));member=z.read('SWAP/MOD_meteo.f90');text=member.decode().replace('\r\n','\n');cuts={}
 for name,startpat,endpat in [('astro',r'^   subroutine astro\(',r'^   end subroutine astro'),('penmon',r'^   subroutine penmon \(',r'^   end subroutine\s*$'),('raero',r'^   function raero\(',r'^   end function\s*$')]:
  a=re.search(startpat,text,re.M).start();end=re.search(endpat,text[a:],re.M);b=a+end.end();cuts[name]=text[a:b]+'\n'
 # Minimal test input containers only: no scientific calculation is stubbed.
 # Every three executed scientific bodies and constants are actual original.
 constants={}
 for module,membername,names in [('MOD_params','SWAP/params.f90',['small','vlarge']),('parameters','SWAP/variables.f90',['pi','radial'])]:
  lines=z.read(membername).decode().splitlines();decl=[]
  for name in names:
   candidates=[l for l in lines if re.search(r'::\s*'+name+r'\s*=',l,re.I)];assert len(candidates)==1;candidates[0]=candidates[0].strip();decl.extend(candidates)
  constants[module]=dict(member=membername,sha256=H(z.read(membername)),declarations=decl)
 modules=''
 for module,q in constants.items():modules+='module '+module+'\n'+ '\n'.join(q['declarations'])+'\nend module\n'
 modules+='module plant_interface\nlogical::fl_cropemergence\ninteger::swcf\nreal(8)::ch,albedo,rsc,rsw,lai\nend module\n'
 declarations='''module original_penman19
 implicit none
 real(8)::lat,alt,altw,alth,fwind,angstroma,angstromb,tav,rad,tmn,tmx,hum,win,long,long_tz
 real(8)::es0,et0,ew0,ep0,original_raw19(3)=0d0,original_net19(3)=0d0,original_contact19(3)=0d0
 integer::swmetdetail,n_metdetail,i_metdetail,swdivide
contains
'''
 anchor='         ! effective leaf area index\n';capture='''         original_raw19=[rns-rnl,rnc-rnl,rnp-rnl]*1d6
         original_net19=original_raw19*[1d0-vcover,vcover,1d0-vcover]
         original_contact19=rho*cp*1000d0/[ras,rac,ras]
'''
 assert cuts['penmon'].count(anchor)==1
 probed=cuts['penmon'].replace(anchor,capture+anchor,1);assert probed.replace(capture,'',1)==cuts['penmon']
 body=modules+declarations+cuts['astro']+probed+cuts['raero']+'end module\n'
 identity=dict(archive_sha256=H(raw),member_sha256=H(member),scientific_bodies={n:dict(sha256=H(s.encode()),body=s) for n,s in cuts.items()},constants=constants,whole_selected_bodies_inverse=True,physical_statement_changes=0,read_only_capture=capture,test_input_containers_have_no_scientific_equations=True,compiled_original_scientific_routines=3,original_daily_PMDIRECT_only=True)
 return body,identity
def observe(body):
 rows=iter(body.decode().splitlines());reports=[]
 with localcontext() as c:
  c.prec=100;ex=D.from_float
  for k in range(1,11):
   header=next(rows).split();assert header[:2]==['PARTITION',str(k)];available=header[2]=='T';f=float(header[3]);q=list(map(float,next(rows).split()));old=list(map(float,next(rows).split()));assert len(q)==10 and len(old)==9 and available==(k<=5)
   if available:
    for a,b in zip(q[:9],old):assert abs(ex(a)-ex(b))<=D(128)*D(2)**-52*max(D(1),abs(ex(b)))
    for a,raw,area in zip(q[3:6],q[:3],[1.-f,f,1.-f]):assert abs(ex(a)-ex(raw)*ex(area))<=D(128)*D(2)**-52*max(D(1),abs(ex(a)))
    assert q[6]==q[8] and all(x>0 for x in q[6:9])
    # Actual no-shortwave control has equal soil/pond optics; never invent Q.
    assert q[5]>=q[3] and ((q[5]>q[3])==(q[2]>q[0]))
   else:assert q==[0.]*10
   reports.append(dict(case=k,available=available,cover=f,current=q,actual_original=old if available else None))
  assert next(rows,None) is None
 return reports
def run(output,opt):
 output.mkdir(exist_ok=False);start=time.monotonic();compiler=Path(shutil.which('gfortran'));flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];commands=[]
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 spec=importlib.util.spec_from_file_location('pm_inverse',ROOT/'tests/nomacro_energy19/render_pmdirect.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p);rendered,inverse=p.render()
 path='src/process/mod_pmdirect_swetr0_process.f90';assert (ROOT/path).read_bytes().replace(b'\r\n',b'\n')==rendered
 source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip();original_body,identity=original();(output/'original_penman19.f90').write_text(original_body,encoding='utf8');(output/'ORIGINAL_SOURCE.json').write_text(json.dumps(identity,indent=2)+'\n',encoding='utf8')
 (output/'PRODUCER.json').write_text(json.dumps(dict(actual_source=source,compiler_sha256=H(compiler.read_bytes()),optimization=opt,production_source_sha256=H(blob(source,path))),indent=2)+'\n',encoding='utf8')
 driver=(ROOT/'tests/nomacro_energy19/meteo_driver.f90').read_text(encoding='utf8');old_driver=re.sub(r'  ! QUERY19_BEGIN.*?  ! QUERY19_END\n','',driver,flags=re.S)
 old_driver=re.sub(r' use original_penman19,only:.*? use plant_interface,only:.*?\n','',old_driver,flags=re.S)
 baseline=output/'baseline';baseline.mkdir();(baseline/'mod_pmdirect_swetr0_process.f90').write_bytes(blob(BASE,path));(baseline/'old_caller.f90').write_text(old_driver,encoding='utf8')
 def command(cmd,cwd,label):
  commands.append(cmd);(output/'COMMANDS.json').write_text(json.dumps(commands,indent=2)+'\n',encoding='utf8');q=subprocess.run(cmd,cwd=cwd,capture_output=True,timeout=40);(cwd/(label+'.stdout')).write_bytes(q.stdout);(cwd/(label+'.stderr')).write_bytes(q.stderr);assert q.returncode==0,(label,q.stdout,q.stderr)
 command([str(compiler),*flags,'-J',str(baseline),'-c',str(baseline/'mod_pmdirect_swetr0_process.f90')],baseline,'old-production')
 command([str(compiler),'-O0',*flags[1:],'-I',str(baseline),'-c',str(baseline/'old_caller.f90')],baseline,'old-caller')
 binary=baseline/'driver.exe';command([str(compiler),*flags,str(baseline/'old_caller.o'),str(baseline/'mod_pmdirect_swetr0_process.o'),'-o',str(binary)],baseline,'old-link');command([str(binary)],baseline,'old-run')
 command([str(compiler),*flags,'-J',str(output),'-c',str(ROOT/path)],output,'new-production')
 replacement=output/'replacement';replacement.mkdir();binary=replacement/'driver.exe'
 command([str(compiler),*flags,str(baseline/'old_caller.o'),str(output/'mod_pmdirect_swetr0_process.o'),'-o',str(binary)],replacement,'replacement-link');command([str(binary)],replacement,'replacement-run')
 assert (baseline/'PUBLIC_RESULTS.bin').read_bytes()==(replacement/'PUBLIC_RESULTS.bin').read_bytes()
 command([str(compiler),*flags,'-J',str(output),'-c',str(output/'original_penman19.f90')],output,'actual-original')
 binary=output/'query.exe';command([str(compiler),'-O0',*flags[1:],'-I',str(output),str(ROOT/'tests/nomacro_energy19/meteo_driver.f90'),str(output/'mod_pmdirect_swetr0_process.o'),str(output/'original_penman19.o'),'-o',str(binary)],output,'query-link');command([str(binary)],output,'query-run')
 assert (baseline/'PUBLIC_RESULTS.bin').read_bytes()==(output/'PUBLIC_RESULTS.bin').read_bytes()
 reports=observe((output/'query-run.stdout').read_bytes())
 result=dict(status='ACTUAL_ORIGINAL_DAILY_CANOPY_PARTITION_AND_UNCHANGED_OLD_CALLER_ABI_PASS',actual_source=source,optimization=opt,compiler_sha256=H(compiler.read_bytes()),compiler_version=subprocess.check_output([str(compiler),'--version']).decode().splitlines()[0],commands=commands,source_inverse=inverse,original_source=identity,observations=reports,original_comparisons=5,unavailable_query_cases=5,old_compiled_caller_cases=10,old_public_entries_per_case=3,old_caller_object_sha256=H((baseline/'old_caller.o').read_bytes()),full_public_result_sha256=H((baseline/'PUBLIC_RESULTS.bin').read_bytes()),old_public_layouts_and_signatures_unchanged=True,original_model_periods_repeated=0,whole_crop_energy_qualified=False,whole_SWAP_energy_qualified=False,canonical_admitted=False,excluded_pair_actual_selections=0,excluded_pair_negative_selections=0,wall_seconds=time.monotonic()-start)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k not in ('commands','observations','source_inverse','original_source')}));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)
