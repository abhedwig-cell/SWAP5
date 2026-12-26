import sys,json,hashlib,subprocess,traceback,importlib
from pathlib import Path
if len(sys.argv)!=4: raise SystemExit('usage: script CHECKOUT OUTPUT_DIR RESULT_JSON')
root=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();receipt=Path(sys.argv[3]).resolve()
assert not out.exists();out.mkdir(parents=True)
assert not out.is_relative_to(root)
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
git=lambda *a:subprocess.check_output(['git',*a],cwd=root,text=True).strip()
assert not git('diff','HEAD')
assert not git('ls-files','--others','--exclude-standard')
heads={
 'a00e65e942d73f3d516f9a8fef768ceb5e4d4ed5':'b63f6928d78b9df6a4939fab7758e600b0ea8117',
 'c3bdf4f7875c95f1e4782774176c6b8d5b00e1ce':'ba27df278408b3adfa9938a75c9a95f8abbb6966',
}
head=git('rev-parse','HEAD');tree=git('rev-parse','HEAD^{tree}');assert heads[head]==tree
modules=['build_joint_entry_candidate','build_joint_contact_candidate','build_joint_current_view_candidate','build_joint_drainage_candidate','build_joint_bottom_contact_candidate','build_joint_saturation_contact_candidate','build_joint_connectivity_candidate']
paths=[f'tests/dataqual15/{x}.py' for x in modules]
paths += [p.relative_to(root).as_posix() for p in (root/'tests/dataqual15/research').glob('*.inc')]
inputs={p:dict(blob=git('rev-parse','HEAD:'+p),sha256=sha(root/p)) for p in sorted(paths)}
for p,i in inputs.items(): assert git('hash-object',p)==i['blob'],p
res={'scope':'STATIC_PRIVATE_RESEARCH_RENDER_ONLY_NO_COMPILER_NO_NATIVE_NO_ADMISSION','head':head,'tree':tree,'input_blobs':inputs,'stages':[]}
sys.path.insert(0,str(root/'tests/dataqual15'))
for i,m in enumerate(modules,1):
 dest=out/('V'+str(i));dest.mkdir()
 try:
  module=importlib.import_module(m);assert module.ROOT==root
  shadow=module.render(dest)
  assert all(p.is_relative_to(root) and q.is_relative_to(dest) for p,q in shadow.items())
  model=json.loads((dest/'MODEL.json').read_text())
  state={'stage':i,'module':m,'status':'RENDERED_STATIC_ONLY','model':model.get('model'),'source_map':{p.relative_to(root).as_posix():dict(original_git_blob=git('rev-parse','HEAD:'+p.relative_to(root).as_posix()),original_sha256=sha(p),rendered_sha256=sha(q)) for p,q in shadow.items()}}
  assert all(model['rendered_sources_sha256'][path]==meta['rendered_sha256'] for path,meta in state['source_map'].items())
  res['stages'].append(state);print('V'+str(i),state['status'],len(shadow),state['model'])
 except Exception as e:
  frames=[{'file':Path(f.filename).name,'line':f.lineno,'function':f.name,'source':f.line} for f in traceback.extract_tb(e.__traceback__)]
  state={'stage':i,'module':m,'status':'RENDER_REFUSED_NO_NATIVE','exception':type(e).__name__,'message':str(e),'frames':frames,'subsequent_stages':'NOT_ATTEMPTED_DEPEND_ON_REFUSED_RENDER'}
  res['stages'].append(state); print('V'+str(i),state['status'],state['exception'],state['message']);break
assert not git('diff','HEAD');assert not git('ls-files','--others','--exclude-standard')
receipt.write_text(json.dumps(res,indent=2)+'\n')
