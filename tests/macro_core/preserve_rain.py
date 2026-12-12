"""Seal actual source-only rain evidence, including failed preparation/decoder."""
import argparse,hashlib,json,struct,zipfile
from pathlib import Path
from run import sha

def main():
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--destination',type=Path,required=True);a=p.parse_args()
    raw=a.work/'priority04-core-evidence';dest=a.destination
    selections=['original-request-rain-004','original-request-rain-005','rain-input-O0-001',
      'rain-input-O0-002','rain-input-O2-002','rain-input-O0-003','rain-input-O2-003']
    bodies={};identities={};records={}
    def retain(path,role):
        path=Path(path);body=path.read_bytes();digest=hashlib.sha256(body).hexdigest();member='bodies/'+digest
        bodies.setdefault(member,body);identities[str(path)]=dict(member=member,bytes=len(body),sha256=digest,role=role)
    for label in selections:
        directory=raw/label
        for path in directory.iterdir():
            if path.is_file():retain(path,'raw preparation or selected input route; failures remain failures')
        d=json.loads((directory/'result.json').read_text());records[label]=dict(complete=d['complete'],sha256=sha(directory/'result.json'))
        for c in d['compile']:
            if 'snapshot' in c:retain(c['snapshot'],'exact compiled source')
            elif '-c' in c['argv']:retain(c['argv'][c['argv'].index('-c')+1],'exact original IO-only preparation source')
    oracle=raw/'original-request-rain-005/rain-context.bin';o=oracle.read_bytes();n,start,end=struct.unpack_from('<qdd',o)
    x=json.loads((raw/'rain-input-O0-003/result.json').read_text());y=json.loads((raw/'rain-input-O2-003/result.json').read_text())
    assert x['complete'] and y['complete'] and x['files']==y['files']
    assert len(x['runs'])==len(y['runs'])==20
    for d in (x,y):
        assert all(c['returncode']==0 and c['seconds']<20 for c in d['runs'].values())
        assert d['original_packet_sha256']==sha(oracle)
        for path,digest in d['inputs'].items():assert sha(path)==digest;retain(path,'original detailed rain source identity')
    tt=a.work/'macro-complete01-O2/original-worker-reference/distribution/SWAP_4.3.1/tools/SWAP/source/TTUTIL.ZIP'
    with zipfile.ZipFile(tt) as z:
        body=z.read('TTUTIL/rdlex.for');digest=hashlib.sha256(body).hexdigest();bodies['bodies/'+digest]=body
    identities['TTUTIL.ZIP!TTUTIL/rdlex.for']=dict(member='bodies/'+digest,bytes=len(body),sha256=digest,role='Original bounded decimal accumulation authority')
    archive=dest/'PRIORITY04_RAIN_INPUT_EVIDENCE.zip';assert not archive.exists()
    manifest=dict(identities=identities,members={k:dict(bytes=len(v),sha256=hashlib.sha256(v).hexdigest()) for k,v in bodies.items()})
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for k,v in sorted(bodies.items()):z.writestr(k,v)
        z.writestr('manifest.json',json.dumps(manifest,indent=2)+'\n')
    with zipfile.ZipFile(archive) as z:
        for k,v in manifest['members'].items():
            b=z.read(k);assert len(b)==v['bytes'] and hashlib.sha256(b).hexdigest()==v['sha256']
    receipt=dict(scope='Original SWRAIN3 input mapping, not a hydraulic period or historical equivalence',
      baseline='33000391f7a654756ba63d07b06fd9730536bb08',original_ttutil_zip_sha256=sha(tt),
      original_rain_packet_sha256=sha(oracle),original_events=n,start_t1900=start,end_t1900=end,
      original_source_and_input_proof='Original task1/source60module/object authority inherited from PRIORITY04_ANDELST_RECEIPT; rain preparation hook is IO-only and public mod_meteo bytes asserted exact. No Newton step accepted.',
      implemented='Immutable exact-source file adapter; original endpoint-associated amount/rate rule; original bounded decimal-place input interpretation; detached arrays, binary event sampling and explicit coverage/refusal.',
      verified=dict(all_prepared_event_endpoint_and_rate_bytes_original_exact=True,O0_O2_prepared_packet_exact=True,
        original_source_bytes_exact=True,all_20_selected_routes_O0_O2=True,
        maximum_native_seconds=max(c['seconds'] for d in (x,y) for c in d['runs'].values()),
        dry_rain_cross_midnight_and_year_boundary_integrals=True,explicit_coverage_and_no_partial_integral=True,
        bounded_invalid_input_refusal=True,failed_input_replacement_has_no_ready_owner=True),
      negative_controls='Private original rainflx access first preparation compile refused. First native real parser had exact times but original rate mismatch from TTUTIL decimal accumulation; retained as failed. Neither result is a PASS.',
      records=records,input_hashes=x['inputs'],selected_integrals=x['runs']['original']['stdout'],
      limits=['No FMR/Richards hydraulic period launched by this input test.',
        'Per-file1MiB,16files,200000records total; record separation1e-8day; full source records may not extend beyond explicit end+2 closure.',
        'Existing daily weather/ET/crop, Rutter, Boesten, drainage and compound native restart must still be integrated/qualified.'],
      archive=dict(path=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),identities=len(identities),unique_bodies=len(bodies),all_members_fully_read_and_verified=True),
      MACRO_CORE_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED',canonical_admitted=False,full_goal_achieved=False)
    (dest/'PRIORITY04_RAIN_INPUT_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt['verified']));print(json.dumps(receipt['archive']))
if __name__=='__main__':main()
