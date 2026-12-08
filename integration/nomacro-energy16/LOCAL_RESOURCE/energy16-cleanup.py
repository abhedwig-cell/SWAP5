import argparse,json,subprocess,sys
from pathlib import Path
E=Path(__file__).parent;W=E.parent
tool=Path('C:/Users/Veldh012/OneDrive - Wageningen University & Research/Documents/ChatGPT/SWAP5-finaliseren/tools/storage/cleanup.py');task='01a1e8b4-228b-75f1-8ac4-b07ca1e15713'
p=argparse.ArgumentParser();p.add_argument('--apply',action='store_true');a=p.parse_args()
def run(args):
 q=subprocess.run([sys.executable,str(tool),*args],capture_output=True,text=True,encoding='utf8');return dict(exit_code=q.returncode,stdout=q.stdout,stderr=q.stderr)
if not a.apply:
 assert len(json.loads((E/'ENERGY16_CUSTODY_PREFLIGHT.json').read_text(encoding='utf8'))['archives'])==3
 releases=[run(['release','--task',task,'--path',str(W/name)]) for name in ('energy16-O0-v1','energy16-O2-v1','energy16-meteo-water-v1')]
 assert all(q['exit_code']==0 for q in releases)
 (E/'ENERGY16_RELEASES.json').write_text(json.dumps(releases,indent=2)+'\n',encoding='utf8')
result=run(['cleanup',*(['--apply'] if a.apply else []),'--task',task]);(E/('ENERGY16_CLEANUP_'+('APPLY' if a.apply else 'PREVIEW')+'.json')).write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
q=json.loads(result['stdout']);print(json.dumps(dict(exit_code=result['exit_code'],net_free_change=q['net_free_change'],blocked_count=q['blocked_count'],selected=[x for x in q['results'] if x['status']!='retained'])))
