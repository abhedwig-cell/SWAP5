"""Preserve capacity qualification and bounded original thermal dependency evidence."""
import argparse,difflib,hashlib,json,re,zipfile
from pathlib import Path
from run import ROOT,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--work-root',type=Path,required=True);p.add_argument('--evidence-repo',type=Path,required=True);a=p.parse_args()
 raw=a.work_root/'priority04-core-evidence';reference=a.work_root/'macro-complete01-O2/original-worker-reference'
 dest=a.evidence_repo/'integration/macro-complete01';files=[];stats=[]
 def add(name,path):files.append((name,path.read_bytes()))
 runs=[]
 for opt in ('O0','O2'):
  directory=raw/f'capacity-negative-{opt}-074';d=json.loads((directory/'result.json').read_text());runs.append(d)
  assert d['complete'] and len(d['runs'])==25 and all(x['returncode']==0 and x['seconds']<20 for x in d['runs'].values())
  assert 'ANDELST_LARGER_REJECT_ROLLBACK_PASS' in d['runs']['original-retry']['stdout']
  rows=[list(map(float,l.split()[1:])) for l in d['runs']['original-direct']['stdout'].splitlines() if l.strip().startswith('ANDELST_SURFACE_LEDGER ')]
  assert len(rows)==2
  first,second=rows;cap=.00065;assert abs(first[2]-.0013)<1e-18 and first[3]<=cap
  assert first[4]==0 and abs(first[2]-first[3]-first[5])<1e-18
  assert abs(second[2]-second[3]-second[5])<1e-18 and second[5]<1e-6
  stats.append(dict(optimization=opt,routes=25,maximum_native_seconds=max(x['seconds'] for x in d['runs'].values()),
    initial_canopy_cm=first[2],new_capacity_cm=cap,first_end_canopy_cm=first[3],first_interception_export_cm=first[5],
    second_interception_export_cm=second[5],final_canopy_cm=second[3],rollback_direct_retry_cold_exact=True))
  for f in sorted(directory.iterdir()):
   if f.is_file():add('raw/'+directory.name+'/'+f.name,f)
  for row in d['objects']:
   if row.get('compiled_snapshot'):add('producer/'+opt+'/'+Path(row['compiled_snapshot']).name,Path(row['compiled_snapshot']))
 assert runs[0]['files']==runs[1]['files']
 directory=raw/'thermal-water-075';thermal=json.loads((directory/'result.json').read_text())
 assert thermal['complete'] and thermal['thermal_water_probe']['all_nodes_all_temperatures_bit_exact']
 assert thermal['dynamic_newton_solves']==thermal['accepted_steps']==0 and thermal['request_preparation']['seconds']<20
 assert thermal['payload_sha256']==runs[0]['request_sha256']
 for f in directory.iterdir():
  if f.is_file():add('raw/thermal-water-075/'+f.name,f)
 build=a.work_root/'priority04-original-initialization/thermal-water-075'
 for name in ('request_export.f90','swap_main.f90','headcalc.f90','MOD_meteo.f90'):add('producer/thermal/'+name,build/name)
 source_zip=reference/'distribution/SWAP_4.3.1/tools/SWAP/source/SWAP.ZIP'
 source_audit=[]
 with zipfile.ZipFile(source_zip) as z:
  for name in ('integral.f90','temperature.f90','MOD_MvG_functions.f90','rootextraction.f90','readswap.f90','macropore.f90','MOD_meteo.f90','MOD_cropdevelopment.f90','swap.f90'):
   member='SWAP/'+name;original=z.read(member);selected=(reference/'build/swap-selected'/name).read_bytes()
   if original!=selected:
    filtered=[];inside=False;blocks=0
    for line in original.splitlines(keepends=True):
     text=line.decode('cp1252').strip().lower()
     if text in ('!dec$ if defined (multiswap)','!dec$ if defined (with_animo)','!dec$ if (linux==0)'):
      assert not inside;inside=True;blocks+=1
     elif text=='!dec$ end if':assert inside;inside=False
     elif not inside:filtered.append(line)
    assert not inside and b''.join(filtered)==selected,(name,'Unexpected source-selection delta')
    diff=''.join(difflib.unified_diff(original.decode('cp1252').splitlines(True),selected.decode('cp1252').splitlines(True),fromfile='zip/'+member,tofile='selected/'+name))
    files.append(('authority/diff/'+name+'.diff',diff.encode('utf-8')))
   else:blocks=0
   files += [('authority/zip/'+name,original),('authority/selected/'+name,selected)]
   source_audit.append(dict(file=name,zip_member=member,zip_sha256=hashlib.sha256(original).hexdigest(),selected_sha256=hashlib.sha256(selected).hexdigest(),exact=original==selected,disabled_DEC_blocks_removed=blocks))
 sources=['tests/macro_core/'+n for n in ('andelst.py','andelst_initial_case.f90','capture_original_request.py','package_capacity_thermal.py')]
 for n in sources:add('source/'+n,ROOT/n)
 add('contract/CAPACITY_THERMAL_CONTRACT.md',ROOT/'integration/macro-core-priority04/CAPACITY_THERMAL_CONTRACT.md')
 archive=dest/'PRIORITY04_CAPACITY_THERMAL_EVIDENCE.zip';members=set();manifest=[]
 with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for name,b in files:
   digest=hashlib.sha256(b).hexdigest();member='bodies/'+digest
   manifest.append(dict(path=name,bytes=len(b),sha256=digest,member=member))
   if member not in members:z.writestr(member,b);members.add(member)
  z.writestr('manifest.json',json.dumps(dict(files=manifest),indent=2))
 with zipfile.ZipFile(archive) as z:
  for row in manifest:
   b=z.read(row['member']);assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
 receipt=dict(outcome='CAPACITY_DECREASE_ALREADY_CONSERVATIVE_AND_SELECTED_THERMAL_WATER_COMPONENT_INDEPENDENCE_QUALIFIED',
  production_source_change=False,capacity_scope='Original112cell soil/first request with explicitly perturbed initial canopy.0013cm and new capacity.00065cm;25routes eachO0/O2. Not historical forcing or a harvest trajectory. Directory names retain the original negative hypothesis, which the actual successful results falsify.',
  capacity_statistics=stats,O0_O2_native_files_exact=True,
  capacity_contract='Original SICCAPLOSS is interception export in integral task4. Existing atomic macro route preclamps owned canopy and books loss exactly once in output/mass ledger; no production correction justified.',
  thermal_component=thermal['thermal_water_probe'],thermal_native_seconds=thermal['request_preparation']['seconds'],
  thermal_scope='One original compiler/options component probe, noO0/O2thermal-PDEorfullperiodclaim. Same112heads at0/10/30C: watcon/moiscap/hconduc and selectedFeddes extraction bitexact. Static branch assessment is explicitly bounded in contract.',
  source_zip=dict(path=str(source_zip),sha256=sha(source_zip)),source_selection=source_audit,
  source_selection_contract='Seven selected source files exact ZIP bytes; two differ only explicitly disabled DEC branches for Linux standalone, multiswap/with_animo undefined. Exact byte filter reproduced; original and selected bodies and diffs retained.',
  archive=dict(path=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),identities=len(manifest),unique_bodies=len(members),all_members_fully_read_and_verified=True),
  next_batch='One prescribed crop/calendar application adapter with source-backed harvest/rotation ordering, then original full water period/day65/66and independent application; retain passive heat output/native as separately open application scope.',
  MACRO_CORE_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,canonical_admitted=False,full_goal_achieved=False)
 (dest/'PRIORITY04_CAPACITY_THERMAL_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n')
 print(json.dumps(dict(archive=receipt['archive'],capacity=stats,thermal=thermal['thermal_water_probe'],source_selection=source_audit)))
if __name__=='__main__':main()
