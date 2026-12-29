"""Keep exact original native HTTPs, jobs, member manifests and independent read."""
import argparse,io,json,subprocess,zipfile
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H,RetainedArchive
from tests.nomacro_science117.fresh_native import inspect
from tests.nomacro_science112.inspect import same
R=Path(__file__).resolve().parents[2]

def retain(http,output):
    assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip()
    ref='refs/heads/codex/nomacro-science117-native-data-v2';assert not git('for-each-ref','--format=%(refname)',ref)
    independent=json.loads((http/'INDEPENDENT_NATIVE117.json').read_bytes())
    assert independent['status']=='INDEPENDENT_ORIGINAL_NATIVE117_FOUR_PROFILES_FINITE_TISSUE_ENERGY_AND_REFINEMENT_PASS'
    assert independent['actual_positive_scenarios']==40 and independent['actual_refused_scenarios']==104 and independent['actual_thermal_prefixes']==512
    files={};bodies={}
    def add(n,b):
        sha=H(b);assert n not in files;files[n]=dict(member='bodies/'+sha,bytes=len(b),sha256=sha);bodies.setdefault(sha,b)
    for p in sorted(http.rglob('*')):
        if p.is_file():add('original-http/'+p.relative_to(http).as_posix(),p.read_bytes())
    for prefix in ['src/process/mod_finite_canopy_tissue117.f90','tests/nomacro_science117','integration/nomacro-science117']:
        for n in git('ls-tree','-r','--name-only',actor,prefix).decode().splitlines():
            if '/RAW/' not in n:add('actual-source/'+n,git('cat-file','blob',actor+':'+n))
    pins=json.loads((R/'integration/nomacro-science117/CURRENT_CUSTODY_V1.json').read_bytes())
    mf=dict(schema='SCIENCE117_NATIVE_ORIGINAL_HTTP_FINITE_TISSUE_ENERGY_AND_REFINEMENT_RAW_V1',actual_retention_source=actor,
            files=files,independent_native_read=independent,original_model_periods_reexecuted=0,
            application_native_publication_qualified=False,whole_crop_or_frost_or_historical_equivalence_qualified=False,canonical_admitted=False,root_task_active=True)
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(mf,indent=2)+'\n')
        for sha,b in sorted(bodies.items()):z.writestr('bodies/'+sha,b)
    body=buf.getvalue();assert len(body)<32*1024*1024
    name='SCIENCE117_NATIVE_ORIGINAL_HTTP_FINITE_TISSUE_ENERGY_AND_REFINEMENT_RAW_V1.zip';path='integration/nomacro-science117/RAW/'+name
    def g(*a,body=None):return subprocess.check_output(['git',*a],cwd=R,input=body)
    oid=g('hash-object','-w','--stdin',body=body).decode().strip();tree=g('mktree',body=('100644 blob '+oid+'\t'+name+'\n').encode()).decode().strip()
    for n in ['RAW','nomacro-science117','integration']:tree=g('mktree',body=('040000 tree '+tree+'\t'+n+'\n').encode()).decode().strip()
    old=json.loads((R/'integration/nomacro-science112/CURRENT_CUSTODY_V1.json').read_bytes())
    parents=sorted({actor,pins['local117']['data'],old['native112_windows']['data'],old['native112_ubuntu']['data']})
    args=['commit-tree',tree]
    for p in parents:args+=['-p',p]
    data=g(*args,body=b'Retain exact original SCIENCE117 Windows Ubuntu finite-tissue energy HTTP artifacts and independent actual-byte read\n').decode().strip();g('update-ref',ref,data,'0'*40)
    pin=dict(data=data,ref=ref,path=path,blob=oid,bytes=len(body),sha256=H(body),logical_files=len(files),unique_bodies=len(bodies),actual_retention_source=actor,canonical_admitted=False,whole_crop_or_frost_or_historical_equivalence_qualified=False)
    a=RetainedArchive(pin)
    for n,r in files.items():b=a.read(n);assert len(b)==r['bytes'] and H(b)==r['sha256']
    for row in independent['original_custody']['original_HTTPs']:
        b=a.read('original-http/'+str(row['artifact'])+'.zip');assert H(b)==row['sha256'];z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None
        host='Windows' if 'windows' in row['name'] else 'Ubuntu'
        assert same(inspect(z.read,independent['original_custody']['actual_source'],host),independent['hosts'][host])
    pin['all_actual_Git_original_HTTP_and_reused_input_member_bytes_read_back']=True
    output.write_text(json.dumps(pin,indent=2)+'\n');g('push','origin',ref+':'+ref);print(json.dumps(pin));return pin

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--http-directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();retain(a.http_directory,a.output)
