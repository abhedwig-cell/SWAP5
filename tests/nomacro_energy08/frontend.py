"""Domain selection only: active vapor is refused before any build or model."""
from pathlib import Path
import argparse,hashlib,json,re,sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy08.original_project import preflight
def check(out):
 out.mkdir(exist_ok=False);source=ROOT/'reference/swap-4.3.1/projects/1.hupselbrook/swap.swp';text=source.read_text(encoding='cp1252')
 # These are deliberate selector carriers, not claimed original physical cases.
 grid=re.search(r'(?mi)^[ \t]*ISUBLAY[ \t]+ISOILLAY[ \t]+HSUBLAY[ \t]+NCOMP[^\n]*\n((?:[ \t]*\d+[^\n]*\n)+)',text);assert grid
 count=max(int(line.split()[1]) for line in grid[1].splitlines())
 def replace(body,key,value):
  pattern=rf'(?mi)^[ \t]*{key}[ \t]*=[^\r\n]*';body,n=re.subn(pattern,key+' = '+value,body)
  assert n<=1;return body if n else body+'\n'+key+' = '+value+'\n'
 selected=text
 for key,value in dict(SWSOPHY=0,SWKIMPL=0,SWHYST=0,SWFROST=0,SWMACRO=0,SWBR=0,SWMETDETAIL=0,SWHEA=1,SWCALT=2,SWSOLU=0,SWSNOW=0,SWTILL=0,SWDRA=1,SWBOTB=6).items():selected=replace(selected,key,str(value))
 selected=replace(selected,'SWVAPOR',' '.join(['1']*count));active=replace(selected,'IHWCKMODEL','8')
 directory=out/'active-selector';directory.mkdir();(directory/'swap.swp').write_text(active,encoding='cp1252')
 try:preflight(directory)
 except ValueError as e:assert 'excludes active vapor and latent energy' in str(e);refusal=str(e)
 else:raise AssertionError('Active vapor accepted as dry gas')
 inactive=out/'historical-inactive-selector';inactive.mkdir();(inactive/'swap.swp').write_text(replace(selected,'IHWCKMODEL','1'),encoding='cp1252');preflight(inactive)
 preflight(source.parent)
 disabled=out/'disabled-heat-selector';disabled.mkdir();(disabled/'swap.swp').write_text(replace(text,'SWHEA','0'),encoding='cp1252')
 try:preflight(disabled)
 except ValueError as e:assert 'requires active numerical soil heat' in str(e)
 else:raise AssertionError('Inactive heat accepted as an energy execution')
 result=dict(status='PASS',original_input_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),active_vapor_refusal=refusal,historically_inactive_vapor_flags_retained=True,original_qualified_Hupsel_selection_unchanged=True,selector_carriers_not_measured_original_inputs=True,model_executions=0,compiler_executions=0,excluded_tillage_bottom9_model_and_negative_selections=0)
 result['disabled_heat_refused_before_model']=True
 (out/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(json.dumps(check(a.output)))
