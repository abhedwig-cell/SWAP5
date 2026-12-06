"""Read-only source discovery; selects no compiler, model or negative run."""
from pathlib import Path
import hashlib,json,subprocess,zipfile
E=Path(__file__).parent
R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01')
J=Path('C:/Users/Veldh012/swap5-coverage-evidence/J_windows_provider')
H=lambda b:hashlib.sha256(b).hexdigest()
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
assert head=='5b28544af10acfa9f23a49ccc7fb0140bef78821'
sdk=J/'distribution/SWAP_4.3.1/tools/SWAP/source/SWAP.ZIP'
sources={}
with zipfile.ZipFile(sdk) as z:
 for suffix in ('solute.f90','irrigation.f90','timecontrol.f90','readswap.f90'):
  matches=[n for n in z.namelist() if n.lower().endswith('/'+suffix)]
  assert len(matches)==1,(suffix,matches)
  name=matches[0];b=z.read(name);lines=b.decode('cp1252').splitlines()
  terms=('Combination of snow and Ageing is not allowed',) if suffix=='solute.f90' else ('swirfix','swkmean','dt_irr_event','gird')
  hits=[i for i,line in enumerate(lines) if any(t.lower() in line.lower() for t in terms)]
  excerpts=[dict(first_line=max(1,i-2),lines=lines[max(0,i-3):min(len(lines),i+4)]) for i in hits]
  sources[suffix]=dict(original_archive_member=name,bytes=len(b),sha256=H(b),excerpts=excerpts)
assert len(sources['solute.f90']['excerpts'])==1
current={}
for name in ('mean7_table60.py','mean7_constituents61.py','mean7_crop63.py','mean7_boundary64.py','mean7_thermal_boundary65.py','mean7_crop_boundary66.py','mean7_snow67.py','mean7_snow_crop68.py','mean7_snow_boundary69.py','irrigation_pulse_time.py','irrigation_forcing.py','fixed_irrigation_file.py'):
 p=R/'app/hybrid_water'/name;b=p.read_bytes()
 current[str(p.relative_to(R)).replace('\\','/')]=dict(bytes=len(b),sha256=H(b),selector_lines=[dict(line=i,text=l) for i,l in enumerate(b.decode().splitlines(),1) if 'SWIRFIX' in l])
q=dict(status='ORIGINAL_SOURCE_AND_CURRENT_GUARDS_READ_ONLY_DISCOVERY_NOT_RUNTIME_QUALIFICATION',actual_HEAD=head,original_SDK_path=str(sdk),original_SDK_sha256=H(sdk.read_bytes()),original_PREPARED_sha256=H((J/'PREPARED.json').read_bytes()),original_sources=sources,current_methods=current,findings=[dict(combination='SWSNOW=1 and SWSOLU=2 (AGE)',classification='ORIGINAL_PROCESS_EXCLUSION',reason='Original read_AgeTracer explicitly calls swap_error for Snow+AGE; not a missing historical migration function.'),dict(combination='SWKMEAN=7 and SWIRFIX=1',classification='CANDIDATE_FUNCTIONAL_GAP_REQUIRING_SOURCE_AND_INTERFACE_SELECTION',reason='All current mean7 domain owners require SWIRFIX=0. Existing fixed irrigation and pulse-time owners must be reconciled before any implementation or runtime selection.')],excluded_tillage9_model_or_negative_selections=0,compiler_executions=0,model_executions=0,negative_model_selections=0,new_parameters_invented=False,implementation_selected=False)
(E/'NOMACRO70_ORIGINAL_SOURCE_DISCOVERY_V1.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8')
print(json.dumps(dict(status=q['status'],actual_HEAD=head,original_members=len(sources),current_methods=len(current),findings=q['findings'],model_executions=0)))
