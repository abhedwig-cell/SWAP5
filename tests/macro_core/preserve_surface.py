"""Preserve actual source-only surface mapping and CRLF reference controls."""
import argparse,hashlib,json,zipfile
from pathlib import Path
from run import sha

def main():
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--destination',type=Path,required=True);a=p.parse_args()
    raw=a.work/'priority04-core-evidence';dest=a.destination;bodies={};identities={};records={}
    def retain(path,role):
        path=Path(path);body=path.read_bytes();digest=hashlib.sha256(body).hexdigest();member='bodies/'+digest
        bodies.setdefault(member,body);identities[str(path)]=dict(member=member,bytes=len(body),sha256=digest,role=role)
    labels=['original-request-demand-006','original-request-surface-007','demand-input-O0-001',
      'demand-input-O0-002','demand-input-O0-003','demand-input-O0-004','demand-input-O2-004',
      'rain-input-O0-004','rain-input-O2-004']
    for label in labels:
        directory=raw/label
        for path in directory.iterdir():
            if path.is_file():retain(path,'raw preparation, mapping or negative control; incomplete routes remain incomplete')
        d=json.loads((directory/'result.json').read_text());records[label]=dict(complete=d['complete'],sha256=sha(directory/'result.json'))
        compiles=[*d['compile']]+([d['reference_compile']] if 'reference_compile' in d else [])
        for c in compiles:
            if 'snapshot' in c:retain(c['snapshot'],'exact compiled source')
            elif '-c' in c['argv']:retain(c['argv'][c['argv'].index('-c')+1],'exact original IO-only preparation source')
    source=json.loads((raw/'original-request-surface-007/result.json').read_text())
    previous=json.loads((raw/'original-request-rain-005/result.json').read_text())
    assert source['payload_sha256']==previous['payload_sha256']
    assert source['rain_context']['sha256']==previous['rain_context']['sha256']
    assert source['root_context']['sha256']==previous['root_context']['sha256']
    module_proof={};maximum=0
    x=json.loads((raw/'demand-input-O0-004/result.json').read_text());y=json.loads((raw/'demand-input-O2-004/result.json').read_text())
    assert x['complete'] and y['complete'] and x['files']==y['files']
    for opt in ('O0','O2'):
        d=json.loads((raw/('demand-input-'+opt+'-004/result.json')).read_text())
        assert len(d['runs'])==5
        assert all(c['returncode']==0 for k,c in d['runs'].items() if k!='reference-crlf-negative')
        assert d['runs']['reference-crlf-negative']['returncode']!=0
        for path,digest in d['inputs'].items():assert sha(path)==digest;retain(path,'original source input')
        new=a.work/('priority04-canonical-'+opt)/'rain-input-004/mod_swap_daily_weather_file_adapter.mod'
        old=a.work/('priority04-canonical-'+opt)/'demand-input-004/mod_swap_daily_weather_file_adapter.mod'
        assert sha(new)==sha(old);module_proof[opt]=dict(canonical=sha(old),modified=sha(new),exact=True)
        rain=json.loads((raw/('rain-input-'+opt+'-004/result.json')).read_text())
        assert rain['complete'] and len(rain['runs'])==20
        assert (raw/('rain-input-'+opt+'-004/prepared-rain.bin')).read_bytes()==(raw/'original-request-rain-005/rain-context.bin').read_bytes()
        maximum=max(maximum,*[c['seconds'] for z in (d,rain) for c in z['runs'].values()])
    assert maximum<20
    point_rows=[c['stdout'].split() for d in (x,y) for key,c in d['runs'].items() if key!='reference-crlf-negative']
    actual_difference=max(abs(float(row[2])) for row in point_rows)
    et_difference=float(x['runs']['file']['stdout'].split()[3])
    archive=dest/'PRIORITY04_SURFACE_INPUT_EVIDENCE.zip';assert not archive.exists()
    manifest=dict(identities=identities,members={k:dict(bytes=len(v),sha256=hashlib.sha256(v).hexdigest()) for k,v in bodies.items()})
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for k,v in sorted(bodies.items()):z.writestr(k,v)
        z.writestr('manifest.json',json.dumps(manifest,indent=2)+'\n')
    with zipfile.ZipFile(archive) as z:
        for k,v in manifest['members'].items():
            body=z.read(k);assert len(body)==v['bytes'] and hashlib.sha256(body).hexdigest()==v['sha256']
    receipt=dict(scope='Original first prepared ET/Rutter/Boesten forcing and CRLF input mapping, not coupled historical period',
      canonical_base='33000391f7a654756ba63d07b06fd9730536bb08',original_demand_context=source['demand_context'],
      original_surface_result=source['surface_result'],previous_macro_root_rain_request_packets_exact=True,
      comparison='Per field8epsilon*max(1e-6,abs(original)); input/operation rounding only. Coupled mass/residual/budgets unchanged.',
      maximum_actual_surface_rate_or_memory_difference=actual_difference,
      native_weather_ETref_difference_from_TTUTIL_mm_day=et_difference,
      O0_O2_output_bytes_exact=True,existing_components_unchanged=['mod_reference_et_demand_process','mod_rutter_interception_process','mod_restricted_surface_evaporation'],
      weather_change='Only terminal CR stripped from parsing copy; exact source bytes retained. Original canonical LF outputs bit exact; its actual original CRLF refusal retained in O0/O2.',
      public_weather_module_bytes=module_proof,all20_rain_routes_O0_O2_after_CRLF_fix=True,maximum_native_seconds=maximum,
      records=records,negative_controls='Original caller day type compile failure; actual original CRLF refusal; false module-byte mismatch caused solely by renamed reference source basename. All retained as incomplete or negative, not PASS.',
      next_batch='Compose actual canopy/Boesten/root with macro through existing FMR owner and full compound restart, then map original static crop and normal drainage before day/period route.',
      archive=dict(path=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),identities=len(identities),unique_bodies=len(bodies),all_members_fully_read_and_verified=True),
      MACRO_CORE_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED',canonical_admitted=False,full_goal_achieved=False)
    (dest/'PRIORITY04_SURFACE_INPUT_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt['archive']));print('maximum_route_seconds',maximum)
if __name__=='__main__':main()
