"""Independent same-height wall quadrature, equilibrium and scalar FD gate."""
import argparse,json,math,subprocess
from pathlib import Path
from run import ROOT,FC,command,sha

def reference(q):
 h,z,dz,mp,cw,cd,m,dm,s,ds,reduction=q
 matrix=h+z;bottom=z-dz/2;top=z+dz/2
 points=sorted(set([bottom,top,*[x for x in (matrix,mp)if bottom<x<top]]))
 out=[];inside=[]
 for low,high in zip(points,points[1:]):
  depth=(low+high)/2;matrix_pressure=matrix-depth;macro_pressure=mp-depth
  rate=0
  if macro_pressure>0:
   delta=macro_pressure-matrix_pressure
   if matrix_pressure<0:rate=max(cw*delta*m,s)
   else:rate=cw*delta
  elif matrix_pressure>0:rate=-cd*matrix_pressure
  weight=(high-low)/dz*reduction
  out.append(max(rate,0)*weight);inside.append(max(-rate,0)*weight)
 return math.fsum(out),math.fsum(inside)

def main():
 p=argparse.ArgumentParser();p.add_argument('--opt',choices=('O0','O2'),required=True)
 for name in ('build-dir','result-dir'):p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();build=a.build_dir.resolve();out=a.result_dir.resolve()
 for path in(build,out):assert ROOT not in path.parents and path!=ROOT;path.mkdir(parents=True,exist_ok=False)
 cases=[];fd=[];limits={};equilibrium=[];ulp_cases=[]
 def add(label,h,z=-1.,dz=2.,mp=-1.25,cw=.02,cd=.03,m=.8,dm=.01,s=.03,ds=-.002,red=.7,valid=True):
  q=[h,z,dz,mp,cw,cd,m,dm,s,ds,red];cases.append(dict(label=label,request=q,expected_valid=valid));return len(cases)-1
 for label,h,mp,s in [('full-unsaturated',-4.,1.,.02),('full-saturated-infiltration',4.,5.,.02),('full-saturated-exfiltration',4.,1.,.02),('empty-saturated-seepage',4.,-3.,.02),('partial-sorptivity',-.4,-1.25,.03),('partial-darcy',-.4,-1.25,0.),('partial-exfiltration',.25,-1.25,.03),('partial-zero-centre-head',0.,-1.25,.03)]:
  base=add(label,h,mp=mp,s=s,ds=0 if s==0 else-.002)
  sides=[]
  for sign in(-1,1):
   q=cases[base]['request'].copy();eps=sign*1e-6;q[0]+=eps;q[6]+=q[7]*eps;q[8]+=q[9]*eps
   cases.append(dict(label=label+'-FD'+str(sign),request=q,expected_valid=True));sides.append(len(cases)-1)
  fd.append((base,*sides))
 equilibrium.append(add('partial-equal-potentials',-.25,s=.5))
 for cells in(2,4,8):
  for j in range(cells):
   z=-(j+.5)*10/cells;equilibrium.append(add('hydrostatic-grid-'+str(cells)+'-'+str(j),-4.25-z,z=z,dz=10/cells,mp=-4.25,s=.5))
 for label,field,centre,h,mp in [('zero-centre-head',0,0.,0.,-1.25),('macro-contact-birth',3,-2.,-.75,-2.),('macro-full-contact',3,0.,1.25,0.),('matrix-unsat-contact-birth',0,-.25,-.25,-1.25)]:
  pairs=[]
  for eps in(1e-2,1e-4,1e-6,1e-8):
   pair=[]
   for sign in(-1,1):
    index=add(label+'-'+str(eps)+'-'+str(sign),h,mp=mp)
    cases[index]['request'][field]=centre+sign*eps;pair.append(index)
   pairs.append((eps,*pair))
  limits[label]=pairs
 # An absolute-level addition can erase these nonzero float64 pressure differences.
 # The fully wetted analytic Darcy oracle does not form the absolute matrix level.
 for z in (-64.,-1024.,-65536.):
  for direction in (-math.inf,math.inf):
   h=math.nextafter(1.,direction);delta=1.-h
   index=add('near-equilibrium-ulp-'+str(z)+'-'+str(direction),h,z=z,dz=1.,mp=z+1.,
             cw=.5,cd=.25,m=1.,dm=0.,s=0.,ds=0.,red=1.)
   ulp_cases.append((index,max(0.,.5*delta),max(0.,-.5*delta)))
   # Also test partial contact: direction must not be erased, including history geometry.
   h=math.nextafter(-.25,direction);delta=-.25-h
   index=add('partial-equilibrium-ulp-'+str(z)+'-'+str(direction),h,z=z,dz=2.,mp=z-.25,
             cw=.5,cd=0.,m=1.,dm=0.,s=0.,ds=0.,red=1.)
   ulp_cases.append((index,max(0.,.5*.375*delta),max(0.,-.5*.375*delta)))
 add('invalid-zero-thickness',0,dz=0,valid=False);add('invalid-negative-conductance',0,cw=-1,valid=False)
 add('invalid-mobility',0,m=1.1,valid=False);add('invalid-flow-reduction',0,red=1.1,valid=False)
 (out/'cases.dat').write_text(str(len(cases))+'\n'+'\n'.join(' '.join(format(v,'.17g')for v in c['request'])for c in cases)+'\n')
 sources=[ROOT/'src/process/macropore/mod_macropore_hydraulic_wall_exchange.f90',ROOT/'tests/macro_core/hydraulic_wall_component.f90']
 flags=['-'+a.opt,'-std=f2008','-ffree-line-length-none','-ffp-contract=off','-march=x86-64','-mtune=generic','-J'+str(build)]
 if a.opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow']
 copied=[]
 for source in sources:
  path=out/source.name;path.write_bytes(source.read_bytes());copied.append(path)
 exe=build/'wall.exe';compiled=command([FC,*flags,*copied,'-o',exe],build,20);assert compiled['returncode']==0,compiled
 run=command([exe],out,20);assert run['returncode']==0,run
 rows=[x.split()for x in run['stdout'].splitlines()if x.startswith('WALL_COMPONENT ')]
 assert len(rows)==len(cases)
 values=[];errors=[]
 for i,(case,row)in enumerate(zip(cases,rows)):
  assert int(row[1])==i+1 and(row[-1]=='T')==case['expected_valid']
  value=list(map(float,row[2:9]));values.append(value)
  if not case['expected_valid']:continue
  expected=reference(case['request']);error=max(abs(value[j]-expected[j])for j in(0,1));errors.append(error)
  assert error<=1e-12,(case['label'],value,expected)
  assert min(value[0:2])>=0 and value[0]*value[1]==0
 for index in equilibrium:assert values[index][0:2]==[0.,0.],cases[index]['label']
 for index,inflow,outflow in ulp_cases:
  # Absolute tolerances would hide the disappearance of these rates.
  for actual,expected in zip(values[index][:2],(inflow,outflow)):
   assert math.isclose(actual,expected,rel_tol=8e-15,abs_tol=0.),(cases[index]['label'],actual,expected)
 fd_errors=[]
 for base,minus,plus in fd:
  numeric=[(values[plus][j]-values[minus][j])/2e-6 for j in(0,1)]
  error=max(abs(numeric[j]-values[base][j+2])for j in(0,1));fd_errors.append(error);assert error<1e-8,(cases[base]['label'],error,numeric,values[base])
 limit_errors={}
 for label,pairs in limits.items():
  differences=[max(abs(values[left][j]-values[right][j])for j in(0,1))for eps,left,right in pairs]
  assert differences[-1]<1e-8 and differences[-1]<differences[0]*1e-4,(label,differences)
  limit_errors[label]=differences
 r=dict(scope='Unwired stateless hydraulic-potential wall component; independent pointwise same-height quadrature, hydrostatic grids, local FD and contact limits only. No runtime/native/application qualification.',optimization=a.opt,compiler_sha256=sha(FC),source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),sources={p.name:sha(p)for p in copied},flags=flags,compile=compiled,run=run,cases=cases,values=values,maximum_independent_quadrature_error=max(errors),maximum_FD_error=max(fd_errors),limit_differences_cm_day=limit_errors,exact_hydrostatic_equilibria=len(equilibrium),ulp_direction_cases=len(ulp_cases),complete=True,production_wired=False,canonical_admitted=False,full_macro_goal_achieved=False)
 (out/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(a.opt,'HYDRAULIC_WALL_COMPONENT_PASS',len(cases),r['maximum_independent_quadrature_error'],r['maximum_FD_error'])
if __name__=='__main__':main()
