"""A second, distinct event ordering on the literal first application binary.

Moving harvest one day later separates immediate capacity export from harvest.
The compiled producer retains its original case; new native binding names both.
"""
import argparse,ast,copy,json,shutil,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy26 import original_project as model
from app.soil_energy24.render_original import transform
from tests.nomacro_energy26.finish_application import finish

def associate(bundle,producer_case,case,forcing):
 binding,old=model.identity(bundle,producer_case,forcing);model.preflight(case,forcing)
 before=binding['inputs'];after=dict(model.inputs.inventory(case))
 assert set(before)==set(after) and {n for n in before if before[n]!=after[n]}=={'swap.swp','283.met'}
 meta=json.loads((bundle/'BUILD.json').read_bytes());project=model.inputs.load(case,time_step_policy=meta['parent_BUILD']['identity']['time_step_policy'],original_output=True)
 result=copy.deepcopy(binding);result.update(case=project.case,inputs=after)
 result['case_association']=dict(actual_binary_producer=meta['actual_source'],original_producer_binding=binding,new_runtime_inputs=after,role='Distinct manufactured five-day carrier: delayed harvest separates immediate capacity loss from harvest. Same literal compiled binary, zero compiles; original producer and original period retain their true identities.',same_model_and_phase=True,old_primary_period_not_relabelled=True)
 return result,project

def runner():
 source=(ROOT/'app/soil_energy26/original_project.py').read_text();n=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=='run');body=('\n'.join(source.splitlines()[n.lineno-1:n.end_lineno])+'\n').encode()
 body,inverse=transform(body,[('def run(bundle,case,forcing,output,days,','def run(bundle,producer_case,case,forcing,output,days,',1),('binding,project=identity(bundle,case,forcing)','binding,project=associate(bundle,producer_case,case,forcing)',1)],'Literal host transaction loop with explicit new case association; no object/build metadata or original producer input identity changed.')
 ns=dict(model.__dict__,associate=associate);exec(body,ns);return ns['run'],body,inverse

def run(output,producer):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 output.mkdir(exist_ok=False);case=output/'case';shutil.copytree(producer/'case',case);forcing=output/'energy26.dat';shutil.copyfile(producer/'energy26.dat',forcing)
 p=case/'swap.swp';s=p.read_text(encoding='cp1252');assert s.count('TEND = 2002-05-05')==1 and s.count('2002-05-03')==1
 p.write_text(s.replace('TEND = 2002-05-05','TEND = 2002-05-06').replace('2002-05-03','2002-05-04'),encoding='cp1252')
 p=case/'283.met';lines=p.read_text(encoding='cp1252').splitlines();count=0
 for i,line in enumerate(lines):
  row=line.split(',')
  if len(row)==12 and row[3]=='2002' and row[2]=='05' and row[1] in ('04','05'):
   row[4:12]=['1000.0' if row[1]=='04' else '18000.0','10.0','22.0','1.4','2.0','5.000' if row[1]=='04' else '0.000','2.0','0.000'];lines[i]=','.join(row);count+=1
 assert count==2;p.write_text('\n'.join(lines)+'\n',encoding='cp1252')
 fn,body,inverse=runner();(output/'RUNTIME_METHOD.py').write_bytes(body);(output/'RUNTIME_METHOD_INVERSE.json').write_text(json.dumps(inverse,indent=2)+'\n')
 # Three small physical executables, BUILD and all original source identities
 # are byte copies. Do not copy any old trial output or compiled object tree.
 bundle=output/'energy';bundle.mkdir()
 for name in ('BUILD.json','energy26-donor.exe' if sys.platform=='win32' else 'energy26-donor','day_kernel.exe' if sys.platform=='win32' else 'day_kernel','restart_publish.dll' if sys.platform=='win32' else 'restart_publish.so'):shutil.copy2(producer/'energy'/name,bundle/name)
 for kind,start in [('full',0),('cold',2),('cold-bare',4)]:
  fn(bundle,producer/'case',case,forcing,output/kind,5,**({} if not start else dict(restart=output/'full'/f'accepted-column-1-day-{start}.zip',restart_day=start)))
 # The independent finish reader never executes a period here: all three
 # genuinely associated outputs already exist, with the original build intact.
 result=finish(output,days=5,positive_fork=2,post_fork=4)
 assert [r['kind'] for r in result['reports']['full']['events']]==[1,2]
 assert [r['kind'] for r in result['reports']['cold']['events']]==[1,2]
 return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--producer',type=Path,required=True);a=p.parse_args();run(a.output.resolve(),a.producer.resolve())
