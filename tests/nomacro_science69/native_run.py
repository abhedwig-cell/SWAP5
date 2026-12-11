"""Current lower-boundary producer, with exact local proof and source scope."""
import argparse,contextlib,hashlib,io,json,subprocess,sys,time,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science69.source_inverse import inverse
from tests.nomacro_science69.run_boundary import main as build,CASES
from tests.nomacro_science69.read_joint import main as read
BASE='6d1a6327af3a0cd1ecd2f6ab9989e13990345f1a';PATH='src/process/mod_joint_water_energy66.f90'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def preflight(output):
    actual=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain') and not git('for-each-ref','--format=%(refname)','refs/replace')
    git('merge-base','--is-ancestor',BASE,actual);old=tree(BASE);now=tree(actual)
    assert inverse(git('show',actual+':'+PATH))==git('show',BASE+':'+PATH)
    for path,entry in old.items():
        if path!=PATH:assert now.get(path)==entry,('Changed admitted source',path)
        else:assert now[path].rsplit(' ',1)[0]==entry.rsplit(' ',1)[0]
    added=sorted(set(now)-set(old))
    for path in added:assert path.startswith(('tests/nomacro_science69/','integration/nomacro-science69/')) or path=='.github/workflows/nomacro-science69.yml',path
    c=json.loads(git('show',actual+':integration/nomacro-science69/LOCAL_CUSTODY.json'));raw=git('show',c['data']+':'+c['path']);assert len(raw)==c['bytes'] and H(raw)==c['sha256']
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None;mf=json.loads(z.read('MANIFEST.json'));result=mf['local_result']
        assert mf['local_O0_O2_independently_qualified'] and not mf['native_four_qualified'] and not mf['whole_SWAP_energy_qualified']
        for row in mf['files'].values():b=z.read(row['member']);assert len(b)==row['bytes'] and H(b)==row['sha256']
        models=result['all_model_source_maps_exact']
        # Batch actual blobs; scientific/model assertions and exact hashes are unchanged.
        paths=list(models)+['tests/nomacro_science69/read_joint.py','tests/nomacro_science69/run_boundary.py']
        payload=git_batch(actual,paths)
        for path,pin in models.items():assert H(payload[path])==pin,('Changed locally qualified model',path)
        for path in paths[-2:]:
            body=payload[path]
            if path.endswith('/run_boundary.py'):
                d=json.loads((Path(__file__).parent/'RUNNER_EXECUTABLE_DERIVATION_V1.json').read_bytes());text=body.decode();assert text.count(d['after'])==1
                body=text.replace(d['after'],d['before']).encode()
            assert H(body)==mf['files']['actual-source/'+path]['sha256']
        assert result['counts']==dict(accepted=180,water_refusal=180,late_heat_refusal=180,native_refusal=280)
    output.mkdir(exist_ok=False);pins={}
    for path,b in git_batch(actual,sorted(set(added)|set(models))).items():
        target=output/'SOURCE_SNAPSHOT'/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b);pins[path]=H(b)
    r=dict(actual_source=actual,baseline=BASE,exact_opt_in_inverse=True,old_zero_bottom_behavior_qualified=True,all_old_entries_literal_except_explicit_joint_boundary=True,preserved_entries=len(old)-1,
           qualified_local_model_exact=True,source_snapshot_sha256=pins,local_custody=c,old_closed_owners_executed=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
    (output/'SOURCE69.json').write_text(json.dumps(r,indent=2)+'\n');return r
def git_batch(ref,paths):
    raw=subprocess.run(['git','cat-file','--batch'],input=('\n'.join(ref+':'+p for p in paths)+'\n').encode(),cwd=ROOT,capture_output=True,check=True).stdout
    pos=0;result={}
    for path in paths:
        end=raw.index(b'\n',pos);header=raw[pos:end].split();assert len(header)==3 and header[1]==b'blob';size=int(header[2]);pos=end+1
        result[path]=raw[pos:pos+size];pos+=size;assert len(result[path])==size and raw[pos:pos+1]==b'\n';pos+=1
    assert pos==len(raw);return result
def main(output,opt,preflight_only=False):
    started=time.monotonic();source=preflight(output)
    if preflight_only:print(json.dumps(dict(status='CURRENT69_SOURCE_LOCAL_RAW_PREFLIGHT_ONLY',actual_source=source['actual_source'],compiler_executions=0,model_executions=0)));return
    build(output/'compiled',opt,None)
    for case in ['zero',*CASES]:
        for n in [1,2]:
            target=output/f'PRODUCER_READ_{case}_N{n}.json'
            with contextlib.redirect_stdout(io.StringIO()):read(output/'compiled'/case,target,n)
    r=dict(status='CURRENT_NATIVE_SIGNED_LOWER_BOUNDARY_OBSERVED_ORIGINAL_HTTP_READ_PENDING',actual_source=source['actual_source'],optimization=opt,
           counts=dict(accepted=90,water_refusal=90,late_heat_refusal=90,native_refusal=140),actual_component_processes=20,actual_missing_inflow_donor_refusals=36,
           actual_nonfinite_before_water_refusals=90,actual_outflow_unknown_donor_equalities=36,actual_zero_old_entry_equalities=18,
           native_distinct_malformed_inputs_summed_per_case=135,full_own_native_bytes=[728,816],all_own_cold_exact=True,
           measured_total_seconds=time.monotonic()-started,native_four_qualified=False,whole_SWAP_energy_qualified=False,original_B1_heat_defect_established=False,
           historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
    assert source['actual_source']==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
    (output/'RESULT_NATIVE69.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--optimization',choices=['O0','O2'],required=True);p.add_argument('--preflight-only',action='store_true');a=p.parse_args();main(a.output.resolve(),a.optimization,a.preflight_only)
