"""Five additional explicitly synthetic process vectors; prior three stay frozen."""
from pathlib import Path
import copy,hashlib,json,re
E=Path(__file__).parent;W=E.parent
SHA=lambda b:hashlib.sha256(b).hexdigest()
def create():
 root=W/'tillage43-synthetic-inputs-v5';assert root.is_dir() and not list(root.iterdir())
 previous=json.loads((W/'tillage43-synthetic-inputs-v4/SYNTHETIC_SOURCE.json').read_bytes())
 base=next(v for v in previous['contexts'] if v['case']=='loosen-repeat');records=[]
 for model,redist in [(2,2),(3,2),(1,1),(2,1),(3,1)]:
  name=f'model{model}-redist{redist}-repeat';d=root/name;d.mkdir();item=copy.deepcopy(base);item['case']=name
  for rel,digest in base['inventory'].items():
   b=(W/'tillage43-synthetic-inputs-v4/loosen-repeat'/rel).read_bytes();assert SHA(b)==digest;p=d/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
  p=d/'swap.swp';text=p.read_bytes().decode('cp1252')
  for field,old,new in [('i_n_model',1,model),('iRedist',2,redist)]:
   text,n=re.subn(r'(?mi)^(\s*'+field+r'\s*=\s*)'+str(old)+r'(?=\s|$)',lambda m:m[1]+str(new),text);assert n==1
  if model==3:
   assert text.count(' iType_Tillage Rho_cons Rho_tillage k_R')==1
   text=text.replace(' iType_Tillage Rho_cons Rho_tillage k_R',' iType_Tillage Rho_cons Rho_tillage k_R Rho_match N_match')
   text,n=re.subn(r'(?m)^( 1 1300\.0 1000\.0 0\.1000)(\r?$)',r'\1 1100.0 1.4\2',text);assert n==1
   item['synthetic_matching_coefficients']=dict(Rho_match=1100.0,N_match=1.4)
  p.write_bytes(text.encode('cp1252'));item.update(n_model=model,redistribution=redist)
  item['inventory']={p.relative_to(d).as_posix():SHA(p.read_bytes()) for p in d.rglob('*') if p.is_file()};records.append(item)
 q=dict(previous,contexts=records,additional_cases_only=True,prior_three_contexts_not_reexecuted=True,
  declared_additional_changes=['n-model1/2/3 and redistribution1/2 original choices','Explicit synthetic model3 matching pair Rho_match1100 and N_match1.4 within original reader ranges'],
  status='FIVE_ADDITIONAL_SYNTHETIC_FIXTURES_NOT_YET_QUALIFIED')
 (root/'SYNTHETIC_SOURCE.json').write_text(json.dumps(q,indent=2)+'\n');print(q['status'])
if __name__=='__main__':create()
