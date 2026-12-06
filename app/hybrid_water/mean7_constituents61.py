"""Bound the first original mean7 CDE/AGE parameter composition."""
from pathlib import Path
from mean7_table60 import grid,decode
POLICY='original-explicit-mean7-constituent-input61-v1'


def describe(directory,selectors=None,original_output=True):
 from experimental_project import switches
 directory=Path(directory);text=(directory/'swap.swp').read_text(encoding='cp1252');s=switches(text) if selectors is None else selectors
 if s.get('SWKMEAN')!=7 or s.get('SWSOLU') not in (1,2):return None
 if original_output is False:raise ValueError('Mean7 constituent61 requires original output')
 domain=dict(SWMACRO={0},SWKIMPL={0},SWTILL={0},SWSOPHY={0},SWHYST={0},SWSNOW={0},SWFROST={0},SWHEA={0, 1},SWCALT={1,2},SWCROP={0},SWDRA={1},SWBBCFILE={0},SWBOTB={6},SWMETDETAIL={0},SWDISCRVERT={0},SWBR={0},SWIRFIX={0})
 from mean7_irrigation70 import selection as irrigation_selection
 if irrigation_selection(directory,s,original_output) is not None:domain['SWIRFIX']={1}
 from mean7_crop63 import selection as crop_selection
 crop63=crop_selection(directory,s,original_output)
 if crop63 is not None:domain['SWCROP']={1}
 from mean7_boundary64 import selection as boundary64_selection
 from mean7_thermal_boundary65 import selection as thermal65_selection
 thermal65=thermal65_selection(directory,s,original_output)
 boundary64=thermal65 if thermal65 is not None else boundary64_selection(directory,s,original_output)
 if boundary64 is not None:domain.update(SWBOTB={boundary64['bottom']},SWDRA={boundary64['drainage']})
 if thermal65 is not None and thermal65['policy'] in ('original-explicit-mean7-snow-groundwater-composition67-v1','original-explicit-mean7-snow-crop-groundwater-composition68-v1','original-explicit-mean7-snow-crop-lower-boundary-composition69-v1'):domain['SWSNOW']={1}
 for key,values in domain.items():
  if s.get(key,0 if key in ('SWTILL','SWBR') else None) not in values:raise ValueError('Outside first mean7 constituent61 composition: '+key)
 flags=(s.get('SWSP'),s.get('SWDC'))
 if s['SWSOLU']==2:
  if flags!=(0,0):raise ValueError('Mean7 AGE61 excludes chemical reaction switches')
  kind='age';reaction='age'
 else:
  if flags not in ((0,0),(1,1)):raise ValueError('Outside first mean7 CDE61 reaction pair')
  kind='cde';reaction='reactive' if flags==(1,1) else 'conservative'
 layer,dz=grid(text);filename='Kavg_Szymkiewicz_0001_'+str(len(layer)).zfill(4)+'.unf';matches=[p for p in directory.iterdir() if p.name.casefold()==filename.casefold()]
 if len(matches)!=1 or matches[0].name!=filename or matches[0].is_symlink() or not matches[0].is_file():raise ValueError('Missing/ambiguous portable mean7 constituent61 filename')
 table=decode(matches[0].read_bytes(),expected_layer=layer,expected_dz=dz)
 return dict(policy=POLICY,filename=filename,table=table,layer=layer,dz=dz,kind=kind,reaction=reaction,parameter_owner='original-static-MOD_Kavg_Szym',dynamic_state_owner='existing-water-and-'+kind+'-owners',experimental_dispatch_requires_native_binding=True)
