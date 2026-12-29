"""Audit retained original rows and every unchanged native owner byte."""
import argparse,hashlib,io,json,re,struct,subprocess,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=Path(__file__).resolve().parent
BASE='2dfc7795026ed71a220659a8d79c18513eedaf1d';H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--five-years',action='store_true');p.add_argument('--mode',choices=('numeric','analytic'));a=p.parse_args();last=1827 if a.five_years else 366;idx=json.loads((D/'SEASON11_RAW.json').read_bytes());parts={};origins={}
 def retained(name):
  m=idx['members'][name];row=idx['objects'][m['sha256']];part=row['part']
  if part not in parts:
   path='integration/architecture-modularity01/'+part;blob=subprocess.check_output(['git','rev-parse',BASE+':'+path],cwd=R,text=True).strip();body=subprocess.check_output(['git','cat-file','blob',blob],cwd=R);assert H(body)==idx['parts'][part]['sha256'];parts[part]=zipfile.ZipFile(io.BytesIO(body));origins[part]=dict(ref=BASE,path=path,blob=blob,sha256=H(body))
  body=parts[part].read(row['member']);assert H(body)==m['sha256'];return body
 measured=json.loads((a.work/'arch-state14-O2/codec-layout-v4/PROBE14.json').read_bytes());codec=next(s for s in measured['observations']if s.startswith('COMPACT14_ACTUAL_CODEC_BYTES')).split();thermal_bytes=int(codec[-1]);layout=next(s for s in measured['observations']if s.startswith('COMPACT14_COMPILER_LAYOUT')).split();assert list(map(int,layout[1:4]))==[4,8,4];sizes=dict(zip(('macp','maho','mabbc'),map(int,layout[4:])));assert sizes==dict(macp=5000,maho=25,mabbc=36600)
 inv=json.loads((a.work/'arch-state14-O2/compact-numeric-v4/PRIVATE_PROCESS_INVENTORY10.json').read_bytes());owner=next(x for x in inv['owners']if x['module']=='MOD_SoilTemperature');fields=owner['fields'];roles=owner['compact_roles'];byname={x['name']:x for x in fields}
 def value(body,offset,f,count=None):
  decl=f['declaration'].lower();width=8 if decl.startswith('real')else 4
  if count is None:
   shape=re.search(r'dimension\(([^()]*)\)',decl)
   count=1 if shape is None else sizes[shape[1].strip()]
  end=offset+width*count;assert end<=len(body);return body[offset:end],end
 def compare_native(candidate,reference):
  ci=candidate.index(b'S5PVT014');ri=reference.index(b'S5PVT010');assert candidate[:ci]==reference[:ri];assert candidate[-8:]==reference[-8:]==b'S5PVEND1'
  common=candidate[ci+72:-thermal_bytes-8];assert common==reference[ri+72:ri+72+len(common)]
  old=reference[ri+72+len(common):-8];offset=0;full={}
  for f in fields:
   if f['allocatable']:
    present=struct.unpack_from('<i',old,offset)[0];offset+=4;assert present in(0,1)
    if present:
     rank=f['rank'];bounds=struct.unpack_from('<'+'i'*(2*rank),old,offset);offset+=8*rank;count=1
     for lo,hi in zip(bounds[:rank],bounds[rank:]):count*=hi-lo+1
     full[f['name']],offset=value(old,offset,f,count)
    else:full[f['name']]=None
   else:full[f['name']],offset=value(old,offset,f)
  assert offset==len(old)
  compact=candidate[-thermal_bytes-8:-8];parameter_id,nodes=struct.unpack_from('<qi',compact);assert parameter_id>0 and nodes==113;offset=12+4+4*nodes*8+nodes*4;projected={}
  for name in roles['immutable_parameters']:
   if name in roles['parameter_table_projection']:
    count=struct.unpack('<i',projected[roles['parameter_table_projection'][name]])[0]*2
    projected[name],offset=value(compact,offset,byname[name],count);assert projected[name]==full[name][:count*8]
   else:
    projected[name],offset=value(compact,offset,byname[name]);assert projected[name]==full[name],name
  for name in ('tsoil','heacap','heacon'):
   projected[name],offset=value(compact,offset,byname[name],nodes);assert projected[name]==full[name][:nodes*8],name
   assert not any(full[name][nodes*8:]),('Nonzero discarded inactive tail',name)
  for name in ('ipos_qtop','ipos_tetop','ipos_tebot','tetop','tebot'):
   projected[name],offset=value(compact,offset,byname[name]);assert projected[name]==full[name],name
  assert offset==len(compact)
  return dict(public_native_bytes_exact=ci,other_nine_owner_bytes_exact=len(common),other_nine_fields=387,thermal_active_physical_memory_diagnostics_and_parameters_exact=True,inactive_physical_tails_exact_zero=True,omitted_worker_fields=roles['worker_workspace'],thermal_codec_bytes=thermal_bytes)
 result=dict(status='RUNNING',head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),scope='Windows O0/O2 numeric and analytic annual366, numeric boundary cold369; Linux O0/O2 fresh full-private reference annual366. Each native comparison is within one host; no cross-host native-byte claim.',windows={},linux={})
 for opt in ('O0','O2'):
  root=a.work/('arch-state14-'+opt)
  for mode in ([a.mode]if a.mode else('numeric','analytic')):
   warm='numeric-native-warm04'if mode=='numeric'and opt=='O0'else'numeric-native03'if mode=='numeric'else'analytic-native-warm01';logical=f'arch-mod11-season-{opt}/{warm}/';ref=json.loads(retained(logical+'SEASON_ROWS.json'));water_logical=f'arch-mod11-season-{opt}/reference-numeric-native01/' if mode=='numeric' else logical;refwater=[json.loads(s)for s in retained(water_logical+'WATER_ROWS.jsonl').decode().splitlines()];path=root/(mode+'-five-years-v6'if a.five_years else mode+'-annual-dirty-restore-v4');physical=json.loads((path/'SEASON_ROWS.json').read_bytes());assert physical['grid_cm']==ref['grid_cm']and physical['rows']==ref['rows'][:last];assert [json.loads(s)for s in(path/'WATER_ROWS.jsonl').read_text().splitlines()]==refwater[:last]
   row=compare_native((path/'actual/witness-day-366.bin').read_bytes(),retained(logical+'actual/witness-day-366.bin'));row['daily_rows_exact']=last;row['all_annual_native_endpoints']={}
   for endpoint in (366,731,1096,1461,1827):
    if endpoint<=last:row['all_annual_native_endpoints'][str(endpoint)]=compare_native((path/f'actual/witness-day-{endpoint}.bin').read_bytes(),retained(logical+f'actual/witness-day-{endpoint}.bin'))
   result['windows'][opt+'-'+mode]=row
   if mode in ('numeric','analytic'):
    cold=root/(mode+'-cold-boundary-v4');assert json.loads((cold/'SEASON_ROWS.json').read_bytes())['rows']==ref['rows'][366:369];assert [json.loads(s)for s in(cold/'WATER_ROWS.jsonl').read_text().splitlines()]==refwater[366:369];row['cold_boundary_daily_rows_exact']=3
  descriptor=json.loads((D/'COMPACT14_CI_ARTIFACT_DESCRIPTORS.json').read_bytes());meta=next(x for x in descriptor['artifacts']if x['name']=='arch-compact14-'+opt);body=(a.work/'arch-state14-input-cache'/f'COMPACT_LINUX_{opt}_ORIGINAL.zip').read_bytes();assert H(body)==meta['digest'].split(':')[1]
  with zipfile.ZipFile(io.BytesIO(body))as z:
   assert z.testzip()is None;platform=json.loads(z.read('compact14/PLATFORM14.json'));assert platform['status']=='ACTUAL_COMPACT_ANNUAL_COLD_ROLLBACK_REFERENCE_AND_MEMORY_PASS'
   result['linux'][opt]=compare_native(z.read('compact14/annual/actual/witness-day-366.bin'),z.read('compact14/full-reference/actual/witness-day-366.bin'));result['linux'][opt]['platform']=platform
 result.update(status='ACTUAL_COMPACT_COMPLETE_NATIVE_OWNERS_AND_PHYSICAL_CONTINUATION_PASS',reference_archive_origins=origins,layout_measurement_sha256=H((a.work/'arch-state14-O2/codec-layout-v4/PROBE14.json').read_bytes()),not_canonical_admission=True)
 a.output.write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':main()
