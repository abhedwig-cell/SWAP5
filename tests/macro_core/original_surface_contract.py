"""Original CALCGWL component and one-condition boundary hypothesis, no dynamic model."""
import argparse,json,re,shutil,struct,subprocess
from pathlib import Path
from run import ROOT,FC,command,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--opt',choices=['O0','O2'],required=True)
 for k in('initial','origin','build-dir','result-dir'):p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();d=json.loads(a.initial.read_text());assert d['complete']and d['compiler_sha256']==sha(FC)
 build=a.build_dir.resolve();out=a.result_dir.resolve();build.mkdir(parents=True,exist_ok=False);out.mkdir(parents=True,exist_ok=False)
 for row in d['objects']:assert sha(row['path'])==row['sha256']
 main_src=Path(d['compile'][-1]['argv'][-3]);source=main_src.read_text(encoding='cp1252')
 flags=d['compile'][-1]['argv'][1:-4];flags=[f for f in flags if not f.startswith(('-J','-O'))];flags=['-'+a.opt,'-I'+str(build),*flags,'-J'+str(build)]
 if a.opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
 original=Path(next(row['path']for row in d['objects']if Path(row['path']).name=='calcgwl.o')).parent.parent/'swap-selected/calcgwl.f90'
 assert sha(original)==d['source_proof']['calcgwl.f90'];body=original.read_text(encoding='cp1252');marker='if (i == 0 .OR. TotUndSatVol > CritUndSatVol-1.d-8) then';assert body.count(marker)==1
 hypothesis=body.replace(marker,'if ((i == 0 .AND. .NOT.flsat2) .OR. TotUndSatVol > CritUndSatVol-1.d-8) then').replace('MOD_gwl','MOD_gwl_candidate')
 source=source.replace('use,intrinsic::iso_fortran_env,only:int64','use MOD_gwl,only:calcgwl,no_deltaGWL_warning\nuse MOD_gwl_candidate,only:candidate_calcgwl=>calcgwl,candidate_no_warning=>no_deltaGWL_warning\nuse MOD_MvG,only:watcon\nuse variables,only:ThetaS,NPeGwl,BPeGwl,PeGwl,PeGwl_bot\nuse,intrinsic::iso_fortran_env,only:int64',1)
 begin=source.index('subroutine dump_initialization()');end=source.index('end subroutine',begin)+len('end subroutine')
 routine="""subroutine dump_initialization()
 integer::u,v,i,j
 real(8)::base_head(112),base_theta(112),base_pond,levels(7),deficit,row(12)
 character(1024)::input_path,output_path
 input_path='physical-point.bin';output_path='point-rows.bin'
 open(newunit=u,file=trim(input_path),access='stream',form='unformatted',status='old')
 read(u)base_head,base_theta,base_pond;close(u)
 if(numnod/=112)error stop 'wrong original source grid'
 levels=[base_head(2),-1d-3,-1d-5,-2d-7,-.5d-7,1d-5,1d-3]
 no_deltaGWL_warning=.true.;candidate_no_warning=.true.
 open(newunit=v,file=trim(output_path),access='stream',form='unformatted',status='new')
 do j=1,3
  do i=1,size(levels)
   h(1:112)=base_head;theta(1:112)=base_theta;pond=base_pond
   h(2)=levels(i);theta(2)=watcon(2,h(2))
   if(j==2)then
    h(1)=-.1d0;theta(1)=watcon(1,h(1))
   else if(j==3)then
    h(10)=-1d4;theta(10)=watcon(10,h(10))
   endif
   deficit=sum(max(0d0,ThetaS(2:21)-theta(2:21))*dz(2:21))
   row=0d0;row(1:5)=[real(j,8),h(2),h(1),deficit,CritUndSatVol]
   call calcgwl();row(6:8)=[real(NPeGwl,8),PeGwl,real(BPeGwl,8)]
   call candidate_calcgwl();row(9:11)=[real(NPeGwl,8),PeGwl,real(BPeGwl,8)];row(12)=gwl
   write(v)row
  enddo
 enddo
 close(v)
 write(*,*)'ORIGINAL_CALCGWL_COMPONENT_NO_DYNAMIC_STEP'
end subroutine"""
 source=source[:begin]+routine+source[end:]
 snapshots=[('original-calcgwl.f90',body),('candidate-calcgwl.f90',hypothesis),('surface-component-main.f90',source)]
 r=dict(scope='Original task1initialization then21component point controls. Only originalCALCGWL and caller freshly compiled O0/O2; all other original donor objects remain verified O2. No model period, dynamic step or original-prefix qualification.',optimization=a.opt,compiler_sha256=sha(FC),source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),initial_receipt_sha256=sha(a.initial),origin_sha256=sha(a.origin),original_calcgwl_sha256=sha(original),hypothesis='A saturated cell1discovered below the critical deficit must not be discarded solely because the scan decremented its index to0. Single original condition priority change, explicit component hypothesis only.',compile=[],complete=False)
 def persist():(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
 objects=[]
 for name,text in snapshots:
  f=build/name;f.write_text(text,encoding='cp1252');obj=build/(name+'.o');c=command([FC,*flags,'-c',f,'-o',obj],build,20);r['compile'].append(dict(source=str(f),source_sha256=sha(f),command=c));persist();assert c['returncode']==0,c;objects.append(obj)
 # Initialization donor link order, replacing only main and originalCALCGWL.
 rsp=Path(d['link']['argv'][1][1:]);tokens=[x.strip().strip('"')for x in rsp.read_text().splitlines()];exe=build/'contract.exe'
 linked=[x for x in tokens[:-2]if Path(x).name not in('initial_main.o','calcgwl.o')];lib=linked.pop();newrsp=build/'link.rsp';newrsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"'for x in[*linked,*objects,lib,'-o',exe]))
 r['link']=command([FC,'@'+str(newrsp)],build,20);persist();assert r['link']['returncode']==0,r['link']
 case=Path(d['initialization_only']['argv'][0]).parent/'case';run=build/'case';assert(case/'swap.swp').exists()
 # Original reference input identities only, no historical output copy.
 original_case=original.parent.parent.parent/'distribution/SWAP_4.3.1/cases/3.macroporeflow';shutil.copytree(original_case,run)
 native=a.origin.read_bytes();payload=native[26*8:(26+224)*8]+native[24*8:25*8];packet=out/'physical-point.bin';packet.write_bytes(payload);(run/'physical-point.bin').write_bytes(payload)
 r['run']=command([exe,'./swap.swp'],run,20);persist();assert r['run']['returncode']==0,r['run']
 assert 'ORIGINAL_CALCGWL_COMPONENT_NO_DYNAMIC_STEP'in r['run']['stdout'];(out/'point-rows.bin').write_bytes((run/'point-rows.bin').read_bytes())
 rows=list(struct.iter_unpack('<12d',(out/'point-rows.bin').read_bytes()));assert len(rows)==21
 actual=rows[:7];assert all(x[3]<x[4]for x in actual);assert set(x[5]for x in actual)=={1.,22.};assert all(x[8]==1 for x in actual)
 for x in rows[7:]:assert x[5:8]==x[8:11]
 r.update(complete=True,rows=[list(x)for x in rows],point_rows_sha256=sha(out/'point-rows.bin'),model_periods_launched=0,dynamic_steps_launched=0);persist();print(a.opt,'ORIGINAL_SURFACE_BOUNDARY_COMPONENT_CONTRACT',r['point_rows_sha256'])
if __name__=='__main__':main()
