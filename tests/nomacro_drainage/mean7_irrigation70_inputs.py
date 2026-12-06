"""Labelled source-only fixed-irrigation compositions, not field calibration."""
from pathlib import Path
import argparse,hashlib,json,re,subprocess
R=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()

def control(text,key,value):
 text,n=re.subn(r'(?mi)^([ \t]*'+key+r'[ \t]*=[ \t]*)[^\n!]+',lambda m:m[1]+str(value),text)
 assert n==1,(key,n)
 return text

def make(parent,output):
 raw=(parent/'INPUTS.json').read_bytes();prior=json.loads(raw)
 assert prior['status']=='SIX_LABELLED_MEAN7_CONSTITUENT_INPUTS_WRITTEN_NO_COMPILER_OR_MODEL'
 assert output.is_dir() and not list(output.iterdir())
 cases=[]
 for kind,solute,base in [('water',0,'conservative-cde-ordinary'),('cde',1,'conservative-cde-ordinary'),('age',2,'age-ordinary')]:
  row=next(v for v in prior['cases'] if v['name']==base)
  original={n:(parent/base/n).read_bytes() for n in row['input_inventory']}
  assert all(H(b)==row['input_inventory'][n] for n,b in original.items())
  for irtype in (0,1,2):
   for external in (0,1):
    name=f'{kind}-type{irtype}-'+('file' if external else 'inline')
    target=output/name;target.mkdir();files=dict(original)
    text=files['swap.swp'].decode('cp1252')
    for key,value in dict(SWSOLU=solute,SWIRFIX=1,SWIRGFIL=external,IRGFIL="'mean7-fixed70'",TSTART='2002-03-29',TEND='2002-04-04').items():text=control(text,key,value)
    conc='20.0' if solute==1 else '0.0'
    table='IRDATE IRDEPTH IRCONC IRTYPE IRRATE\n'+f'2002-03-30 24.0 {conc} {irtype} 12.0\n2002-04-02 12.0 {conc} {irtype} 6.0\n'
    # Same accepted fixed-input quantities and original units; synthetic dates
    # deliberately expose a future event to a later cold-window selection.
    text,n=re.subn(r'(?m)^[ \t]*IRDATE[ \t]+IRDEPTH[^\n]*\n(?:[ \t]*\d{4}-\d{2}-\d{2}[^\n]*\n)+',table,text);assert n==1
    if irtype==2:
     if re.search(r'(?mi)^\s*IR_Z\s*=',text):text=control(text,'IR_Z','-20.0 -40.0')
     else:text+='\nIR_Z = -20.0 -40.0\n'
    if external:files['mean7-fixed70.irg']=(table+('\nIR_Z = -20.0 -40.0\n' if irtype==2 else '')).encode('cp1252')
    files['swap.swp']=text.encode('cp1252')
    for n,b in files.items():
     p=target/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
    inventory={n:H(b) for n,b in files.items()}
    table_name=next(n for n in inventory if n.endswith('.unf'))
    assert inventory[table_name]==row['input_inventory'][table_name]
    cases.append(dict(name=name,kind=kind,irtype=irtype,external=external,parent_case=base,parent_input_inventory=row['input_inventory'],input_inventory=inventory,mean7_table_sha256=inventory[table_name],role='LABELLED_SYNTHETIC_SOFTWARE_INTERFACE_FIXTURE_NOT_HISTORICAL_CALIBRATION'))
 return dict(status='EIGHTEEN_LABELLED_MEAN7_FIXED_IRRIGATION70_SOURCE_INPUTS_NOT_RUNTIME_QUALIFIED',actual_factory_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),parent_manifest_sha256=H(raw),parent_input_data=prior['actual_parent_input_data'],cases=cases,original_matrix_weather_and_non_SWP_input_bytes_unchanged=True,source_only=True,compiler_executions=0,model_executions=0,excluded_tillage9_model_or_negative_selections=0)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--parent',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args()
 q=make(a.parent,a.output);(a.output/'INPUTS.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(q['status'])
