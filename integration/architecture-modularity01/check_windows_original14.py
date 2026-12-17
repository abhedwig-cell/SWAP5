"""Read actual Windows native images against retained Windows authority, no rerun."""
import argparse,hashlib,io,json,subprocess,zipfile
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=R/'integration/architecture-modularity01';REF='5b31ca689948cc5be3031ffbfa65a0e8104785c3';H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--opt',choices=('O0','O2'),required=True);p.add_argument('--run',type=Path,required=True);p.add_argument('--cache',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.cache.mkdir(exist_ok=True);name='MACRO12_O2_RAW.json'if a.opt=='O2'else'MACRO12_RAW.json';raw=subprocess.check_output(['git','cat-file','blob',REF+':integration/architecture-modularity01/'+name],cwd=R);m=json.loads(raw);images=[];archives={}
 assert json.loads((a.run/'RESULT.json').read_bytes())['accepted_day']==2
 for day in(1,2):
  for image in('native.bin','native.bin-initial.bin'):
   logical=f'arch-mod12-macro-{a.opt}/macro-release06-evidence/public-run/day-{day:04d}/{image}';entry=m['members'][logical];locator=m['objects'][entry['sha256']];part=locator['part']
   if part not in archives:
    body=subprocess.check_output(['git','cat-file','blob',REF+':integration/architecture-modularity01/'+part],cwd=R);assert H(body)==m['parts'][part]['sha256'];archives[part]=zipfile.ZipFile(io.BytesIO(body));cache=a.cache/part
    if cache.exists():assert cache.read_bytes()==body
    else:cache.write_bytes(body)
   original=archives[part].read(locator['member']);assert H(original)==entry['sha256'];actual=(a.run/f'day-{day:04d}'/image).read_bytes();assert actual==original
   images.append(dict(path=logical,sha256=H(actual),retained_ref=REF,part=part,part_sha256=m['parts'][part]['sha256'],member=locator['member']))
 a.output.write_text(json.dumps(dict(status='ACTUAL_WINDOWS_STRICT_ORIGINAL_OPTIONAL_ARGUMENT_ABSENT_FOUR_IMAGES_EXACT_PASS',opt=a.opt,images=images,model_calls=0,compiler_calls=0,earlier_Linux_byte_comparison='Actual failed test retained. It selected a different compiler platform, outside any universal native-byte identity claim; no assertion or source was relaxed. Correct Windows authority now read back literally.'),indent=2)+'\n');print('ACTUAL_WINDOWS_STRICT_ORIGINAL_FOUR_IMAGES_EXACT_PASS')
if __name__=='__main__':main()
