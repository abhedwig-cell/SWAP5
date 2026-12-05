"""Read-only actual-profile CALCGWL topology limit; no hydraulic integration."""
import argparse,json,struct,zlib
from pathlib import Path
from run import ROOT,FC,command,sha

def reference(z,d,h,pond):
 if h[-1]<0:return None,0
 negative=[i for i in range(len(h)-1)if h[i]<0]
 if not negative:return (min(z[0]+h[0],pond)if h[0]>0 and pond<1e-8 else pond if h[0]>0 else 0),0
 k=negative[-1]
 return z[k+1]+h[k+1]*d[k+1]/(h[k+1]-h[k]),k+1

def main():
 p=argparse.ArgumentParser()
 for k in ('origin','initial','original-source','build-dir','result-dir'):p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--node',type=int,required=True);p.add_argument('--opt',choices=('O0','O2'),required=True)
 a=p.parse_args();b=a.build_dir.resolve();out=a.result_dir.resolve()
 for x in(b,out):assert x!=ROOT and ROOT not in x.parents;x.mkdir(parents=True,exist_ok=False)
 raw=a.origin.read_bytes();assert zlib.crc32(raw[:-4])==struct.unpack('<I',raw[-4:])[0]
 words=struct.unpack('<'+'q'*((len(raw)-4)//8),raw[:-4]);n=words[13];assert n==112 and words[3]==509701
 h=list(struct.unpack_from('<'+str(n)+'d',raw,26*8));pond=struct.unpack_from('<d',raw,24*8)[0]
 initial=json.loads(a.initial.read_text());packet=a.initial.parent/'initial-context.bin';data=packet.read_bytes()
 fields={x['name']:x for x in initial['schema']}
 z=struct.unpack_from('<'+str(n)+'d',data,fields['z']['offset']);d=struct.unpack_from('<'+str(n)+'d',data,fields['distance']['offset'])
 assert 1<a.node<n and h[a.node-2]>0 and h[a.node]>0
 source=ROOT/'src/solver/mod_b111_profile_groundwater_projection.f90'
 snapshot=b/source.name;snapshot.write_bytes(source.read_bytes())
 (out/'profile.bin').write_bytes(struct.pack('<'+'d'*(3*n+1),*z,*d,*h,pond))
 probe=b/'probe.f90';probe.write_text('''program probe
 use iso_fortran_env,only:real64
 use mod_b111_profile_groundwater_projection
 implicit none
 real(real64)::z(112),d(112),h(112),pond,eps
 type(b111_profile_groundwater_projection_t)::r
 integer::u,j,k,node,side
 character(40)::arg
 call get_command_argument(1,arg);read(arg,*)node
 open(newunit=u,file='profile.bin',access='stream',form='unformatted',status='old')
 read(u)z,d,h,pond
 close(u)
 do j=2,8,2
  eps=10d0**(-j)
  do side=-1,1,2
   h(node)=side*eps
   call evaluate_b111_profile_groundwater_projection(z,d,h,pond,r)
   if(.not.r%valid.or..not.r%level_present)error stop 'projection missing'
   write(*,*)'GWL_TOPOLOGY_LIMIT ',eps,side,r%crossing_lower_node,r%level_cm
  enddo
 enddo
end program
''')
 flags=['-'+a.opt,'-std=f2008','-I'+str(b),'-J'+str(b)]
 if a.opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow']
 exe=b/'probe.exe';compile=command([FC,*flags,snapshot,probe,'-o',exe],b,20);assert compile['returncode']==0,compile
 run=command([exe,a.node],out,20);assert run['returncode']==0,run
 rows=[]
 for line in run['stdout'].splitlines():
  if not line.strip().startswith('GWL_TOPOLOGY_LIMIT '):continue
  _,eps,side,k,level=line.split();eps=float(eps);side=int(side);k=int(k);level=float(level)
  trial=h.copy();trial[a.node-1]=side*eps;expected,lower=reference(z,d,trial,pond)
  assert expected is not None and abs(level-expected)<1e-12 and k==lower
  rows.append(dict(epsilon_cm=eps,side=side,crossing_lower_node=k,groundwater_cm=level))
 assert len(rows)==8
 jumps=[abs(rows[j]['groundwater_cm']-rows[j+1]['groundwater_cm'])for j in range(0,8,2)]
 assert jumps[-1]>1 and abs(jumps[-1]-jumps[-2])<1e-4
 assert a.origin.read_bytes()==raw
 r=dict(scope='Read-only actual profile with signed head perturbation at the selected disappearing unsaturated gap; no hydraulic step, no owner mutation, no physical repair qualification.',optimization=a.opt,origin_sha256=sha(a.origin),initial_sha256=sha(a.initial),original_calcgwl_sha256=sha(a.original_source),projection_sha256=sha(source),probe_sha256=sha(probe),compiler_sha256=sha(FC),compile=compile,run=run,rows=rows,jumps_cm=jumps,smallest_pressure_difference_cm=2e-8,independent_literal_option1_exact=True,complete=True,physical_correction_qualified=False,canonical_admitted=False,full_macro_goal_achieved=False)
 (out/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(a.opt,'CALCGWL_DISCONTINUOUS_DERIVED_COORDINATE_CONFIRMED',jumps[-1])
if __name__=='__main__':main()
