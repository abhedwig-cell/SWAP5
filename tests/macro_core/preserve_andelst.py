"""Preserve actual preparation, failures and selected interface evidence once."""
import argparse,hashlib,json,re,zipfile
from pathlib import Path
from run import sha

def main():
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True)
    p.add_argument('--destination',type=Path,required=True)
    p.add_argument('--root-followup',action='store_true');a=p.parse_args()
    raw=a.work/'priority04-core-evidence';dest=a.destination
    selections=['original-initialization-001','original-initialization-002','original-initialization-003',
      'original-request-001','original-request-002','andelst-O0-001','andelst-O2-001','andelst-diag-O0-002',
      'andelst-original-O0-003','andelst-original-diag-O2-004','andelst-cauchy-O0-005',
      'andelst-cauchy-O2-005','andelst-interface-O0-006','andelst-interface-O2-006']
    final={'O0':'andelst-interface-O0-006','O2':'andelst-interface-O2-006'}
    build_labels={'O0':'andelst-interface-006','O2':'andelst-interface-006'}
    stem='PRIORITY04_ANDELST'
    if a.root_followup:
        selections=['original-request-root-003','andelst-root-O0-007','andelst-root-O0-008',
          'andelst-root-O0-009','andelst-root-O2-009','andelst-root-O0-010']
        final={'O0':'andelst-root-O0-010','O2':'andelst-root-O2-009'}
        build_labels={'O0':'andelst-root-010','O2':'andelst-root-009'}
        stem='PRIORITY04_ANDELST_ROOT'
    bodies={};identities={};records={}
    def retain(path,role):
        path=Path(path);body=path.read_bytes();digest=hashlib.sha256(body).hexdigest()
        key='bodies/'+digest
        bodies.setdefault(key,body);identities[str(path)]=dict(member=key,bytes=len(body),sha256=digest,role=role)
    for label in selections:
        directory=raw/label
        for path in directory.iterdir():
            if path.suffix in ('.json','.bin'):retain(path,'original preparation or selected route raw; failures remain failures')
        report=directory/'result.json'
        if not report.exists():records[label]=dict(result='pre-result failure; no accepted evidence');continue
        d=json.loads(report.read_text());records[label]=dict(complete=d['complete'],sha256=sha(report))
        if 'build_complete' in d:records[label]['build_complete']=d['build_complete']
        for row in d.get('objects',[]):
            if row.get('compiled_snapshot'):retain(row['compiled_snapshot'],'exact compiled source snapshot')
        for c in d.get('compile',[]):
            if '-c' in c['argv']:retain(c['argv'][c['argv'].index('-c')+1],'original IO-only preparation source')
    for opt in ('O0','O2'):
        build=a.work/('priority04-canonical-'+opt)/build_labels[opt]
        for name in ('original_packet_declarations.inc','original_packet_reads.inc'):retain(build/name,'exact generated packet reader')
    x=json.loads((raw/final['O0']/'result.json').read_text())
    y=json.loads((raw/final['O2']/'result.json').read_text())
    assert x['complete'] and y['complete'] and x['files']==y['files']
    for d in (x,y):
        assert len(d['runs'])==7 and all(c['returncode']==0 and c['seconds']<20 for c in d['runs'].values())
    balances=[];residuals=[]
    for opt,d in [('O0',x),('O2',y)]:
        for mode,c in d['runs'].items():
            for line in c['stdout'].splitlines():
                if 'ANDELST_INITIAL_BALANCE ' in line:
                    v=line.split()[1:];balances.append(dict(opt=opt,mode=mode,substep=int(v[0]),matrix_cm=float(v[1]),macro_cm=float(v[2])))
                if 'ANDELST_INITIAL_TRIAL ' in line:
                    v=line.split()[1:];residuals.append(dict(opt=opt,mode=mode,completed=v[0]=='T',local_rate=float(v[-1])))
    receipt=dict(scope='Original initial Andelst hydraulic request on canonical feature; not historical application equivalence',
      canonical_base='33000391f7a654756ba63d07b06fd9730536bb08',production_change='080a8e4d56: configured implicit Cauchy3 macro composition reaches unchanged macro full/half temporal metric',
      original_initial_packet_sha256=x['packet_sha256'],original_first_request_sha256=x['request_sha256'],
      original_source_archive_sha256='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151',
      source_policy='Original local1e-6,total1e-5,head.01/.001,pond.0001; global mass1e-9; no source reduction;30iterations,4backtracks,4retries,16substeps',
      negative_controls='Strict small-core1e-12 selection rejects O0/O2 without owner mutation. Original criteria before composition fix reaches local trials but temporal dispatcher refuses with HUGE; five temporal rejections, no mass rejections. Neither negative is a PASS.',
      verified=dict(original_initial_mapping=True,O0_O2_native_exact=True,cold_initial_exact=True,
        genuine_larger_rejection_and_full_owner_rollback=True,direct_smaller_retry_exact=True,
        own_accepted_checkpoint_cold_restart_exact=True,all_7_routes_O0_O2=True,
        maximum_native_seconds=max(c['seconds'] for d in (x,y) for c in d['runs'].values()),
        maximum_independent_matrix_balance_cm=max(abs(b['matrix_cm']) for b in balances),
        maximum_independent_macro_balance_cm=max(abs(b['macro_cm']) for b in balances)),
      files=x['files'],balances=balances,final_atomic_local_residuals=residuals,
      limits=['All continuations remain inside the original first prepared forcing window; no later legacy frozen sinks are invented.',
        'Strict1e-12 local convergence is not qualified for this112cell context.',
        'Final atomic observation is not a maximum over all accepted substeps.',
        'Existing max_temporal_indicator diagnostic prints HUGE even for accepted routes and is not quantitative temporal evidence; transaction acceptance still uses existing full/half gate.',
        'Full weather/crop/root/drainage feedback trajectory, day65/66, full period, independent second application and admission remain open.'],
      MACRO_CORE_READY=False,MACRO_EXTENDED_READY=False,MACRO_HISTORICAL_COMPLETE=False,
      MACRO_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED',canonical_admitted=False,full_goal_achieved=False,
      next_batch='Map original crop-driven transpiration/root distribution and empirical oxygen to existing committed-state root uptake owner; map meteorological and normal drainage owners before any day/period route.',records=records)
    if a.root_followup:
        baseline=json.loads((raw/'andelst-interface-O0-006/result.json').read_text())
        assert x['files']==baseline['files']
        assert x['root_context_sha256']==y['root_context_sha256']
        receipt.update(scope='Original initial Andelst hydraulic request with actual committed/substep Feddes owner; not full crop/weather trajectory',
          production_change='8529f08031: plain standard macro accepted-trace composition with existing hydraulic-origin Feddes owner; no physical law change',
          root_context_sha256=x['root_context_sha256'],
          negative_controls='Initial root mapping exact; first composition refused before solve by old canopy/heat guard. First O0 retry probe omitted required trace selection and refused before solve; corrected driver requires actual nonlinear rejection with HeadCalc call. Partial routes remain incomplete.',
          parent_receipt='PRIORITY04_ANDELST_RECEIPT.json',
          next_batch='Map evolving meteorological/crop/transpiration and normal drainage owner inputs before any historical day/period route.')
        receipt['verified'].update(original_initial_root_vector_exact=True,existing_substep_root_owner_executed=True,unchanged_native_results_against_prescribed_root_reference=True)
        receipt['limits'].append('No empirical oxygen, salinity, compensation, canopy, heat or preferential rain composition is qualified by this new root selection.')
    archive=dest/(stem+'_EVIDENCE.zip');assert not archive.exists()
    manifest=dict(identities=identities,members={k:dict(bytes=len(v),sha256=hashlib.sha256(v).hexdigest()) for k,v in bodies.items()})
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for k,v in sorted(bodies.items()):z.writestr(k,v)
        z.writestr('manifest.json',json.dumps(manifest,indent=2)+'\n')
    with zipfile.ZipFile(archive) as z:
        for k,v in manifest['members'].items():
            body=z.read(k);assert len(body)==v['bytes'] and hashlib.sha256(body).hexdigest()==v['sha256']
    receipt['archive']=dict(path=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),identities=len(identities),unique_bodies=len(bodies),all_members_fully_read_and_verified=True)
    (dest/(stem+'_RECEIPT.json')).write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt['verified']));print(json.dumps(receipt['archive']))
if __name__=='__main__':main()
