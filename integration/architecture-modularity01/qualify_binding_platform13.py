"""Independent acceptance strengthening over immutable actual full-season bytes."""
import argparse,hashlib,json,os,subprocess,sys,traceback,zipfile
from pathlib import Path,PurePosixPath
R=Path(__file__).resolve().parents[2];D=R/'integration/architecture-modularity01';H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--opt',choices=('O0','O2'),required=True);a=p.parse_args();a.work.mkdir();j=dict(status='RUNNING',opt=a.opt,full_model_replays=0,source_actor=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip())
 def save():(a.work/'PLATFORM_BINDING13.json').write_text(json.dumps(j,indent=2)+'\n')
 def git_body(name):return subprocess.check_output(['git','cat-file','blob','HEAD:integration/architecture-modularity01/'+name],cwd=R)
 save()
 try:
  receipt_name='CI13_LINUX_'+a.opt+'_RECEIPT.json';receipt=json.loads((D/receipt_name).read_text());assert receipt['head']=='f14b8818da7dd86a4e4bf4cc286aeac08c52ee27'and receipt['run']==49818156429;item=next(x for x in receipt['artifacts']if x['descriptor']['name']=='arch-mod13-'+a.opt);assert item['descriptor']['workflow_run']['head_sha']==receipt['head'];original=a.work/'actual-science13.zip';digest=hashlib.sha256()
  with original.open('xb')as output:
   for part in item['parts']:
    body=git_body(part['path']);assert H(body)==part['sha256']
    import io
    with zipfile.ZipFile(io.BytesIO(body))as z:payload=z.read('payload.bin')
    assert H(payload)==part['payload_sha256'];digest.update(payload);output.write(payload)
  assert digest.hexdigest()==item['original_sha256']and item['descriptor']['digest']=='sha256:'+digest.hexdigest()
  temp=Path(os.environ['RUNNER_TEMP']).resolve()
  with zipfile.ZipFile(original)as z:
   assert z.testzip() is None
   for name in z.namelist():
    path=PurePosixPath(name);assert not path.is_absolute()and '..'not in path.parts
    assert name.startswith('normalized13/')or name=='normalized-source13.json',name
   z.extractall(temp)
  oldroot=temp/'normalized13'/('arch-mod13-normalized-'+a.opt);bundle=oldroot/'bundle';meta=json.loads((bundle/'APPLICATION.json').read_text());assert all(Path(r['object']).is_file()for r in meta['build']['compile']),'Actual source cache paths need explicit relocation; never fabricate compilation'
  name='CI12_LINUX_O0_QUALIFIED_arch-mod12-O0_RAW.zip'if a.opt=='O0'else'CI12_LINUX_O2_RAW.zip';reference=a.work/name;body=git_body(name);expected=json.loads((D/'SOURCE_AND_RAW_CUSTODY12.json').read_text())['actual_binary_parts'][name];assert H(body)==expected['sha256'];reference.write_bytes(body)
  j['prior_source']=dict(actual_scientific_actor=receipt['head'],run=receipt['run'],artifact=item['descriptor'],actual_original_zip_sha256=digest.hexdigest(),logical_body_decoding='Concatenate payload.bin from recorded32MiB containers; original archive CRC/digest checked before extraction.',no_season_reexecution=True);save()
  out=a.work/'current-binding';argv=[sys.executable,'-B',D/'qualify_binding13.py','--previous-bundle',bundle,'--previous-prefix',oldroot/'pilot-two-days','--previous-work',oldroot,'--input',temp/'normalized13/source-cache/input/season.json','--reference-zip',reference,'--output',out]
  with(a.work/'binding.stdout').open('wb')as stdout,(a.work/'binding.stderr').open('wb')as stderr:q=subprocess.run(list(map(str,argv)),cwd=R,stdout=stdout,stderr=stderr,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1'})
  j['current_acceptance_argv']=list(map(str,argv));j['current_acceptance_returncode']=q.returncode;save();assert q.returncode==0
  report=json.loads((out/'BINDING_REPORT13.json').read_text());assert report['status']=='ACTUAL_COMPLETE_RUNTIME_BINDING_EXTENSION_FOCUSED_AND_RETAINED_FULL_SEASON_REVALIDATION_PASS';j['status']='ACTUAL_INDEPENDENT_COMPLETE_RUNTIME_BINDING_AND_FULL_RETAINED_SEASON_REVALIDATION_PASS'
 except Exception as e:j.update(status='ACTUAL_FAILURE_RETAINED',error=repr(e),traceback=traceback.format_exc());raise
 finally:save()
 print(j['status'],a.opt,flush=True)
if __name__=='__main__':main()
