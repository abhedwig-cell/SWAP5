"""Current E21 candidate scope: whole actual E20 postimage preserved literally."""
import hashlib,io,json,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='87bbaa08129b64f9c419c3180a654b6a07d45069'
sys.path.insert(0,str(ROOT))
H=lambda b:hashlib.sha256(b).hexdigest()

def check():
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip()
    assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
    changes=subprocess.check_output(['git','diff','--name-status',BASE,head],cwd=ROOT).decode().splitlines();assert changes
    for row in changes:
        status,path=row.split('\t');assert status=='A' and (path.startswith(('app/soil_energy21/','tests/nomacro_energy21/','integration/nomacro-energy21/')) or path=='.github/workflows/nomacro-energy21.yml'),row
    raw=subprocess.check_output(['git','cat-file','blob',BASE+':reference/swap-4.3.1/source-archives/SWAP.ZIP'],cwd=ROOT)
    assert H(raw)=='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
    z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
    integral=z.read('SWAP/integral.f90').decode().lower().replace(' ','');assert 'qrotts=qrosum*dt' in integral and 'iqrot=iqrot+qrotts' in integral
    from app.soil_energy21.render import adapter
    generated,inverse=adapter();assert inverse['complete_inverse']
    return dict(status='CURRENT_E21_ADDITIONS_ONLY_WHOLE_ACTUAL_E20_POSTIMAGE_LITERAL_PASS',actual_head=head,base=BASE,changes=changes,checked_adapter=inverse,default_release_and_all_closed_owners_unchanged=True,original_B1_source_unchanged=True,original_actual_integral_sha256=H(z.read('SWAP/integral.f90')),whole_SWAP_energy_qualified=False,canonical_admitted=False,excluded_pair_actual_selections=0)

if __name__=='__main__':print(json.dumps(check(),indent=2))
