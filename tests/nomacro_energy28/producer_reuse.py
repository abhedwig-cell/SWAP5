"""Literal scientific closure across the Linux-only copied-file mode repair."""
import hashlib,pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2]
WINDOWS_SCI='e447ec3cc2d9fb3eff310b9a9b47655cec4ecc87'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {name:header for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for header,name in [row.split(b'\t',1)]}
def verify(producer=WINDOWS_SCI):
    assert len(producer)==40
    old,current=tree(producer),tree('HEAD');sensitive=[]
    for path in set(old)|set(current):
        name=path.decode()
        if name.startswith(('app/','src/','reference/')):
            assert current.get(path)==old.get(path),name;sensitive.append(name)
    unchanged=['application.py','prepare.py','render.py','read_application.py','qualify.py','reuse.py']
    for name in unchanged:
        path='tests/nomacro_energy28/'+name
        assert git('cat-file','blob',producer+':'+path)==git('cat-file','blob','HEAD:'+path),path
    path='tests/nomacro_energy28/build.py';old_recipe=git('cat-file','blob',producer+':'+path)
    actual=git('cat-file','blob','HEAD:'+path)
    if old_recipe!=actual:
        a=b'shutil.copyfile(kernel,output/kernel.name)';b=b'shutil.copy2(kernel,output/kernel.name)'
        assert old_recipe.count(a)==actual.count(b)==1 and old_recipe.replace(a,b)==actual
        recipe='EXACT_ONE_LINE_COPYFILE_TO_COPY2_BYTE_PRESERVING_EXECUTABLE_MODE_REPAIR'
    else:recipe='LITERAL'
    return dict(status='LITERAL_PRODUCTION_PHYSICS_INPUTS_NATIVE_ADAPTER_AND_QUALIFICATION_REUSE',
      actual_original_producer=producer,actual_current_source=git('rev-parse','HEAD').decode().strip(),
      production_sensitive_paths=len(sensitive),unchanged_qualification_bodies=unchanged,build_recipe_relation=recipe,
      original_identity_rewritten=False,original_windows_model_periods_repeated=0,compiler_executions=0,model_executions=0)
