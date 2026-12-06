"""Verify exact whole production inverses to the genuinely admitted68 source."""
from pathlib import Path
import hashlib,json,subprocess
R=Path(__file__).resolve().parents[2]
P='integration/f-ci/nomacro-complete01/'
H=lambda b:hashlib.sha256(b).hexdigest()


def verify():
    g=lambda *a:subprocess.check_output(['git',*a],cwd=R)
    current=g('rev-parse','HEAD').decode().strip()
    q=json.loads(g('cat-file','blob',current+':'+P+'SWKMEAN69_LITERAL_PRODUCTION_BRIDGE_INVERSES_V1.json'))
    parent=q['parent']
    assert parent=='557eddb496e9b65b2a21b3debafa440a703fbfdc'
    assert not g('diff','--name-only',parent,current,'--','src','tools','reference')
    changed=set(g('diff','--name-only',parent,current,'--','app').decode().splitlines())
    expected={'app/hybrid_water/'+n for n in q['edits']}|{q['new_selector']}
    assert changed==expected,(changed,expected)
    rows=[]
    for name,edits in q['edits'].items():
        path='app/hybrid_water/'+name
        actual=g('cat-file','blob',current+':'+path)
        restored=actual.decode()
        for edit in reversed(edits):
            assert restored.count(edit['after'])==1,(name,edit['after'])
            restored=restored.replace(edit['after'],edit['before'],1)
        original=g('cat-file','blob',parent+':'+path)
        assert restored.encode()==original,name
        rows.append(dict(file=path,actual_sha256=H(actual),parent_sha256=H(original),whole_inverse_equal=True))
    assert H(g('cat-file','blob',current+':'+q['new_selector']))==q['new_selector_sha256']
    return dict(status='WHOLE_EIGHT_PRODUCTION_BRIDGES_AND_NEW_SELECTOR_EXACT_SOURCE_INVERSES_PASS_NOT_RUNTIME_QUALIFICATION',
                actual_source=current,actual_parent_canonical=parent,rows=rows,
                all_SRC_tools_reference_unchanged=True,compiler_executions=0,model_executions=0)


if __name__=='__main__':
    print(json.dumps(verify(),indent=2))
