"""Preserve one coherent rain/drainage/GWL qualification batch and its negatives."""
import argparse,hashlib,json,math,struct,subprocess,zipfile
from pathlib import Path
from run import ROOT,sha
def main():
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--destination',type=Path,required=True);a=p.parse_args()
    raw=a.work/'priority04-core-evidence';bodies={};identities={};records={};final=[]
    def retain(path,role):
        path=Path(path);body=path.read_bytes();digest=hashlib.sha256(body).hexdigest();member='bodies/'+digest
        bodies.setdefault(member,body);identities[str(path)]=dict(member=member,bytes=len(body),sha256=digest,role=role)
    labels=[*[f'rain-transition-{o}-034' for o in ('O0','O2')], 'original-drainage-O2-035','drainage-admission-O2-036',
      *[f'original-drainage-{o}-037' for o in ('O0','O2')],'drainage-admission-O0-038',
      *[f'original-drainage-{o}-039' for o in ('O0','O2')],*[f'drainage-gwl-{o}-040' for o in ('O0','O2')],
      *[f'no-drain-gwl-{o}-041' for o in ('O0','O2')],*[f'macro-gwl-{o}-042' for o in ('O0','O2')],
      *[f'gwl-standard-{o}-043' for o in ('O0','O2')],*[f'drainage-gwl-final-{o}-044' for o in ('O0','O2')],
      *[f'gwl-refine-{o}-045' for o in ('O0','O2')],*[f'gwl-standard-final-{o}-046' for o in ('O0','O2')],
      'gwl-old-adapter-048',*[f'gwl-grid-{o}-{n}-049' for o in ('O0','O2') for n in (4,8)]]
    for label in labels:
        directory=raw/label;d=json.loads((directory/'result.json').read_text());records[label]=dict(complete=d['complete'],sha256=sha(directory/'result.json'))
        for path in directory.iterdir():
            if path.is_file():retain(path,'raw route; negative, diagnostic and earlier superseded roles remain distinct')
        for x in d.get('objects',[]):
            path=x.get('compiled_snapshot');argv=x.get('compile',{}).get('argv',[])
            if not path and '-c' in argv:path=argv[argv.index('-c')+1]
            if path:retain(path,'exact compiled source')
    load=lambda label:json.loads((raw/label/'result.json').read_text())
    words=lambda path:struct.unpack('<'+str((path.stat().st_size-4)//8)+'q',path.read_bytes()[:-4])
    diff=lambda left,right:[i for i,(x,y) in enumerate(zip(words(left),words(right))) if x!=y]
    maximum=0;maximum_gwl=0;maximum_total=0;standard_proof={};time_proof={}
    for o in ('O0','O2'):
        for label in (f'macro-gwl-{o}-042',f'drainage-gwl-final-{o}-044'):
            d=load(label);assert d['complete'];assert all(c['returncode']==0 for c in d['runs'].values())
            for c in d['runs'].values():
                maximum=max(maximum,c['seconds'])
                for line in c['stdout'].splitlines():
                    if 'ANDELST_GROUNDWATER_PROFILE ' in line:maximum_gwl=max(maximum_gwl,abs(float(line.split()[-1])))
                    if 'ANDELST_SURFACE_TOTAL_INVENTORY ' in line:maximum_total=max(maximum_total,abs(float(line.split()[-1])))
            final.append(d)
        d=load(f'gwl-standard-final-{o}-046');assert d['complete'] and len(d['runs'])==19
        maximum=max(maximum,*[c['seconds'] for c in d['runs'].values()])
        before=raw/'standard-preserve-O0-027';after=raw/f'gwl-standard-final-{o}-046'
        assert sha(before/'matrix-off.bin')==sha(after/'matrix-off.bin')
        standard_proof[o]={}
        for name in ('rain-checkpoint.bin','rain-direct.bin','rain-cold.bin','drainage-checkpoint.bin','drainage-direct.bin','drainage-cold.bin','wetdry-checkpoint.bin','wetdry-direct.bin','wetdry-cold.bin'):
            changed=diff(before/name,after/name);assert changed==[25],(name,changed);standard_proof[o][name]=changed
        d=load(f'gwl-refine-{o}-045');assert d['complete'] and d['selected_refinement_decreases'];time_proof[o]=d['adjacent_differences']
        for n in (4,8):
            d=load(f'gwl-grid-{o}-{n}-049');assert d['complete']
            assert diff(raw/f'grid{n}-{o}-001/final.bin',raw/f'gwl-grid-{o}-{n}-049/final.bin')==[25]
        for name in ('dry-window-checkpoint.bin','forcing-window-transition-final.bin'):
            assert diff(raw/f'macro-gwl-{o}-042'/name,raw/f'drainage-gwl-final-{o}-044'/name)==[3]
        negative=load(f'no-drain-gwl-{o}-041');assert not negative['complete']
        assert 'stored groundwater lies on accepted zero-pressure surface' in negative['runs']['forcing-window-transition']['stdout']
    assert load('macro-gwl-O0-042')['files']==load('macro-gwl-O2-042')['files']
    assert load('drainage-gwl-final-O0-044')['files']==load('drainage-gwl-final-O2-044')['files']
    assert load('gwl-standard-final-O0-046')['files']==load('gwl-standard-final-O2-046')['files']
    assert maximum<20 and maximum_gwl<=1e-12 and maximum_total<=1e-10
    old=load('gwl-old-adapter-048');assert old['expected_refusal'] and old['public_module_bytes_exact']
    retain(a.work/'priority04-canonical-O0/gwl-old-adapter-047/mod_macropore_standard_rate_adapter.f90','old source from observer stdout/stderr assertion error; not a dynamic model run')
    retain(a.work/'priority04-canonical-O0/gwl-old-adapter-048/mod_macropore_standard_rate_adapter.f90','actual compiled old-adapter negative source')
    source_files=subprocess.check_output(['git','diff','--name-only','HEAD','--','src','tests/macro_core'],cwd=ROOT,text=True).splitlines()
    source_files+=['tests/macro_core/drain_mapping.py','tests/macro_core/negative_gwl_adapter.py','tests/macro_core/preserve_drainage_gwl.py','integration/macro-core-priority04/DRAINAGE_GROUNDWATER_CONTRACT.md']
    for name in set(source_files):retain(ROOT/name,'qualified production/test source and contract postimage')
    reference=a.work/'macro-complete01-O2/original-worker-reference'
    for name in ('drainage.f90','calcgwl.f90'):retain(reference/'build/swap-selected'/name,'original physical equation authority')
    retain(reference/'distribution/SWAP_4.3.1/cases/3.macroporeflow/swap.dra','original input authority')
    archive=a.destination/'PRIORITY04_DRAINAGE_GWL_EVIDENCE.zip';assert not archive.exists()
    manifest=dict(identities=identities,members={k:dict(bytes=len(v),sha256=hashlib.sha256(v).hexdigest()) for k,v in bodies.items()})
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for k,v in sorted(bodies.items()):z.writestr(k,v)
        z.writestr('manifest.json',json.dumps(manifest,indent=2)+'\n')
    with zipfile.ZipFile(archive) as z:
        for k,v in manifest['members'].items():
            body=z.read(k);assert len(body)==v['bytes'] and hashlib.sha256(body).hexdigest()==v['sha256']
    receipt=dict(scope='Original initial112cell5domain dry prefix then actual rain onset, ordinary DRAMET3/DIVDRA composition and general groundwater publication; no full day/period.',
      outcome='SELECTED_INTERFACE_AND_PREFIX_QUALIFIED_FULL_APPLICATION_OPEN',end_days=.8684999999964493,
      own_accepted_cold_and_O0_O2_native_exact=True,normal_drainage_fixture=load('drainage-gwl-final-O2-044')['original_drainage'],
      normal_drainage_activity='Owner executes every physical origin; source initial scalar0and actual prefix scalar0. Hydrostatic module queries additionally qualify0,.002,.01cm/day and scalar-conserving partition. Active-drainage field trajectory is not claimed.',
      general_correction='Publish existing source option-1 groundwater projection after every macro solve, independent of drainage; interpret source999as absent matrix saturated zone.',
      maximum_zero_pressure_surface_residual_cm=maximum_gwl,maximum_independent_rain_inventory_residual_cm=maximum_total,
      maximum_native_seconds=maximum,standard_routes_per_variant=19,standard_native_word_changes=standard_proof,
      macro_off_native_exact=True,zero_drain_switch_physical_memory_words_exact=True,
      time_refinement=time_proof,grid_2_4_8_inventories_exact_to_previous=True,
      negative_roles='Heat-only outer/execution admission gates; preliminary first query used pond scalar0instead of sourceGWL-80.9 (initial exact mapping separately passed); stale no-drain GWL repro O0/O2; old999full-saturation module repro; observer checked stdout before correcting to stdout+stderr.',
      supersession='Earlier no-drain Andelst balance/native bytes remain evidence of their encoded frozen-GWL operator, but are superseded for profile-consistent macro trajectory interpretation. No historical qualification is inherited.',
      next_batch='Original fixed crop/daily weather and canopy-capacity/source intersection; bounded first day boundary and own native restart before full historical period and independent application.',
      records=records,archive=dict(path=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),identities=len(identities),unique_bodies=len(bodies),all_members_fully_read_and_verified=True),
      MACRO_CORE_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED',canonical_admitted=False,full_goal_achieved=False)
    (a.destination/'PRIORITY04_DRAINAGE_GWL_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt['archive']));print('maximum_route_seconds',maximum)
if __name__=='__main__':main()
