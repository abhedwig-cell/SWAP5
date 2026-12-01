"""Independent bounded reachability exclusion on the original model entry path."""
import csv,hashlib,io,json,re,subprocess,zipfile
from pathlib import Path
R=Path(__file__).resolve().parent;E=R/'evidence';repo=R.parents[2]
pin='306589fea3353cde0fe61d04d018d3bf93cef759'
raw=subprocess.check_output(['git','-C',str(repo),'show',pin+':reference/swap-4.3.1/source-archives/SWAP.ZIP']);z=zipfile.ZipFile(io.BytesIO(raw));excluded=set();calls=[]
for n in z.namelist():
 if not n.endswith('.f90'):continue
 active=''
 for i,line in enumerate(z.read(n).decode('cp1252').splitlines()):
  code=line.split('!')[0];m=re.match(r'\s*subroutine\s+(\w+)',code,re.I)
  if m:active=m[1].lower()
  if re.search(r'\bcall\s+read_macropore\s*\(',code,re.I):calls.append(dict(source=n,line=i+1,statement=code.strip()))
  if active=='read_macropore' and re.search(r'\bcall\s+rd\w*\s*\(',code,re.I):excluded.add((n,str(i+1)))
  if re.match(r'\s*end\s+subroutine\b',code,re.I):active=''
assert len(calls)==1 and re.search(r'if\s*\(\s*swmacro\s*==\s*1\s*\)',calls[0]['statement'],re.I)
rows=list(csv.DictReader((E/'original_reader_sites.csv').open()))
for r in rows:r['reachability']='EXCLUDED_SWMACRO0_NORMAL_MODEL_ENTRY' if (r['source'],r['line']) in excluded else 'UNKNOWN_NOT_A_VALID_CONFIGURATION_CLAIM'
with (E/'original_reader_sites_scoped.csv').open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
(E/'macro_reader_exclusion.json').write_text(json.dumps(dict(pin=pin,original_archive_sha256=hashlib.sha256(raw).hexdigest(),sole_original_direct_call=calls,excluded_direct_reader_CALL_sites=len(excluded),lexical_pattern='CALL RD... only; excludes function-form presence inquiries from the count',claim_scope='Ordinary original model entry with SWMACRO0; not arbitrary external module calls or a complete valid-domain reachability analysis'),indent=2)+'\n')
