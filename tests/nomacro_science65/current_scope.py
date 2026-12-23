"""Current composed scope: literal admitted source, four exact owner inverses."""
import hashlib,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='a77385e17a9a30e57cb3c63fff2516af19e13270'
PINS=['0bedc39b2ae69c76668138f270751f4e44bdab47', '501fb9938d9aac65014afb15f49085b6c0a6c9ed', '923c146551f8798ce6ec3ca636cfde21d38cb2df', 'd0715957fe20234c8bdc0c6d9e4b1825422b1de5', '1c22072a155c2392d136eabf1902944df46742ee', '88dec0d18359653f12b08fbdc7bc99c6213cd585']+[BASE,'70b343635aa74af8e768162da32197002822620b','e827bfe095af5a23f153b8b7cfe357b9d84c063f','94e1461c26f1b582261bc5c1f991c4ab5ef3c8a3',
 '62b9dc5f1bad9ed9462d554e54a17d3b13f6cffb','3f429928ab4c6093b6e14d6321002f391bff6d84',
 'f1b59d90c493c61a8b9f51805abe0e6f738a67f9','5956e23a945a873ea3168e486e6bba02565209ee',
 'd3315ef14c0979bf728ff2824d1111c64f04634a','e8eba021acf674d5b1ad4812777203b2eb350567','41aa76d849873e66722cb1a592d5ea4d117f987e',
 'd65e156ab1fa7c5c5dd113460f10b7c6486f4cec','a7ce24dda1b904053b8be0825838457f1677f5e5','13206e423466e7aeee50f5eeada0c0989cc66f93',
 'fac0c1277abceb40c4740220e257b8c9877b9555','0625cfdf00c3f92ee146d8ef976ded981c8040ef',
 '6ecc311e956673f289f594b1d379f7d93b637c24','9bb1c454682348302b5182379bbd72c0973014f0',
 '80a7a50b86a4c4321f1d6833d613f4af0d54c21d','85d17a6f19a90efa050e06390385151da47408e7']
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def blob(ref,path):return git('show',ref+':'+path)

def validate(current,read):
    contract=json.loads(blob('HEAD','tests/nomacro_science65/CURRENT_SOURCE_CONTRACT_V1.json'));old=tree(BASE)
    inverses=contract['shared_inverse_insertions']
    for path,entry in old.items():
        if path not in inverses:assert current.get(path)==entry,('Changed admitted source/closed owner',path)
        else:
            body=read(path);oid=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
            assert current.get(path)==entry.rsplit(' ',1)[0]+' '+oid,('Tree/source mismatch',path)
            for insertion in inverses[path]:
                raw=insertion.encode();assert body.count(raw)==1,('Missing/duplicated owner arm',path);body=body.replace(raw,b'',1)
            assert body==blob(BASE,path),('Changed original shared body',path)
    added=sorted(set(current)-set(old))
    for path in added:assert path.startswith(('tests/nomacro_science65/','integration/nomacro-science65/')) or path in ['src/process/mod_water_energy_packet65.f90','src/process/mod_joint_water_energy65.f90','.github/workflows/nomacro-science65.yml','.github/workflows/nomacro-science65-joint.yml','.github/workflows/nomacro-science65-joint-v2.yml'],path
    assert {'src/process/mod_water_energy_packet65.f90','src/process/mod_joint_water_energy65.f90'}.issubset(added)
    for path,row in contract['immutable_current_dependencies'].items():
        body=read(path);oid=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
        assert current.get(path)=='100644 blob '+oid and hashlib.sha256(body).hexdigest()==row['sha256'],('Changed qualified actual dependency',path)
        assert body==blob(row['source'],path),('Actual source locator mismatch',path)
    status=json.loads(read('integration/nomacro-science65/STATUS.json'))
    assert status['whole_SWAP_energy_qualified'] is False and status['historical_scientific_equivalence']=='NOT_QUALIFIED'
    assert status['excluded_pair_actual_selections']==0 and status['SWTILL1_with_SWBOTB9_excluded']
    return dict(preserved_old_entries=len(old),new_paths=added,all_old_source_and_closed_owners_literal_after_four_dispatch_inverses=True,
                actual_qualified_model_and_reader_dependencies_exact=True,shared_dispatch_inverse_exact=True)

def check():
    if os.environ.get('GITHUB_ACTIONS')=='true':
        missing=[p for p in PINS if subprocess.run(['git','cat-file','-e',p+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
        if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,check=True)
    assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
    git('merge-base','--is-ancestor',BASE,'HEAD')
    return dict(status='CURRENT_ACTUAL_WARM_JOINT_AND_ADMITTED_SOURCE_PRESERVED',baseline=BASE,actual_head=git('rev-parse','HEAD').decode().strip(),
                **validate(tree('HEAD'),lambda p:blob('HEAD',p)),compiler_executions=0,model_executions=0)
