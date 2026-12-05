"""Pin reviewed61 production and invert its exact bounded changes to admitted60."""
from pathlib import Path
import ast,difflib,hashlib,json,subprocess
PARENT='a7487e29266cdd93a50072e6e973a428eb6c5f59'
REVIEWED='07a6686e80330be9ee823a5e8c75b297130d4bba'
PROGRAM_FILES={'app/hybrid_water/'+name for name in (
 'daily_coupling.py','daily_host.py','experimental_project.py','original_output.py',
 'mean7_constituents61.py','mean7_constituents61_age_numeric.py','mean7_constituents61_age_state.py',
 'mean7_constituents61_build_compat.py','mean7_constituents61_chemical_state.py','mean7_constituents61_host_bridge.py',
 'mean7_constituents61_native.py','mean7_constituents61_sorption_polish.py','mean7_dispatch61.py')}
EXISTING={'app/hybrid_water/'+name for name in ('daily_coupling.py','daily_host.py','experimental_project.py','original_output.py')}
H=lambda b:hashlib.sha256(b).hexdigest()


def production(repository=None):
    R=Path(repository) if repository else Path(__file__).resolve().parents[2]
    g=lambda *v:subprocess.check_output(['git',*v],cwd=R)
    head=g('rev-parse','HEAD').decode().strip()
    actual=set(g('diff','--name-only',PARENT,'HEAD','--','app','src','tools','reference').decode().splitlines())
    assert actual==PROGRAM_FILES
    result={}
    functions=lambda raw:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    for path in sorted(PROGRAM_FILES):
        raw=g('cat-file','blob','HEAD:'+path);assert raw==g('cat-file','blob',REVIEWED+':'+path)
        if path not in EXISTING:
            assert subprocess.run(['git','cat-file','-e',PARENT+':'+path],cwd=R,capture_output=True).returncode!=0
            result[path]=dict(sha256=H(raw),new_module=True,functions=sorted(functions(raw)));continue
        old=g('cat-file','blob',PARENT+':'+path);before=old.decode();after=raw.decode()
        changes=[];restored=after
        old_lines,new_lines=before.splitlines(keepends=True),after.splitlines(keepends=True)
        old_offsets=[0];new_offsets=[0]
        for line in old_lines:old_offsets.append(old_offsets[-1]+len(line))
        for line in new_lines:new_offsets.append(new_offsets[-1]+len(line))
        for tag,i,j,k,l in reversed(difflib.SequenceMatcher(None,old_lines,new_lines,autojunk=False).get_opcodes()):
            if tag=='equal':continue
            i,j,k,l=old_offsets[i],old_offsets[j],new_offsets[k],new_offsets[l]
            assert restored[k:l]==after[k:l]
            restored=restored[:k]+before[i:j]+restored[l:]
            changes.append(dict(parent_fragment=before[i:j],new_fragment=after[k:l],parent_offsets=[i,j],new_offsets=[k,l]))
        assert restored.encode()==old
        now,previous=functions(raw),functions(old)
        result[path]=dict(sha256=H(raw),parent_sha256=H(old),exact_bounded_replacements=list(reversed(changes)),
                          whole_parent_inverse_exact=True,changed_functions=sorted(k for k in previous.keys()&now.keys() if previous[k]!=now[k]),
                          added_functions=sorted(now.keys()-previous.keys()),removed_functions=sorted(previous.keys()-now.keys()))
    for name in ('mean7_table60.py','mean7_table60_native.py'):
        path='app/hybrid_water/'+name;assert g('cat-file','blob','HEAD:'+path)==g('cat-file','blob',PARENT+':'+path)
    assert not g('diff','--name-only',PARENT,'HEAD','--','src','tools','reference')
    assert g('rev-parse','HEAD').decode().strip()==head
    return dict(status='CURRENT61_EXACT_REVIEWED_PRODUCTION_AND_WHOLE_ADMITTED60_SOURCE_INVERSES_PASS',
                actual_candidate=head,actual_parent=PARENT,actual_reviewed_production_source=REVIEWED,production_files=result,
                whole_src_tools_reference_unchanged=True,original_water60_modules_unchanged=True,
                physical_equations='Original mean7 water and constituent equations; explicitly qualified CDE inverse stopping and scoped AGE compensated additions',
                new_physical_stores=False,new_numerical_cache_owner='Scoped original AGE61 roundoff carries',
                old_SOURCE_BUILD_native_or_reader_identity_rebound=False,acceptance_limits_relaxed=False,
                excluded_tillage9_model_or_negative_selections=0,compiler_executions=0,model_executions=0,canonical_admission=False)


def verify_record(record,repository=None):
    R=Path(repository) if repository else Path(__file__).resolve().parents[2]
    g=lambda *v:subprocess.check_output(['git',*v],cwd=R)
    assert record['status']=='CURRENT61_EXACT_REVIEWED_PRODUCTION_AND_WHOLE_ADMITTED60_SOURCE_INVERSES_PASS'
    assert record['actual_parent']==PARENT and record['actual_reviewed_production_source']==REVIEWED
    assert set(record['production_files'])==PROGRAM_FILES
    for path,item in record['production_files'].items():
        raw=g('cat-file','blob','HEAD:'+path);assert H(raw)==item['sha256'] and raw==g('cat-file','blob',REVIEWED+':'+path)
        if item.get('new_module'):continue
        text=raw.decode()
        for change in reversed(item['exact_bounded_replacements']):
            k,l=change['new_offsets'];assert text[k:l]==change['new_fragment']
            text=text[:k]+change['parent_fragment']+text[l:]
        assert text.encode()==g('cat-file','blob',PARENT+':'+path)
    assert not g('diff','--name-only',record['actual_candidate'],'HEAD','--','app','src','tools','reference')
    return True
