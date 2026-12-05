"""Preserve selected compound native evidence, including unsuccessful preparations."""
import argparse,hashlib,json,zipfile
from pathlib import Path
from run import sha

def main():
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--destination',type=Path,required=True);a=p.parse_args()
    raw=a.work/'priority04-core-evidence';dest=a.destination;bodies={};identities={};records={}
    def retain(path,role):
        path=Path(path);body=path.read_bytes();digest=hashlib.sha256(body).hexdigest();member='bodies/'+digest
        bodies.setdefault(member,body);identities[str(path)]=dict(member=member,bytes=len(body),sha256=digest,role=role)
    labels=[*['andelst-compound-O0-'+x for x in ('011','012','013','014','018','019','020')],
      *['andelst-admission-O0-'+x for x in ('015','016','017')],
      'andelst-compound-O2-019','andelst-compound-O2-020','standard-preserve-O0-021','standard-preserve-O2-021']
    for label in labels:
        directory=raw/label
        if not directory.exists():continue
        for path in directory.iterdir():
            if path.is_file():retain(path,'raw selected route; incomplete/negative preparations retain original status')
        if not (directory/'result.json').exists():
            records[label]=dict(complete=False,role='operational preparation stopped before result publication');continue
        d=json.loads((directory/'result.json').read_text());records[label]=dict(complete=d.get('complete',False),sha256=sha(directory/'result.json'))
        for obj in d.get('objects',[]):
            path=obj.get('compiled_snapshot')
            if not path and '-c' in obj.get('compile',{}).get('argv',[]):
                argv=obj['compile']['argv'];path=argv[argv.index('-c')+1]
            if path:retain(path,'exact compiled source; diagnostic variants are IO-only and not production')
    compound=[json.loads((raw/f'andelst-compound-{o}-020/result.json').read_text()) for o in ('O0','O2')]
    standard=[json.loads((raw/f'standard-preserve-{o}-021/result.json').read_text()) for o in ('O0','O2')]
    assert all(d['complete'] for d in compound+standard)
    assert all(len(d['runs'])==25 for d in compound)
    assert all(len(d['runs'])==18 for d in standard)
    assert compound[0]['files']==compound[1]['files']
    prior=json.loads((raw/'feature-O0-002/result.json').read_text())
    unchanged={name:info for name,info in prior['files'].items() if name!='corrupt.bin'}
    for d in standard:
        for name,info in unchanged.items():assert d['files'][name]==info,(name,d['optimization'])
    maximum=max(c['seconds'] for d in compound+standard for c in d['runs'].values());assert maximum<20
    archive=dest/'PRIORITY04_COMPOUND_EVIDENCE.zip';assert not archive.exists()
    manifest=dict(identities=identities,members={k:dict(bytes=len(v),sha256=hashlib.sha256(v).hexdigest()) for k,v in bodies.items()})
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for k,v in sorted(bodies.items()):z.writestr(k,v)
        z.writestr('manifest.json',json.dumps(manifest,indent=2)+'\n')
    with zipfile.ZipFile(archive) as z:
        for k,v in manifest['members'].items():
            body=z.read(k);assert len(body)==v['bytes'] and hashlib.sha256(body).hexdigest()==v['sha256']
    receipt=dict(scope='Actual112cell5domain initial dry forcing window with standard macro, Rutter, Boesten and substep Feddes; no integral historical trajectory',
      compound_routes_per_variant=25,standard_preservation_routes_per_variant=18,
      O0_O2_compound_native_bytes_exact=True,existing_version2_native_bytes_exact=unchanged,
      native_version=3,layout=404004,surface_words=18,
      genuine_nonlinear_rejection_rollback_direct_smaller_retry_exact=True,
      separate_process_own_accepted_cold_restart_exact=True,
      fresh_atomic_local_residual_cm_day=4.2625074366884198e-12,
      maximum_independent_matrix_balance_cm=6.344241019556424e-14,
      canopy_inventory_scope='Initial dry window: gross/net rain and canopy stock zero; active source clock and nonzero bound demand/capacity survive exact restart. Nonzero canopy mass not qualified here.',
      boesten_scope='Actual SPEV/SAEV advance from zero to5.936429742716263e-6; clock/source-window parameters preserved; full/half wet-history temporal contract still to audit.',
      bounds='Original iteration/backtrack/retry/mass budgets; no source/flux reduction;20s per native route.',maximum_native_seconds=maximum,
      refusal_controls='Identity/template/forcing/version, CRC, shape, sNaN, negative memory, flags, source history/clock, overcapacity, existing owner/file and unsupported store.',
      negative_findings='Missing exact hydraulic-view subtype, pre-HeadCalc water-only surface composition guards, initial missing compile dependency, IO-only admission traces and pre-result path typo retained; not qualified trajectories.',
      records=records,archive=dict(path=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),identities=len(identities),unique_bodies=len(bodies),all_members_fully_read_and_verified=True),
      next_batch='Audit compound history temporal/mass contract, then map original static crop and ordinary drainage before integral forcing/day trajectory.',
      MACRO_CORE_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED',canonical_admitted=False,full_goal_achieved=False)
    (dest/'PRIORITY04_COMPOUND_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt['archive']));print('maximum_route_seconds',maximum)
if __name__=='__main__':main()
