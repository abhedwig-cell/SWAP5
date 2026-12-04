"""Original inclusive TEND+1clock and unchanged forcing-prefix component."""
import argparse,datetime,decimal,json,struct
from pathlib import Path
from run import ROOT,FC,command,sha

def main():
 p=argparse.ArgumentParser()
 for k in ('cache','original-case','build-dir','result-dir'):p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();d=json.loads(a.cache.read_text());assert d['build_complete']and d['compiler_sha256']==sha(FC)
 build=a.build_dir.resolve();out=a.result_dir.resolve();build.mkdir(parents=True,exist_ok=False);out.mkdir(parents=True,exist_ok=False)
 flags=['-I'+str(build),*[x for x in d['flags']if not x.startswith('-J')],'-J'+str(build)]
 source='''program inclusive_original_period
 use,intrinsic::iso_fortran_env,only:int64,real64
 use mod_swap_detailed_rain_file_adapter
 implicit none
 type(swap_detailed_rain_series_t)::prior,full
 real(real64),allocatable::ends(:),rates(:),all_ends(:),all_rates(:)
 real(real64)::left,until,rate,total480,total481,finish
 character(1024)::paths(2)
 integer::s,j,u
 logical::ready
 call get_command_argument(1,paths(1));call get_command_argument(2,paths(2))
 call read_swap_detailed_rain_files(paths,35795d0,36275d0,prior,s,clock_origin_t1900=35795d0)
 if(s/=0)error stop 'old480source frame'
 call read_swap_detailed_rain_files(paths,35795d0,36276d0,full,s,clock_origin_t1900=35795d0)
 if(s/=0)error stop 'inclusive481source frame'
 call prior%events(ends,rates,ready);if(.not.ready)error stop 'old events'
 left=0d0
 do j=1,size(ends)
   if(left>=480d0)exit
   finish=min(480d0,ends(j))
   call full%segment(left,finish,until,rate,s)
   if(s/=0.or.until/=finish.or.rate/=rates(j))error stop 'prior forcing prefix changed'
   left=finish
 enddo
 if(left/=480d0)error stop 'old endpoint'
 call full%integral(0d0,480d0,total480,s);if(s/=0)error stop 'old prefix integral'
 call full%integral(0d0,481d0,total481,s);if(s/=0)error stop 'full integral'
 call full%events(all_ends,all_rates,ready);if(.not.ready)error stop 'full events'
 open(newunit=u,file='inclusive-rain.bin',access='stream',form='unformatted',status='new')
 write(u)int(size(all_ends),int64),all_ends,all_rates;close(u)
 write(*,*)'INCLUSIVE_ORIGINAL_PERIOD ',left,all_ends(size(all_ends)),total480,total481,size(ends),size(all_ends)
end program
'''
 f=build/'inclusive_original_period.f90';f.write_text(source);objects=[]
 for name in ('src/adapter/mod_swap_daily_weather_file_adapter.f90','src/adapter/mod_swap_detailed_rain_file_adapter.f90'):
  row=next(x for x in d['objects']if x['source']==name);assert sha(ROOT/name)==row['source_sha256']and sha(row['object'])==row['object_sha256'];objects.append(row['object'])
 r=dict(scope='Independent original calendar TENDinclusive and rainfall component; no model period or hydraulic solve.',compiler_sha256=sha(FC),source_sha256=sha(f),cache_sha256=sha(a.cache),compile=command([FC,*flags,'-c',f,'-o',build/'main.o'],build,20),complete=False)
 def persist():(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
 persist();assert r['compile']['returncode']==0,r['compile'];exe=build/'inclusive.exe';rsp=build/'link.rsp';rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"'for x in [*flags,*objects,build/'main.o','-o',exe]))
 r['link']=command([FC,'@'+str(rsp)],build,20);persist();assert r['link']['returncode']==0
 r['run']=command([exe,a.original_case/'andelst_rain.998',a.original_case/'andelst_rain.999'],out,20);persist();assert r['run']['returncode']==0,r['run']
 fields=next(x.split()for x in r['run']['stdout'].splitlines()if 'INCLUSIVE_ORIGINAL_PERIOD' in x);total=float(fields[4])
 dec=decimal.Decimal;records=[];base=datetime.date(1998,1,1)
 for name in('andelst_rain.998','andelst_rain.999'):
  for line in(a.original_case/name).read_text().splitlines():
   v=line.split()
   if len(v)!=6 or not v[0].startswith("'"):continue
   date=datetime.date(int(v[3]),int(v[2]),int(v[1]));records.append((dec((date-base).days)+dec(v[4]),dec(v[5])*dec('.1')))
 expected=dec(0)
 for (left,_),(right,amount)in zip(records,records[1:]):
  overlap=max(dec(0),min(right,dec(481))-max(left,dec(0)))
  if overlap:expected+=amount*overlap/(right-left)
 assert abs(total-float(expected))<1e-10
 assert(datetime.date(1999,4,26)-base).days+1==481
 (out/'inclusive_original_period.f90').write_bytes(f.read_bytes())
 r.update(complete=True,original_inclusive_days=481,prior480forcing_prefix_bitexact=True,independent_lexical_rain_cm=str(expected),integrated_rain_cm=total,integral_residual_cm=total-float(expected),native_rain_sha256=sha(out/'inclusive-rain.bin'));persist();print(r['original_inclusive_days'],r['prior480forcing_prefix_bitexact'],r['integral_residual_cm'])
if __name__=='__main__':main()
