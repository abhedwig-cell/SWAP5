"""Preserve atomic canopy/macro interface evidence without a historical claim."""
import argparse,hashlib,json,zipfile,subprocess
from pathlib import Path
from run import ROOT,sha
def main():
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--destination',type=Path,required=True);a=p.parse_args()
    raw=a.work/'priority04-core-evidence';dest=a.destination;bodies={};identities={};records={};final=[]
    def retain(path,role):
        path=Path(path);body=path.read_bytes();digest=hashlib.sha256(body).hexdigest();member='bodies/'+digest
        bodies.setdefault(member,body);identities[str(path)]=dict(member=member,bytes=len(body),sha256=digest,role=role)
    labels=['surface-rain-negative-O0-022','surface-rain-negative-O2-022','surface-rain-O0-023','surface-rain-O0-024',
      'surface-rain-O0-025','surface-rain-O2-025',*[f'surface-{s}-{o}-026' for s in ('rain','canopy','original') for o in ('O0','O2')],
      'standard-preserve-O0-027','standard-preserve-O2-027']
    for label in labels:
        directory=raw/label
        for path in directory.iterdir():
            if path.is_file():retain(path,'raw route, negative/partial outcomes preserve original status')
        d=json.loads((directory/'result.json').read_text());records[label]=dict(complete=d['complete'],sha256=sha(directory/'result.json'))
        for x in d['objects']:
            path=x.get('compiled_snapshot');argv=x.get('compile',{}).get('argv',[])
            if not path and '-c' in argv:path=argv[argv.index('-c')+1]
            if path:retain(path,'exact compiled source')
        if label.endswith(('026','027')):assert d['complete'];final.append(d)
    source_files=subprocess.check_output(['git','diff','--name-only','21c001fca2','--','src','tests/macro_core','integration/macro-core-priority04'],cwd=ROOT,text=True).splitlines()
    source_files+=['tests/macro_core/surface_batch.py','tests/macro_core/preserve_surface_runtime.py','integration/macro-core-priority04/SURFACE_ATOMIC_CONTRACT.md']
    for name in set(source_files):retain(ROOT/name,'qualified source/recipe/contract postimage')
    load=lambda label:json.loads((raw/label/'result.json').read_text())
    for s in ('rain','canopy','original'):
        x,y=[load(f'surface-{s}-{o}-026') for o in ('O0','O2')]
        assert x['files']==y['files'] and len(x['runs'])==len(y['runs'])==25
    assert load('surface-original-O0-026')['files']==load('andelst-compound-O0-020')['files']
    before=load('standard-preserve-O0-021')['files']
    for o in ('O0','O2'):assert load(f'standard-preserve-{o}-027')['files']==before
    maximum=max(c['seconds'] for d in final for c in d['runs'].values());assert maximum<20
    total=max(abs(float(line.split()[-1])) for d in final for c in d['runs'].values() for line in c['stdout'].splitlines() if 'ANDELST_SURFACE_TOTAL_INVENTORY ' in line)
    archive=dest/'PRIORITY04_SURFACE_RUNTIME_EVIDENCE.zip';assert not archive.exists()
    manifest=dict(identities=identities,members={k:dict(bytes=len(v),sha256=hashlib.sha256(v).hexdigest()) for k,v in bodies.items()})
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for k,v in sorted(bodies.items()):z.writestr(k,v)
        z.writestr('manifest.json',json.dumps(manifest,indent=2)+'\n')
    with zipfile.ZipFile(archive) as z:
        for k,v in manifest['members'].items():
            body=z.read(k);assert len(body)==v['bytes'] and hashlib.sha256(body).hexdigest()==v['sha256']
    receipt=dict(scope='Selected water-only Rutter/Boesten/standard macro atomic ownership;112cell verification perturbations plus original dry byte control, not historical period',
      cases=['rain0.1cm/day, original initial canopy0','dry forcing, initial canopy0.0013cm','original dry zero-canopy context'],
      compound_routes_per_case_per_variant=25,standard_routes_per_variant=18,
      O0_O2_native_bytes_exact=True,original_dry_native_bytes_exact=True,version2_standard_and_macro_off_bytes_exact=True,
      real_rejection_rollback_direct_smaller_retry_and_cold_exact=True,
      independent_matrix_macro_canopy_pond_total_inventory=True,maximum_independent_total_residual_cm=total,maximum_native_seconds=maximum,
      unchanged='Physical Rutter/Boesten/macro laws, original nonlinear/backtrack/retry/mass budgets; no flux reduction or artificial heat.',
      negative_roles='O0/O2missing atomic canopy receipt; intermediate duplicate preferential input correctly mass-rejected; dry-memory assertion inappropriate for rewetting corrected only in verification caller.',
      records=records,archive=dict(path=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),identities=len(identities),unique_bodies=len(bodies),all_members_fully_read_and_verified=True),
      next_batch='Original static crop and normal drainage input mapping; then bounded full forcing window and canopy transition before historical day/period.',
      MACRO_CORE_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED',canonical_admitted=False,full_goal_achieved=False)
    (dest/'PRIORITY04_SURFACE_RUNTIME_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt['archive']));print('maximum_route_seconds',maximum)
if __name__=='__main__':main()
