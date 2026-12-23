"""Original procedural prohibitions; no claim of general physical invalidity."""
from pathlib import Path
import hashlib,io,re,subprocess,zipfile
PARENT='58b274617dfe98d53be86a6dfa539da6c3275f85'
H=lambda raw:hashlib.sha256(raw).hexdigest()


def audit(repository):
 raw=subprocess.check_output(['git','show',PARENT+':reference/swap-4.3.1/source-archives/SWAP.ZIP'],cwd=repository)
 assert H(raw)=='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151';records=[]
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  tillage=z.read('SWAP/tillage.f90');crop=z.read('SWAP/MOD_cropdevelopment.f90');lines=tillage.decode('cp1252').splitlines()
  specs=[('SWHYST',r'swhyst\s*>\s*0'),('SWSOLU',r'swsolu\s*>\s*0'),('SWCROPSNM',r'swcropsnm\s*==\s*1'),('SWMACRO',r'swmacro\s*==\s*1'),('FLKSATEXM',r'flksatexm'),('SWDISCRVERT',r'swdiscrvert\s*==\s*1')]
  for name,condition in specs:
   found=[(i,line) for i,line in enumerate(lines) if re.search(r'if\s*\(\s*'+condition+r'\s*\)\s*call\s+swap_error',line,re.I)];assert len(found)==1,name;i,line=found[0]
   records.append(dict(option=name,member='SWAP/tillage.f90',member_sha256=H(tillage),line=i+1,source=line,scope='WITH_ACTIVE_TILLAGE',classification='ORIGINAL_PROCEDURALLY_FORBIDDEN_NOT_A_HISTORICALLY_SUPPORTED_MIGRATION_GAP'))
  lines=crop.decode('cp1252').splitlines();found=[i for i,line in enumerate(lines) if re.search(r'if\s*\(\s*sw_oxygen\s*==\s*2\s*\.and\.\s*swtill\s*==\s*1\s*\)\s*then',line,re.I)];assert len(found)==1;i=found[0];block='\n'.join(lines[i:i+10]);assert re.search(r'call\s+(?:fatalerr|swap_error)',block,re.I)
  records.append(dict(option='SWOXYGEN=2',member='SWAP/MOD_cropdevelopment.f90',member_sha256=H(crop),line=i+1,source=block,scope='WITH_ACTIVE_TILLAGE',classification='ORIGINAL_PROCEDURALLY_FORBIDDEN_NOT_A_HISTORICALLY_SUPPORTED_MIGRATION_GAP'))
 return dict(status='SEVEN_EXACT_ORIGINAL_ACTIVE_TILLAGE_PROHIBITIONS_IDENTIFIED_NO_GENERAL_PHYSICAL_INVALIDITY_CLAIM',source_ref=PARENT,source_archive='reference/swap-4.3.1/source-archives/SWAP.ZIP',source_archive_sha256=H(raw),constraints=records,full_valid_configuration_inventory_complete=False,excluded_tillage9_model_periods=0,model_executions=0,compiler_executions=0)
