"""Small actual original mean7 numeric closure; zero model periods, not admission."""
from pathlib import Path
from decimal import Decimal,localcontext
import argparse,bisect,hashlib,json,math,os,re,shutil,struct,subprocess,sys,time
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'app/hybrid_water'))
from mean7_table60 import decode
H=lambda b:hashlib.sha256(b).hexdigest()
PROVIDER_SHA='a2f529bc5d69c9e15bdda4c7aeb643a48685b50e10c2c1fce9eb639faf8a2da5'
SOURCES={'arrays.f90':'3e57ad503aee98f86384b41c5fe31facddfb9e11f61e4ce039f270864ffa72bd',
 'variables.f90':'327a064ca74f6c4bebc327a38de367824c7fe535baa1a8611879f9a6a479c856',
 'MOD_Kavg_Szym.f90':'8fbde60630f9af3c49daaf0c07d1ff3c763c730e107e515d3c00ae5f70980a91',
 'functions.f90':'b32dee127747e619cb92965d0473173ec7fd93c56128a0dbd5ebf5942c300527'}
SOURCE_LF={'arrays.f90':'e750e8d1650341b1fbd8516c973d26214d3b8c2c0ae8a9e8ab0cf78b8943d199',
 'variables.f90':'7981e9931f897156658ace79095fa6e9b352d64297bb3fd938b1dceb61252b2b',
 'MOD_Kavg_Szym.f90':'9c0dc1115bab0645337d7e60cd9de59eb5f28f7bb19faa8a0c0acf2261cfedc5',
 'functions.f90':'c33ee3145daf0f0276448433090128104890d2bf5f71d79146d98639e524a661'}


def fixture(log81):
 heads=tuple([0.0]+[-(i/10) for i in range(1,11)]+[-10.0**(i/10) for i in range(1,71)]) if log81 else (-1e6,-1000.,-100.,-10.,-1.,0.,1.)
 n=len(heads)
 # Deliberately nonlinear and nonsymmetric in the two table indices. An
 # affine function of actual heads would conceal a wrong lookup cell.
 values=tuple(10.+.25*b+.001*i*i+.0007*j*j+.00002*i*j+.000001*((i+j)%2)
              for b in range(3) for i in range(n) for j in range(n))
 parts=[struct.pack('<5i',1,2,2,n,log81),struct.pack('<2i',1,2),struct.pack('<2d',5.,15.),struct.pack('<'+str(n)+'d',*heads),struct.pack('<'+str(len(values))+'d',*values)]
 raw=b''.join(struct.pack('<i',len(p))+p+struct.pack('<i',len(p)) for p in parts)
 return raw,decode(raw,expected_layer=(1,2),expected_dz=(5.,15.))


def reference(table,boundary,x,y):
 # Locate by the actual ordered coordinates, independently of the original
 # specialized decimal/logarithmic integer-index formula.
 axis=table.heads
 if table.log81:ordered=tuple(-v for v in axis);xx,yy=-x,-y
 else:ordered=axis;xx,yy=x,y
 i=max(0,min(table.numh-2,bisect.bisect_right(ordered,xx)-1))
 j=max(0,min(table.numh-2,bisect.bisect_right(ordered,yy)-1))
 with localcontext() as ctx:
  ctx.prec=80;D=Decimal.from_float
  t=(D(x)-D(axis[i]))/(D(axis[i+1])-D(axis[i]));u=(D(y)-D(axis[j]))/(D(axis[j+1])-D(axis[j]))
  corners=[table.value(boundary,i,j),table.value(boundary,i+1,j),table.value(boundary,i+1,j+1),table.value(boundary,i,j+1)]
  value=(1-t)*(1-u)*D(corners[0])+t*(1-u)*D(corners[1])+t*u*D(corners[2])+(1-t)*u*D(corners[3])
  scale=max(Decimal(1),abs(value),*(abs(D(v)) for v in corners))*(1+abs(t))*(1+abs(u))
  limit=Decimal(128)*Decimal(2)**-52*scale
 return value,limit


