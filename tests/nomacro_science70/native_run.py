"""Current distributed-water energy producer, with exact local proof and source scope."""
import argparse,contextlib,hashlib,io,json,subprocess,sys,time,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science70.source_inverse import inverse
from tests.nomacro_science70.run_ports import main as build
from tests.nomacro_science70.read_joint import main as read
BASE='34643fac0681eea292d1165b10875eda269c7297'
CHANGED=json.loads((Path(__file__).parent/'SOURCE_DERIVATION_V1.json').read_bytes())['files']
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def preflight(output):
    actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain') and not git('for-each-ref','--format=%(refname)','refs/replace')
    git('merge-base','--is-ancestor',BASE,actual);old=tree(BASE);now=tree(actual)
    for path in CHANGED:assert inverse(path,git('show',actual+':'+path))==git('show',BASE+':'+path)
    for path,entry in old.items():
        if path not in CHANGED:assert now.get(path)==entry,('Changed admitted source',path)
        else:assert now[path].rsplit(' ',1)[0]==entry.rsplit(' ',1)[0]
    added=sorted(set(now)-set(old))
    for path in added:assert path.startswith(('tests/nomacro_science70/','integration/nomacro-science70/')) or path=='.github/workflows/nomacro-science70.yml',path
    c=json.loads(git('show',actual+':integration/nomacro-science70/LOCAL_CUSTODY.json'));raw=git('show',c['data']+':'+c['path']);assert len(raw)==c['bytes'] and H(raw)==c['sha256']
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'));result=mf['local_result']
        assert mf['local_O0_O2_independently_qualified'] and not mf['native_four_qualified'] and not mf['whole_SWAP_energy_qualified']
        for row in mf['files'].values():b=z.read(row['member']);assert len(b)==row['bytes'] and H(b)==row['sha256']
        models=result['all_model_source_maps_exact']
        # Batch actual blobs; scientific/model assertions and exact hashes are unchanged.
        paths=list(models)+['tests/nomacro_science70/read_joint.py','tests/nomacro_science70/run_ports.py']
        payload=git_batch(actual,paths)
        for path,pin in models.items():assert H(payload[path])==pin,('Changed locally qualified model',path)
        for path in paths[-2:]:assert H(payload[path])==mf['files']['actual-source/'+path]['sha256']
        assert result['counts']==dict(accepted=72,water_refusal=72,late_heat_refusal=72,native_refusal=112)
    output.mkdir(exist_ok=False);pins={}
    for path,b in git_batch(actual,sorted(set(added)|set(models))).items():
        target=output/'SOURCE_SNAPSHOT'/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b);pins[path]=H(b)
    r=dict(actual_source=actual,baseline=BASE,exact_opt_in_inverse=True,old_zero_ports_behavior_qualified=True,all_old_entries_literal_except_three_explicit_port_insertions=True,preserved_entries=len(old)-3,
           qualified_local_model_exact=True,source_snapshot_sha256=pins,local_custody=c,old_closed_owners_executed=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    (output/'SOURCE70.json').write_text(json.dumps(r,indent=2)+'\n');return r
def git_batch(ref,paths):
    raw=subprocess.run(['git','cat-file','--batch'],input=('\n'.join(ref+':'+p for p in paths)+'\n').encode(),cwd=ROOT,capture_output=True,check=True).stdout
    pos=0;result={}
    for path in paths:
        end=raw.index(b'\n',pos);header=raw[pos:end].split();assert len(header)==3 and header[1]==b'blob';size=int(header[2]);pos=end+1
        result[path]=raw[pos:pos+size];pos+=size;assert len(result[path])==size and raw[pos:pos+1]==b'\n';pos+=1
    assert pos==len(raw);return result
def main(output,opt,preflight_only=False):
    started=time.monotonic();source=preflight(output)
    if preflight_only:print(json.dumps(dict(status='CURRENT70_SOURCE_LOCAL_RAW_PREFLIGHT_ONLY',actual_source=source['actual_source'],compiler_executions=0,model_executions=0)));return
    build(output/'compiled',opt,None)
    for case in ['zero','cycle']:
        for n in [1,2]:
            target=output/f'PRODUCER_READ_{case}_N{n}.json'
            with contextlib.redirect_stdout(io.StringIO()):read(output/'compiled'/case,target,n)
    reports=[json.loads((output/f'PRODUCER_READ_{case}_N{n}.json').read_bytes()) for case in ['zero','cycle'] for n in [1,2]]
    counts={k:sum(r['counts'][k] for r in reports) for k in reports[0]['counts']}
    features={k:sum(r['features'][k] for r in reports) for k in reports[0]['features']}
    assert counts==dict(accepted=36,water_refusal=36,late_heat_refusal=36,native_refusal=56)
    assert features==dict(root_active_rows=10,irrigation_active_rows=10,drainage_active_rows=10,bare_evaporation_rows=8,incoming_source_donor_refusals=10,root_input_refusals=72)
    r=dict(status='CURRENT_NATIVE_DISTRIBUTED_WARM_ENERGY_OBSERVED_ORIGINAL_HTTP_READ_PENDING',actual_source=source['actual_source'],optimization=opt,
           counts=counts,features=features,actual_component_processes=8,native_distinct_malformed_inputs_summed_per_case=sum(r['native_distinct_malformed_inputs'] for r in reports),
           full_own_native_bytes=[728,816],all_own_cold_exact=all(r['full_own_hot_cold_exact'] for r in reports),
           measured_total_seconds=time.monotonic()-started,native_four_qualified=False,whole_SWAP_energy_qualified=False,original_B1_heat_defect_established=False,
           root_biology_or_plant_private_state_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
    assert source['actual_source']==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
    (output/'RESULT_NATIVE70.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.optimization,a.preflight_only)
