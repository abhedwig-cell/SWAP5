"""Actual coherent source mutations must refuse before build/native execution."""
import argparse,hashlib,json,re,shutil,sys,traceback,zlib,struct
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'app/hybrid_water'))
from macro_season13 import prepare,verify_bundle
H=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--bundle',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir();cases=[]
 verify_bundle(a.bundle)
 for label in ('missing-crop','reordered-crops','weather-year-missing','source-path-escape','source-hash','unsupported-IDEV','overlapping-calendar','material-origin'):
  root=a.output/label;shutil.copytree(a.input.parent,root,ignore=shutil.ignore_patterns('strict-reference-input'));path=root/a.input.name;d=json.loads(path.read_text())
  def rebind_projects():
   for row in d['crop_projects']:
    q=root/row['path'];c=json.loads(q.read_text())
    for inp in c['inputs'].values():inp['sha256']=H((root/inp['path']).read_bytes())
    q.write_text(json.dumps(c,indent=2));row['sha256']=H(q.read_bytes())
  if label=='missing-crop':d['crop_projects'].pop()
  if label=='reordered-crops':d['crop_projects'].reverse()
  if label=='weather-year-missing':d['weather_files'].pop('1999')
  if label=='source-path-escape':d['crop_projects'][0]['path']='../escape.json'
  if label=='source-hash':d['crop_projects'][0]['sha256']='0'*64
  if label=='unsupported-IDEV':
   q=root/'original/wintcer1.crp';b=q.read_bytes();new,n=re.subn(rb'(?mi)^(\s*IDEV\s*=\s*)1\b',rb'\g<1>2',b);assert n==1;q.write_bytes(new);rebind_projects()
  if label=='overlapping-calendar':
   q=root/'original/swap.swp';b=q.read_bytes();assert b.count(b'1999-01-01')==1;q.write_bytes(b.replace(b'1999-01-01',b'1998-01-02'));rebind_projects()
  if label=='material-origin':
   q=root/'material.json';m=json.loads(q.read_text());m['values']['origin_t1900']+=1;q.write_text(json.dumps(m));rebind_projects()
  path.write_text(json.dumps(d,indent=2))
  try:prepare(path)
  except (ValueError,AssertionError)as e:cases.append(dict(label=label,refused=True,error_type=type(e).__name__,reason=str(e),native_calls=0,compiler_calls=0))
  else:raise AssertionError('Malformed seasonal source accepted '+label)
 # A coherent native CRC cannot authorize a different regenerated controls packet.
 root=a.output/'forged-packet';root.mkdir();shutil.copytree(a.bundle/'source',root/'source');shutil.copytree(a.bundle/'input',root/'input');(root/'APPLICATION.json').write_bytes((a.bundle/'APPLICATION.json').read_bytes());q=root/'input/native-input/controls09.bin';b=bytearray(q.read_bytes());x=struct.unpack_from('<d',b,16)[0];struct.pack_into('<d',b,16,x*2);struct.pack_into('<I',b,len(b)-4,zlib.crc32(b[:-4]));q.write_bytes(b)
 try:verify_bundle(root)
 except ValueError as e:
  assert 'Changed regenerated normalized packet' in str(e),str(e)
  cases.append(dict(label='CRC-correct-regenerated-controls',refused=True,reason=str(e),native_calls=0,compiler_calls=0))
 else:raise AssertionError('Forged source packet accepted')
 report=dict(status='ACTUAL_NORMALIZED_SEASON_SOURCE_AND_PACKET_REFUSALS_PASS',cases=cases,model_calls=0,compiler_calls=0);(a.output/'REPORT13.json').write_text(json.dumps(report,indent=2)+'\n');print(report['status'],len(cases))
if __name__=='__main__':main()
