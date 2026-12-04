"""Original rain lexical amounts, absolute baseline and origin-aware clock component."""
import argparse,datetime,decimal,json,struct
from pathlib import Path
from run import ROOT,FC,command,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--phase',choices=['before','after'],required=True);p.add_argument('--baseline',type=Path)
 for k in('cache','original-case','build-dir','result-dir'):p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();d=json.loads(a.cache.read_text());assert d.get('build_complete',d['complete'])and d['compiler_sha256']==sha(FC)
 build=a.build_dir.resolve();out=a.result_dir.resolve();build.mkdir(parents=True,exist_ok=False);out.mkdir(parents=True,exist_ok=False)
 flags=[x for x in d['flags']if not x.startswith('-J')];flags=['-I'+str(build),*flags,'-J'+str(build)]
 local=''
 if a.phase=='after':local="""
 call read_swap_detailed_rain_files(paths,35795d0,36275d0,local_series,st,clock_origin_t1900=35795d0)
 if(st/=0)error stop 'local source clock unavailable'
 call local_series%events(e,q,ready);if(.not.ready)error stop 'local events unavailable'
 open(newunit=u,file='local.bin',access='stream',form='unformatted',status='new');write(u)int(size(e),int64),e,q;close(u)
 call local_series%integral(0d0,480d0,amount,st);if(st/=0)error stop 'local integral unavailable'
 write(*,*)'RAIN_LOCAL_TOTAL ',amount
"""
 source="""program rain_clock_component
 use,intrinsic::iso_fortran_env,only:int64,real64
 use mod_swap_detailed_rain_file_adapter
 implicit none
 type(swap_detailed_rain_series_t)::series,local_series
 character(1024)::paths(2)
 real(real64),allocatable::e(:),q(:)
 real(real64)::amount
 integer::st,u
 logical::ready
 call get_command_argument(1,paths(1));call get_command_argument(2,paths(2))
 call read_swap_detailed_rain_files(paths,35795d0,36275d0,series,st)
 if(st/=0)error stop 'absolute source clock unavailable'
 call series%events(e,q,ready);if(.not.ready)error stop 'absolute events unavailable'
 open(newunit=u,file='absolute.bin',access='stream',form='unformatted',status='new');write(u)int(size(e),int64),e,q;close(u)
 call series%integral(35795d0,36275d0,amount,st);if(st/=0)error stop 'absolute integral unavailable'
 write(*,*)'RAIN_ABSOLUTE_TOTAL ',amount
"""+local+'end program\n'
 f=build/'rain_clock_component.f90';f.write_text(source);r=dict(scope='Immutable original rain component only; no hydraulic step/model period. Absolute baseline or origin-aware frame against raw lexical amounts.',phase=a.phase,compiler_sha256=sha(FC),cache_sha256=sha(a.cache),compile=[],complete=False)
 def persist():(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
 objects=[]
 if a.phase=='after':
  weather=next(x for x in d['objects']if x['source']=='src/adapter/mod_swap_daily_weather_file_adapter.f90')
  assert sha(weather['object'])==weather['object_sha256']and sha(ROOT/weather['source'])==weather['source_sha256'];objects.append(weather['object']);r['verified_weather_object']=weather
  label='src/adapter/mod_swap_detailed_rain_file_adapter.f90';snap=build/'mod_swap_detailed_rain_file_adapter.f90';snap.write_bytes((ROOT/label).read_bytes());parser_obj=build/'rain.o'
  c=command([FC,*flags,'-c',snap,'-o',parser_obj],build,20);r['compile'].append(dict(source=str(snap),source_sha256=sha(snap),command=c));persist();assert c['returncode']==0,c;objects.append(parser_obj)
 else:
  for x in d['objects'][:-1]:assert sha(x['object'])==x['object_sha256'];objects.append(x['object'])
 obj=build/'main.o';c=command([FC,*flags,'-c',f,'-o',obj],build,20);r['compile'].append(dict(source=str(f),source_sha256=sha(f),command=c));persist();assert c['returncode']==0,c
 exe=build/'clock.exe';rsp=build/'link.rsp';rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"'for x in[*flags,*objects,obj,'-o',exe]));r['link']=command([FC,'@'+str(rsp)],build,20);persist();assert r['link']['returncode']==0,r['link']
 r['run']=command([exe,a.original_case/'andelst_rain.998',a.original_case/'andelst_rain.999'],out,20);persist();assert r['run']['returncode']==0,r['run']
 if a.phase=='after':
  assert a.baseline and(out/'absolute.bin').read_bytes()==(a.baseline/'absolute.bin').read_bytes()
  b=(out/'local.bin').read_bytes();n=struct.unpack_from('<q',b)[0];e=struct.unpack_from('<'+str(n)+'d',b,8);target=19+.002;assert target in e
  old=(out/'absolute.bin').read_bytes();old_e=struct.unpack_from('<'+str(n)+'d',old,8);index=e.index(target);assert old_e[index]-35795>target
  dec=decimal.Decimal;records=[];base=datetime.date(1998,1,1)
  for name in('andelst_rain.998','andelst_rain.999'):
   for line in(a.original_case/name).read_text().splitlines():
    fields=line.split()
    if len(fields)!=6 or not fields[0].startswith("'"):continue
    day,month,year=map(int,fields[1:4]);clock=dec((datetime.date(year,month,day)-base).days)+dec(fields[4]);records.append((clock,dec(fields[5])*dec('.1')))
  expected=dec(0)
  for (left,_),(right,amount)in zip(records,records[1:]):
   overlap=max(dec(0),min(right,dec(480))-max(left,dec(0)))
   if overlap:expected+=amount*overlap/(right-left)
  total=float(next(l.split()[1]for l in r['run']['stdout'].splitlines()if l.strip().startswith('RAIN_LOCAL_TOTAL ')));assert abs(total-float(expected))<1e-10
  r.update(absolute_baseline_bitexact=True,event_day19_002_exact=True,old_absolute_projected_event_days=old_e[index]-35795,new_local_event_days=e[index],independent_lexical_amount_cm=str(expected),local_integral_cm=total,integral_residual_cm=total-float(expected))
 r.update(complete=True,files={f.name:dict(bytes=f.stat().st_size,sha256=sha(f))for f in out.glob('*.bin')});persist();print(r['phase'],r['complete'],r.get('integral_residual_cm'))
if __name__=='__main__':main()