def queries(table):
 axis=table.heads
 # All actual table nodes establish exact file ordering and boundary+1
 # mapping. Interior/cell-edge/extrapolation points discriminate lookup laws.
 q=[(b,x,y,True) for b in range(3) for x in axis for y in axis]
 mids=[x+(y-x)*.37 for x,y in zip(axis,axis[1:])]
 q.extend((b,x,y,False) for b in range(3) for x,y in zip(mids,reversed(mids)))
 q.extend((b,x,axis[len(axis)//2],False) for b in range(3) for x in [axis[0]+(axis[0]-axis[1])*.25,axis[-1]+(axis[-1]-axis[-2])*.25])
 return q


def main():
 p=argparse.ArgumentParser();p.add_argument('--provider',type=Path,required=True);p.add_argument('--build',type=Path,required=True);p.add_argument('--evidence',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--portable-provider-proof',type=Path);a=p.parse_args()
 assert a.build.is_dir() and not list(a.build.iterdir()) and a.evidence.is_dir() and not list(a.evidence.iterdir())
 git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 prepared=(a.provider/'PREPARED.json').read_bytes();prep=json.loads(prepared)
 if a.portable_provider_proof is None:assert H(prepared)==PROVIDER_SHA
 else:
  proof=json.loads(a.portable_provider_proof.read_bytes());assert sys.platform.startswith('linux') and proof['actual_source']==head and proof['actual_PREPARED_sha256']==H(prepared)
  assert proof['status']=='FRESH_LINUX_PROVIDER_EXACT_ORIGINAL_MEAN7_NUMERIC_SOURCE_LF_BINDING_NO_OLD_OBJECT_REUSE' and prep['source_archives']['SWAP.ZIP']=='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
 meta=dict(status='RUNNING_SMALL_ORIGINAL_MEAN7_NUMERIC_A',actual_source=head,optimization=a.optimization,actual_provider_sha256=H(prepared),source_files={},commands=[],tables=[],primary_model_periods=0,full_application_or_restart_qualified=False,original_error_formatting_qualified=False,source_or_HEAD_projected=False,canonical_admission=False)
 report=a.evidence/'RESULT.json'
 def save():report.write_text(json.dumps(meta,indent=2)+'\n',encoding='utf8')
 save()
 def run(cmd,**kwargs):
  started=time.perf_counter()
  try:v=subprocess.run(cmd,capture_output=True,timeout=60,**kwargs)
  except subprocess.TimeoutExpired as error:
   out=error.stdout or b'';err=error.stderr or b'';number=len(meta['commands'])+1
   meta['commands'].append(dict(command=list(map(str,cmd)),returncode=None,seconds=time.perf_counter()-started,wall_censored=True,stdout_sha256=H(out),stderr_sha256=H(err)))
   (a.evidence/(str(number)+'.stdout')).write_bytes(out);(a.evidence/(str(number)+'.stderr')).write_bytes(err);save();raise
  item=dict(command=list(map(str,cmd)),returncode=v.returncode,seconds=time.perf_counter()-started,stdout_sha256=H(v.stdout),stderr_sha256=H(v.stderr));meta['commands'].append(item)
  number=len(meta['commands']);(a.evidence/(str(number)+'.stdout')).write_bytes(v.stdout);(a.evidence/(str(number)+'.stderr')).write_bytes(v.stderr);save();v.check_returncode();return v
 try:
  originals={}
  for name,pin in SOURCES.items():
   raw=(a.provider/'build/swap-selected'/name).read_bytes();assert H(raw)==prep['provider_files']['build/swap-selected/'+name]
   if a.portable_provider_proof is None:assert H(raw)==pin
   else:assert H(raw.replace(b'\r\n',b'\n'))==SOURCE_LF[name] and proof['actual_numeric_sources'][name]['raw_sha256']==H(raw)
   originals[name]=raw
  module=re.search(br'(?ims)^module MOD_grid\r?\n.*?^end module MOD_grid\r?\n',originals['variables.f90']);assert module
  procedure=re.search(br'(?ims)^[ \t]*function hcomean\(.*?^[ \t]*end function hcomean\r?\n',originals['functions.f90']);assert procedure
  selected={'arrays.f90':originals['arrays.f90'],'grid.f90':module.group(),'MOD_Kavg_Szym.f90':originals['MOD_Kavg_Szym.f90'],'hcomean.f90':procedure.group(),'driver.f90':(R/'tests/nomacro_drainage/mean7_table60_driver.f90').read_bytes()}
  for name,raw in selected.items():
   (a.build/name).write_bytes(raw);(a.evidence/name).write_bytes(raw);meta['source_files'][name]=dict(bytes=len(raw),sha256=H(raw))
  compiler=shutil.which('gfortran');assert compiler
  version=run([compiler,'--version']).stdout.decode().splitlines()[0];meta['compiler']=dict(path=compiler,sha256=H(Path(compiler).read_bytes()),version=version)
  # Every source is compiled afresh at the selected optimization. No foreign
  # object/module reuse or copied interpolation formula supplies the result.
  flags=['-'+a.optimization,'-ffp-contract=off','-march=x86-64','-mtune=generic','-fcheck=all','-ffree-line-length-none']
  exe=a.build/('mean7.exe' if os.name=='nt' else 'mean7')
  meta['objects']={};objects=[]
  for name in selected:
   obj=Path(name).with_suffix('.o').name
   run([compiler,*flags,'-c',name,'-o',obj],cwd=a.build)
   meta['objects'][obj]=H((a.build/obj).read_bytes());objects.append(obj)
  run([compiler,*flags,*objects,'-o',str(exe)],cwd=a.build)
  meta['actual_module_files']={p.name:H(p.read_bytes()) for p in a.build.glob('*.mod')}
  meta['compile_link_seconds']=sum(q['seconds'] for q in meta['commands'][1:])
  meta['executable_sha256']=H(exe.read_bytes())
  for log81 in (0,1):
   case=a.evidence/('log81' if log81 else 'ordinary');case.mkdir();raw,table=fixture(log81);(case/'Kavg_Szymkiewicz_0001_0002.unf').write_bytes(raw)
   q=queries(table);inp=''.join(f'{b} {x:.17g} {y:.17g}\n' for b,x,y,_ in q).encode();(case/'queries.txt').write_bytes(inp)
   value=run([str(exe)],cwd=case,input=inp);lines=value.stdout.decode().splitlines();assert len(lines)==len(q);maximum=Decimal(0);nodes=0
   for row,(b,x,y,exact) in zip(lines,q):
    tokens=row.split();assert len(tokens)==4 and int(tokens[0])==b
    bits=[struct.pack('<Q',int(v,16)) for v in tokens[1:]];assert bits[0]==struct.pack('<d',x) and bits[1]==struct.pack('<d',y);actual=struct.unpack('<d',bits[2])[0];assert math.isfinite(actual)
    expected,limit=reference(table,b,x,y);error=abs(Decimal.from_float(actual)-expected);assert error<=limit,(b,x,y,actual,str(expected),str(limit));maximum=max(maximum,error/limit)
    if exact:
     i=table.heads.index(x);j=table.heads.index(y);assert bits[2]==struct.pack('<d',table.value(b,i,j));nodes+=1
   meta['tables'].append(dict(log81=log81,input_sha256=H(raw),input_bytes=len(raw),queries=len(q),exact_all_matrix_nodes=nodes,maximum_error_over_preregistered_conditioned_binary64_limit=str(maximum),actual_native_stdout_sha256=H(value.stdout)));save()
  assert git('rev-parse','HEAD').decode().strip()==head and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
  meta['status']='SMALL_ACTUAL_ORIGINAL_MEAN7_NUMERIC_A_PASS_NOT_DISPATCHED_OR_ADMITTED';save();print(meta['status'],a.optimization,flush=True)
 except subprocess.TimeoutExpired as error:meta.update(status='CENSORED_SMALL_ORIGINAL_MEAN7_A_NO_NUMERIC_PASS_OR_MODEL_RESULT',error=repr(error));save();raise
 except Exception as error:meta.update(status='FAILED_SMALL_ORIGINAL_MEAN7_A_NOT_A_MODEL_RESULT',error=repr(error));save();raise


if __name__=='__main__':main()
