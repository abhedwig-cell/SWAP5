"""Actual composed scope; exact optional joint inverse and four dispatch inverses."""
import functools,hashlib,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='34643fac0681eea292d1165b10875eda269c7297'
MODELS=json.loads((Path(__file__).parent/'SOURCE_DERIVATION_V1.json').read_bytes())['files']
H=lambda b:hashlib.sha256(b).hexdigest();CACHE={}
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
@functools.lru_cache(maxsize=None)
def tree(ref):return {p.decode():v.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for v,p in [row.split(b'\t',1)]}
def batch(ref,paths):
    raw=subprocess.run(['git','cat-file','--batch'],input=('\n'.join(ref+':'+p for p in paths)+'\n').encode(),cwd=ROOT,capture_output=True,check=True).stdout;pos=0
    for path in paths:
        end=raw.index(b'\n',pos);header=raw[pos:end].split();assert len(header)==3 and header[1]==b'blob';size=int(header[2]);pos=end+1
        body=raw[pos:pos+size];pos+=size;assert len(body)==size and raw[pos:pos+1]==b'\n';pos+=1;CACHE[ref,path]=body
    assert pos==len(raw)
def blob(ref,path):
    if (ref,path) not in CACHE:CACHE[ref,path]=git('show',ref+':'+path)
    return CACHE[ref,path]
def oid(body):return hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
def validate(current,read):
    from tests.nomacro_science70.source_inverse import inverse
    contract=json.loads(blob('HEAD','tests/nomacro_science70/CURRENT_SOURCE_CONTRACT_V1.json'));old=tree(BASE);hooks=contract['shared_inverse_insertions']
    for path,entry in old.items():
        if path in MODELS:
            body=read(path);assert current.get(path)==entry.rsplit(' ',1)[0]+' '+oid(body)
            assert inverse(path,body)==blob(BASE,path),('Changed original zero-port source',path)
        elif path in hooks:
            body=read(path);assert current.get(path)==entry.rsplit(' ',1)[0]+' '+oid(body)
            for insertion in hooks[path]:
                insertion=insertion.encode();assert body.count(insertion)==1;body=body.replace(insertion,b'',1)
            assert body==blob(BASE,path),('Changed old shared admission body',path)
        else:assert current.get(path)==entry,('Changed admitted source or closed owner',path)
    added=sorted(set(current)-set(old))
    for path in added:assert path.startswith(('tests/nomacro_science70/','integration/nomacro-science70/')) or path=='.github/workflows/nomacro-science70.yml',path
    for path,row in contract['immutable_current_dependencies'].items():
        body=read(path);assert current.get(path)=='100644 blob '+oid(body) and H(body)==row['sha256'] and body==blob(row['source'],path),('Changed actually qualified dependency',path)
    s=json.loads(read('integration/nomacro-science70/STATUS.json'))
    assert s['local_O0_O2_qualified'] and s['native_four_qualified'] and s['qualified'] and not s['original_B1_heat_defect_established']
    assert not s['whole_SWAP_energy_qualified'] and s['historical_scientific_equivalence']=='NOT_QUALIFIED' and s['SWTILL1_with_SWBOTB9_excluded'] and s['excluded_pair_actual_selections']==0
    return dict(preserved_old_entries=len(old)-3,new_paths=added,three_explicit_port_source_inverses_exact=True,four_shared_dispatch_and_sparse_inverses_exact=True,all_qualified_current_dependencies_exact=True,all_other_source_application_reference_closed_owners_literal=True)
def check():
    contract=json.loads(blob('HEAD','tests/nomacro_science70/CURRENT_SOURCE_CONTRACT_V1.json'))
    if os.environ.get('GITHUB_ACTIONS')=='true':
        missing=[ref for ref in contract['retained_commits'] if subprocess.run(['git','cat-file','-e',ref+'^{commit}'],cwd=ROOT,env={**os.environ,'GIT_NO_LAZY_FETCH':'1'},capture_output=True).returncode]
        if missing:subprocess.run(['git','fetch','--no-tags','--filter=blob:none','origin',*missing],cwd=ROOT,check=True)
    assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace');git('merge-base','--is-ancestor',BASE,'HEAD')
    for path in ['app','reference']:assert git('rev-parse','HEAD:'+path)==git('rev-parse',BASE+':'+path)
    paths=set(contract['immutable_current_dependencies'])|set(contract['shared_inverse_insertions'])|set(MODELS)|{'integration/nomacro-science70/STATUS.json'}
    batch('HEAD',sorted(paths));batch(BASE,sorted(set(contract['shared_inverse_insertions'])|set(MODELS)))
    groups={}
    for path,row in contract['immutable_current_dependencies'].items():groups.setdefault(row['source'],[]).append(path)
    for ref,paths in groups.items():batch(ref,paths)
    return dict(status='CURRENT_EXACT_OPT_IN_DISTRIBUTED_PORTS_WITH_ALL_OLD_ZERO_AND_OTHER_SOURCE_PRESERVED',baseline=BASE,actual_head=git('rev-parse','HEAD').decode().strip(),**validate(tree('HEAD'),lambda p:blob('HEAD',p)),compiler_executions=0,model_executions=0)
