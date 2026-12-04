"""New labelled constituent fixtures from exact retained water60 input bytes."""
from pathlib import Path
import argparse,hashlib,json,re,subprocess,sys
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from mean7_table60_inputs import control
from experimental_project import switches
H=lambda b:hashlib.sha256(b).hexdigest()
PARENT_MANIFEST='b4651bcb6cc03381a9c3de8fe2586307ed682f7f4e92f727b6e0577f73ebbe4e'


def make(parent,output):
 assert output.is_dir() and not list(output.iterdir());raw=(parent/'INPUTS.json').read_bytes();assert H(raw)==PARENT_MANIFEST
 manifest=json.loads(raw);assert manifest['actual_factory_source']=='dd1c4971557ceefe3cc04337802a04e49e23632b'
 cases=[]
 for kind in ['conservative-cde','reactive-cde','age']:
  for row in manifest['cases'][:2]:
   name=kind+'-'+row['name'];case=output/name;case.mkdir();original={p:(parent/row['name']/p).read_bytes() for p in row['input_inventory']}
   assert all(H(b)==row['input_inventory'][p] for p,b in original.items())
   text=original['swap.swp'].decode('cp1252');selected=switches(text);assert selected['SWKMEAN']==7 and selected['SWSOLU']==0 and selected['SWTILL']==selected['SWKIMPL']==0
   text=control(text,'SWSOLU','2' if kind=='age' else '1');changes=dict(SWSOLU=2 if kind=='age' else 1)
   if kind=='age':
    assert not re.search(r'(?mi)^[ \t]*AGEMLTB[ \t]*=',text)
    text+='\n* Labelled software zero initial AGE; not historical field calibration\nAGEMLTB =\n -10.0 0.0\n -95.0 0.0\n* End of table\n'
    changes['labelled_AGEMLTB_days']=[[-10.,0.],[-95.,0.]]
   if kind!='age':
    pattern=r'(?ims)^([ \t]*CMLTB[ \t]*=[^\n]*\n)(.*?)(?=^[ \t]*\* End of table)'
    found=re.search(pattern,text);assert found and len(found[2].split())==4
    assert list(map(float,found[2].split()))==[-10.,0.,-95.,0.]
    text,n=re.subn(pattern,lambda m:m[1]+' -10.0 0.01\n -95.0 0.02\n',text);assert n==1;changes['labelled_CMLTB']=[[-10.,.01],[-95.,.02]]
   if kind=='reactive-cde':
    assert selected['SWSP']==selected['SWDC']==0
    text=control(control(text,'SWSP','1'),'SWDC','1')
    pattern=r'(?ims)^([ \t]*DECPOT[ \t]+FDEPTH[^\n]*\n)(.*?)(?=^[ \t]*\* End of Table)'
    found=re.search(pattern,text);assert found and list(map(float,found[2].split()))==[0.,1.,0.,.65]
    text,n=re.subn(pattern,lambda m:m[1]+'    0.001   1.00\n    0.0005  0.65\n',text);assert n==1
    changes.update(SWSP=1,SWDC=1,labelled_DECPOT_per_day=[.001,.0005],original_FDEPTH_unchanged=[1.,.65])
   for path,b in original.items():
    dest=case/path;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(text.encode('cp1252') if path=='swap.swp' else b)
   inventory={p:H((case/p).read_bytes()) for p in original};assert all(inventory[p]==pin for p,pin in row['input_inventory'].items() if p!='swap.swp')
   table=row['table'];assert inventory[table]==row['table_sha256'];now=switches(text)
   assert now['SWBOTB']==6 and now['SWDRA']==1 and now['SWKIMPL']==now['SWTILL']==now['SWHEA']==now['SWCROP']==now['SWMACRO']==0
   cases.append(dict(name=name,kind=kind,axis=row['name'],log81=row['log81'],nodes=row['nodes'],heads=row['heads'],parent_name=row['name'],parent_table_sha256=row['table_sha256'],parent_swp_sha256=row['input_inventory']['swap.swp'],input_inventory=inventory,explicit_labelled_changes=changes,role='LABELLED_SOFTWARE_CONSTITUENT61_FIXTURE_NOT_HISTORICAL_CALIBRATION'))
 return dict(status='SIX_LABELLED_MEAN7_CONSTITUENT_INPUTS_WRITTEN_NO_COMPILER_OR_MODEL',actual_parent_factory=manifest['actual_factory_source'],actual_parent_manifest_sha256=H(raw),actual_parent_input_data='524d90ae789880327fafe9a2b60c55fd90ce13bc',parent_inputs_rewritten=False,original_mean7_table_weather_and_non_SWP_input_bytes_exact=True,actual_original_weather=manifest['actual_original_weather'],cases=cases,primary_model_periods=0,compiler_executions=0,historical_field_calibration=False,excluded_tillage9_model_selections=0)


def main():
 p=argparse.ArgumentParser();p.add_argument('--parent-inputs',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--source-only-mean2-parents',action='store_true');a=p.parse_args();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 if a.source_only_mean2_parents:
  assert a.output.is_dir() and not list(a.output.iterdir());raw=(a.parent_inputs/'INPUTS.json').read_bytes();parent=json.loads(raw);assert parent['status']=='SIX_LABELLED_MEAN7_CONSTITUENT_INPUTS_WRITTEN_NO_COMPILER_OR_MODEL' and len(parent['cases'])==6
  cases=[]
  for row in parent['cases']:
   target=a.output/row['name'];target.mkdir()
   for name,pin in row['input_inventory'].items():
    b=(a.parent_inputs/row['name']/name).read_bytes();assert H(b)==pin
    if name=='swap.swp':b=control(b.decode('cp1252'),'SWKMEAN','2').encode('cp1252')
    (target/name).write_bytes(b)
   item=dict(row);item.update(input_inventory={name:H((target/name).read_bytes()) for name in row['input_inventory']},role='SOURCE_ONLY_UNEXECUTED_MEAN2_CONSTITUENT_PARENT_NOT_A_MEAN7_MODEL_RESULT');cases.append(item)
  q=dict(status='SIX_SOURCE_ONLY_MEAN2_CONSTITUENT_PARENTS_WRITTEN_NO_COMPILER_OR_MODEL',actual_parent_factory=parent['actual_factory_source'],actual_parent_manifest_sha256=H(raw),cases=cases,primary_model_periods=0,compiler_executions=0,historical_field_calibration=False,excluded_tillage9_model_selections=0)
 else:q=make(a.parent_inputs,a.output)
 q['actual_factory_source']=head;(a.output/'INPUTS.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(q['status'],flush=True)


if __name__=='__main__':main()
