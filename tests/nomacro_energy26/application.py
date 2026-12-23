"""One new manufactured crop-loss period; original case/proof not replayed."""
import argparse,json,re,shutil,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy26 import original_project as model

def prepare(output,prior):
 output.mkdir(exist_ok=False);case=output/'case';shutil.copytree(prior/'case',case)
 before=dict(model.inputs.inventory(case));p=case/'swap.swp';s=p.read_text(encoding='cp1252')
 assert s.count('TEND = 2002-05-04')==1 and s.count('2002-10-15')==1
 s=s.replace('TEND = 2002-05-04','TEND = 2002-05-05').replace('2002-10-15','2002-05-03');p.write_text(s,encoding='cp1252')
 p=case/'maize.crp';s=p.read_text(encoding='cp1252')
 for key,old,new in [('IDEV','2','1'),('LCC','170','4')]:
  s,n=re.subn(r'(?mi)^([ \t]*'+key+r'[ \t]*=[ \t]*)'+old+r'(?=[ \t!\r\n])',lambda m:m[1]+new,s);assert n==1
 s,n=re.subn(r'(?mi)^([ \t]*LAITB[ \t]*=[^\r\n]*\n)[\s\S]*?(?=\* End of table)',lambda m:m[1]+' 0.0 2.0\n 0.5 2.0\n 1.0 1.0\n 1.5 0.5\n 2.0 0.5\n',s);assert n==1
 p.write_text(s,encoding='cp1252');p=case/'283.met';lines=p.read_text(encoding='cp1252').splitlines();changes=0
 for i,line in enumerate(lines):
  row=line.split(',')
  if len(row)==12 and row[3]=='2002' and row[2]=='05' and row[1] in ('01','02','03','04'):
   row[4:12]=['1000.0' if row[1] in ('02','03') else '18000.0','10.0','22.0','1.4','2.0','5.000' if row[1] in ('02','03') else '0.000','2.0','0.000'];lines[i]=','.join(row);changes+=1
 assert changes==4;p.write_text('\n'.join(lines)+'\n',encoding='cp1252')
 forcing=output/'energy26.dat';forcing.write_text('ENERGY26_FINITE_RUTTER_LIQUID_EXPORT_SIMPLE_CROP_V1\n0\n15 12 10 8 7 9\n15 8\n0 80\n18\nLIQUID_EXPORT\n',encoding='ascii')
 model.preflight(case,forcing);after=dict(model.inputs.inventory(case))
 assert {n for n in before if before[n]!=after[n]}=={'swap.swp','maize.crp','283.met'}
 roles=dict(role='Manufactured four-day warm crop-loss carrier, not historical/field calibration',original_E24_inputs=before,new_inputs=after,changes='TEND May5; harvest May3; explicit fixed crop cycle4days and LAI2→1→0.5; May2/3 rain5mm with radiation1MJ; original SICCAPLAI0.0035 and all soil coefficients retained; May4 bare',phase='Explicit standing-canopy LIQUID_EXPORT, no latent/tissue/litter/soil deposition inference',excluded_pair_actual_selections=0)
 (output/'INPUT_ROLES.json').write_text(json.dumps(roles,indent=2)+'\n');return case,forcing

def run(output,prior,provider,opt):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 case,forcing=prepare(output,prior)
 model.build(prior/'parent',provider,prior/'energy',output/'energy',opt,prior/'case',case,forcing)
 result=model.run(output/'energy',case,forcing,output/'full',4)
 (output/'PRIMARY_EXECUTION.json').write_text(json.dumps(dict(status='EXECUTED_INDEPENDENT_QUALIFICATION_PENDING',accepted_days=result['accepted_days'],canonical_admitted=False,whole_SWAP_energy_qualified=False),indent=2)+'\n')
 print(json.dumps(dict(status='NEW_FOUR_DAY_PRIMARY_FINISHED_NOT_YET_QUALIFIED',accepted_days=result['accepted_days'])))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--prior',type=Path,required=True);p.add_argument('--provider-build',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.prior.resolve(),a.provider_build.resolve(),a.opt)
