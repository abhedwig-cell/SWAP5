"""Release only the four completed release probes after exact central custody."""
from pathlib import Path
import json,subprocess,sys
E=Path(__file__).parent;W=E.parent;R=Path('C:/Users/Veldh012/swap5-nomacro-scheduled-chemical01');WRAPPER=Path('C:/Users/Veldh012/OneDrive - Wageningen University & Research/Documents/ChatGPT/SWAP5-finaliseren');TOOL=WRAPPER/'tools/storage/cleanup.py';TASK='01a1e8b4-228b-75f1-8ac4-b07ca1e15713';P='integration/f-ci/nomacro-complete01/'
data='80bac7b3ba28099ed40a7e74e23830403a5c0468'
for name in ['RELEASE06_CURRENT_SOURCE_ADMISSION_V4.json','RELEASE06_ACTUAL_CANONICAL_SOURCE_ADMISSION_V1.json','RELEASE06_METADATA_ACTUAL_M_SCOPE_V1.json','RELEASE06_FINAL_SOURCE_DISTRIBUTION.zip','RELEASE06_FINAL_DELIVERY_V1.json']:
 assert subprocess.check_output(['git','cat-file','blob',data+':'+P+name],cwd=R)==(E/name).read_bytes()
rows=[]
for name in ['release06-current-source-admission-v4','release06-canonical-source-admission-v1','release06-final-source-distribution-v1','release06-final-custody-index-v1']:
 path=W/name;process=subprocess.run([sys.executable,'-B',str(TOOL),'release','--task',TASK,'--path',str(path)],cwd=WRAPPER,capture_output=True,text=True);assert process.returncode==0,process.stderr
 rows.append(dict(path=str(path),returncode=0,tool_response=json.loads(process.stdout),retained_data=data,reason='Completed reproducible proof/archive/index copies; exact original source, science, failure roles, final artifact and receipts centrally retained and read back'))
(E/'RELEASE06_FINAL_PROBE_RELEASES_V3.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf8',newline='\n');print('Released',len(rows),'own completed probes; historical resources and other tasks unchanged')
