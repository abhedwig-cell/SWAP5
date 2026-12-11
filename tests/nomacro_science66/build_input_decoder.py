"""Measured literal TTUTIL parser closure, no solver/physics compilation or run."""
import argparse,hashlib,io,json,os,re,shutil,subprocess,time,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='2083ea288626197d2f3f615e3224aa5aa1ec5709'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def code(raw,free=False):
 lines=[]
 for row in raw.decode('cp1252').splitlines():
  if not row.strip() or (row.lstrip().startswith('!') if free else row[0] in 'cC*!'):continue
  body=row if free else row[6:] if len(row)>6 else ''
  if free and lines and lines[-1].rstrip().endswith('&'):lines[-1]=lines[-1].rstrip()[:-1]+' '+body.lstrip().removeprefix('&')
  elif not free and len(row)>5 and row[5] not in ' 0' and lines:lines[-1]+=' '+body
  else:lines.append(body)
 text='\n'.join(lines).lower()
 return re.sub(r'(?ims)^\s*(?:abstract\s+)?interface\b.*?^\s*end\s*interface[^\n]*','',text)
def closure(z):
 sources={n:z.read(n) for n in z.namelist() if n.lower().endswith(('.for','.f90')) and not n.lower().endswith('/rdmodulettutil.f90')};mapping={};texts={n:code(b,n.lower().endswith('.f90')) for n,b in sources.items()};modules={}
 for name,s in texts.items():
  for proc in re.findall(r'(?im)^\s*(?:(?:double\s+precision|real|integer|logical|character(?:\*\d+)?)\s+)?(?:subroutine|function|entry)\s+(\w+)\b',s):
   assert proc not in mapping or mapping[proc]==name,proc
   mapping[proc]=name
  for module in re.findall(r'(?im)^\s*module\s+(?!procedure\b)(\w+)\b',s):
   assert module not in modules,module
   modules[module]=name
 names=set();pending=[mapping['decdou']]
 while pending:
  name=pending.pop()
  if name in names:continue
  names.add(name);s=texts[name]
  for proc in set(re.findall(r'\b(\w+)\s*\(',s)+re.findall(r'\bcall\s+(\w+)\b',s)):
   if proc in mapping and mapping[proc] not in names:pending.append(mapping[proc])
  for module in re.findall(r'(?im)^\s*use\s+(\w+)\b',s):
   if module in modules and modules[module] not in names:pending.append(modules[module])
 assert 1<len(names)<=40,('Unexpected input-decoder closure',sorted(names))
 ordered=[];active=set()
 def visit(name):
  if name in ordered:return
  assert name not in active,('Original module dependency cycle',name)
  active.add(name)
  for module in re.findall(r'(?im)^\s*use\s+(\w+)\b',texts[name]):
   if module in modules and modules[module]!=name:visit(modules[module])
  active.remove(name);ordered.append(name)
 for name in sorted(names):visit(name)
 return {n:sources[n] for n in ordered}
def main(output,opt,token_file):
 actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
 assert ROOT!=output and ROOT not in output.parents
 output.mkdir(exist_ok=False)
 archive_path='reference/swap-4.3.1/source-archives/TTUTIL.ZIP';raw=git('show',BASE+':'+archive_path)
 assert raw==git('show','HEAD:'+archive_path)
 z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None;sources=closure(z)
 # Original include bodies remain byte-identical; only selected real procedures compile.
 for name in z.namelist():
  if name.lower().endswith(('.inc','.gin')):(output/Path(name).name).write_bytes(z.read(name))
 for name,b in sources.items():(output/Path(name).name).write_bytes(b)
 driver=ROOT/'tests/nomacro_science66/input_driver66.f90';fc=Path(shutil.which('gfortran') or 'C:/msys64/ucrt64/bin/gfortran.exe').resolve()
 flags=['-'+opt,'-std=legacy','-ffixed-line-length-none','-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-ffpe-trap=invalid,zero,overflow','-I'+str(output),'-J'+str(output)]
 report=dict(actual_source=actual,compiler=str(fc),compiler_sha256=H(fc.read_bytes()),flags=flags,
  original_archive=dict(source=BASE,path=archive_path,sha256=H(raw)),literal_source_members={n:H(b) for n,b in sources.items()},
  driver_sha256=H(driver.read_bytes()),input_token_sha256=H(token_file.read_bytes()),events=[],status='PARSER_BUILDING',model_executions=0,original_periods_reexecuted=0)
 def save():(output/'BUILD.json').write_text(json.dumps(report,indent=2)+'\n')
 def run(argv,kind,stdin=None):
  start=time.monotonic();index=len(report['events']);save()
  try:r=subprocess.run(list(map(str,argv)),cwd=output,capture_output=True,input=stdin,timeout=20)
  except subprocess.TimeoutExpired as e:
   report['events'].append(dict(kind=kind,argv=list(map(str,argv)),status='CENSORED_TIMEOUT',seconds=time.monotonic()-start));save();raise
  (output/(str(index)+'.stdout')).write_bytes(r.stdout);(output/(str(index)+'.stderr')).write_bytes(r.stderr)
  report['events'].append(dict(kind=kind,argv=list(map(str,argv)),returncode=r.returncode,seconds=time.monotonic()-start));save();r.check_returncode();return r.stdout
 objects=[]
 for i,name in enumerate(sources):
  obj=output/(str(i)+'.o');run([fc,*flags,*(['-ffree-form'] if name.lower().endswith('.f90') else []),'-c',output/Path(name).name,'-o',obj],'original_parser_compile');objects.append(obj)
 obj=output/'driver.o';run([fc,*flags,'-ffree-form','-c',driver,'-o',obj],'driver_compile');objects.append(obj)
 exe=output/'decode66.exe';run([fc,*flags,*objects,'-o',exe],'parser_link')
 body=run([exe],'input_decoder',token_file.read_bytes());(output/'decoded.txt').write_bytes(body)
 report.update(status='LITERAL_ORIGINAL_INPUT_DECODER_EXECUTED',executable_sha256=H(exe.read_bytes()),decoded_sha256=H(body),measured_original_procedure_files=len(sources),parser_executions=1)
 assert actual==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain');save();print(json.dumps({k:v for k,v in report.items() if k not in ['events','literal_source_members']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--tokens',type=Path,required=True);a=p.parse_args();main(a.output.resolve(),a.optimization,a.tokens)
