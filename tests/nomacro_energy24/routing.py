"""Literal original Rutter small-flow negatives and one named correction, no periods."""
import argparse,hashlib,json,re,shutil,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));H=lambda b:hashlib.sha256(b).hexdigest()
from tests.nomacro_energy22.partition import query_source,provider
from tests.nomacro_energy22.corrected_partition import observe
from app.soil_energy24.render_interception import source as production
from app.soil_energy24.render_original import transform

DRIVER='''program rutter_routing24
 use iso_fortran_env,only:real64
 use mod_params,only:small
 use mod_energy22_original_meteo,only:ProcessMeteoDT,fl_update_meteo,fprecnosnow, &
  swevap,peva,empreva,ptra,ptra_dry,ptra_wet,eintc,aintc,aintcdt,nraidt,graidt,wfrac
 use atmosphere_interface,only:grai
 use mod_swap_base,only:swrain,swmetdetail
 use mod_irrigation,only:gird,nird,isua
 use plant_interface,only:sw_inter,vcover,sicact,siccap,crsflx_in,crsflx_out
 use variables,only:dt
 implicit none
 integer::j,k
 real(real64)::rains(4),covers(4)
 rains=[.5d0*small,small,nearest(small,1d0),.01d0];covers=[0d0,.25d0,.5d0,1d0]
 do j=1,4
  do k=1,4
   sw_inter=3;swrain=0;swmetdetail=0;fl_update_meteo=.false.;fprecnosnow=1d0
   swevap=0;peva=.03d0;empreva=0d0;dt=.01d0
   grai=rains(j);gird=0d0;isua=0;aintc=0d0;eintc=.1d0
   ptra_dry=.02d0;ptra_wet=.01d0;wfrac=0d0;vcover=covers(k);sicact=0d0;siccap=.001d0
   call ProcessMeteoDT()
   if(crsflx_in/=vcover*grai.or.crsflx_out/=crsflx_in.or.aintcdt/=crsflx_in)error stop 'ACTUAL_RUTTER_OWNER'
   write(*,'(a,3(1x,i0),*(1x,es26.17e3))')'PARTITION22',3,j,k, &
    small,dt,vcover*grai,grai,gird,graidt,aintcdt,nraidt,nird,wfrac,ptra,peva,empreva
  enddo
 enddo
end program
'''
def run(output,opt,provided):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 output.mkdir(exist_ok=False);compiler=Path(shutil.which('gfortran'));original,provenance=provider(output,compiler,provided);query,query_inverse=query_source();prod,prod_inverse=production()
 changes=prod_inverse['parent_instantaneous']['changes']+prod_inverse['changes'];pairs=[(q['old'],q['new'],q['count']) for q in changes]
 corrected,inverse=transform(query,pairs,'The identical production guards in a literal original Rutter query namespace; no routing or Rutter equation replacements')
 (output/'original.f90').write_bytes(query);(output/'corrected.f90').write_bytes(corrected);(output/'driver.f90').write_text(DRIVER)
 flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];commands=[]
 def command(cmd,label):
  commands.append(cmd);q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60);(output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr);assert q.returncode==0,(label,q.stdout,q.stderr);return q.stdout
 inc=['-I',str(output),'-I',str(original/'swap-obj'),'-I',str(original/'ttutil-obj'),'-J',str(output)]
 for name in ('original','driver','corrected'):command([str(compiler),*flags,*inc,'-c',str(output/(name+'.f90'))],'compile-'+name)
 objects=sorted((original/'swap-obj').glob('*.o'));symbols=subprocess.check_output(['nm','-A','--defined-only',*map(str,objects)]).decode();mains={line.rsplit(':',1)[0] for line in symbols.splitlines() if re.search(r'\s[Tt]\s+main$',line)};assert len(mains)==1;objects=[p for p in objects if str(p) not in mains];bodies={}
 for name in ('original','corrected'):
  binary=output/(name+'.exe');command([str(compiler),*flags,*map(str,objects),str(output/(name+'.o')),str(output/'driver.o'),str(original/'ttutil-obj/libttutil.a'),'-o',str(binary)],'link-'+name);bodies[name]=command([str(binary)],'run-'+name)
 reports=observe(bodies['original'],bodies['corrected'],16,7)
 result=dict(status='ACTUAL_RUTTER_ROUTING_ORIGINAL_NEGATIVES_AND_CORRECTION_PASS',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),compiler_sha256=H(compiler.read_bytes()),optimization=opt,controls=16,original_unclosed_roles_preserved=7,original_closed_outputs_byte_exact=9,one_actual_caller_object_linked_to_both=True,original_query_inverse=query_inverse,correction_inverse=inverse,production_correction_inverse=prod_inverse,original_provider=provenance,observations=reports,original_project_periods_executed=0,canonical_admitted=False,excluded_pair_actual_selections=0)
 (output/'COMMANDS.json').write_text(json.dumps(commands,indent=2)+'\n');(output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ('original_query_inverse','correction_inverse','production_correction_inverse','original_provider','observations')}));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--provider-build',type=Path,required=True);a=p.parse_args();run(a.output.resolve(),a.opt,a.provider_build)
