"""Preserve new core/native actors over the already retained original187 closure."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile

R=Path(__file__).resolve().parents[2];P=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build',type=Path,required=True);p.add_argument('--opt',choices=('O0','O2'),required=True)
    p.add_argument('--context',default='private-owner06');p.add_argument('--label-suffix',default='');p.add_argument('--name');a=p.parse_args()
    root=a.build.resolve();base_path=P/('GENERIC_RECEIPT_EXTENDED_'+a.opt+'_RAW.json')
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
    def git(path):return subprocess.check_output(['git','show',head+':'+path],cwd=R)
    raw=git(base_path.relative_to(R).as_posix());assert raw==base_path.read_bytes().replace(b'\r\n',b'\n')
    base=json.loads(raw);assert base['all_member_CRC_and_SHA256_readbacks']
    base_zip=base_path.with_suffix('.zip');assert H(base_zip.read_bytes())==base['sha256']
    assert git(base_zip.relative_to(R).as_posix())==base_zip.read_bytes()
    update=json.loads((root/a.context/'RESULT.json').read_text());assert update['result']=='ALL_PASS'
    native_name='native_cold06'+a.label_suffix;legacy_name='legacy_receipt_rollback06'+a.label_suffix
    native=json.loads((root/('NATIVE_CHECKS_'+native_name+'.json')).read_text());assert native['status']=='PASS'
    additions=[json.loads((root/('ADDITIONAL_'+name+'.json')).read_text()) for name in (legacy_name,native_name)]
    assert all(x['link']['returncode']==0 and x['run']['returncode']==0 for x in additions)
    output=P/((a.name or 'PRIVATE06_CORE_'+a.opt+'_RAW')+'.zip');assert not output.exists()
    manifest={'members':{},'sources':[],'central_base':{'retained_ref':head,'receipt':base_path.relative_to(R).as_posix(),'receipt_sha256':H(raw),'archive':base_zip.relative_to(R).as_posix(),'sha256':base['sha256'],'nested_base_recovery':'Follow the retained receipt central_base chain; every actual baseline source/object was hash checked before linking these new actors.'},'new_raw_roles':'Nine existing drivers, real legacy rollback and native cold/refusals all PASS; no fresh full187 compilation claim'}
    with zipfile.ZipFile(output,'x',zipfile.ZIP_DEFLATED) as z:
        def add(name,body):
            if name in manifest['members']:assert manifest['members'][name]==H(body);return
            manifest['members'][name]=H(body);z.writestr(name,body)
        for path in (root/a.context).rglob('*'):
            if path.is_file():add('raw/'+path.relative_to(root).as_posix(),path.read_bytes())
        for path in root.glob('*'):
            if path.is_file() and (path.name.startswith(('ADDITIONAL_'+legacy_name,'ADDITIONAL_'+native_name,legacy_name,native_name,'NATIVE_CHECKS_'+native_name))):
                add('raw/'+path.name,path.read_bytes())
        requests=[(update['source_head'],path,meta['sha256']) for path,meta in update['source_changes'].items()]
        for row in additions:requests.append((row['source_head'],row['driver'],row['driver_source_sha256']))
        for actor,path,digest in requests:
            body=subprocess.check_output(['git','show',actor+':'+path],cwd=R)
            view,data=next((v,b) for v,b in [('raw_git',body),('LF_to_CRLF',body.replace(b'\n',b'\r\n'))] if H(b)==digest)
            member='exact-source/'+actor+'/'+path;add(member,data);manifest['sources'].append({'member':member,'retained_ref':actor,'path':path,'sha256':digest,'view':view})
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2)+'\n')
    with zipfile.ZipFile(output) as z:
        assert z.testzip() is None
        assert all(H(z.read(name))==digest for name,digest in manifest['members'].items())
    receipt={'archive':output.name,'sha256':H(output.read_bytes()),'bytes':output.stat().st_size,'all_member_CRC_and_SHA256_readbacks':True,'central_base':manifest['central_base'],'actual_body_recompiles':2,'unchanged_compiles_avoided':update['unchanged_module_compiles_avoided'],'actual_result':'ALL_PASS; nine drivers plus real legacy refusal/retry and native cold/refusals','no_new_fullperiod_or_full187_compile_claim':True}
    output.with_suffix('.json').write_text(json.dumps(receipt,indent=2)+'\n');print(output.name,receipt['bytes'])

if __name__=='__main__':main()
