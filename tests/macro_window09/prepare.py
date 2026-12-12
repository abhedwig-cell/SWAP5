"""Recover exact original input and native predecessor, without model replay."""
import argparse,hashlib,importlib.util,io,json,os,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='620cedde7ab87d857cfdd9f3cacfd4d5b1bb1f51'
def prepare(out):
 out=Path(out)
 spec=importlib.util.spec_from_file_location('mapping07_source_prepare',ROOT/'tests/macro_mapping07/prepare.py')
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.prepare(out)
 env={**os.environ}
 if env.get('GITHUB_ACTIONS')=='true':env.pop('GIT_NO_LAZY_FETCH',None)
 else:env['GIT_NO_LAZY_FETCH']='1'
 raw=subprocess.check_output(['git','show',BASE+':integration/macro-public08/PUBLIC_RAW.zip'],cwd=ROOT,env=env)
 assert hashlib.sha256(raw).hexdigest()=='28675d6dbef2de965d44795d8579c96ee911814a6b4bcd0223645bf173d62e99'
 z=zipfile.ZipFile(io.BytesIO(raw));manifest=json.loads(z.read('manifest.json'));row=next(r for r in manifest['files']if r['path']=='O0-007/hot.bin')
 b=z.read(row['member']);assert hashlib.sha256(b).hexdigest()==row['sha256']=='a3dbc5f83001cf5524c5b44333eb64abe565456459bbd0d6ed9ea92908c67548'
 (out/'original-hot.bin').write_bytes(b)
 (out/'native-origin-custody.json').write_text(json.dumps(dict(commit=BASE,archive_sha256=hashlib.sha256(raw).hexdigest(),selected_member=row,model_replays=0),indent=2)+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args();prepare(a.out)
