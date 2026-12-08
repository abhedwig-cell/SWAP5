"""Checked original instantaneous interception routing correction, named E22 only."""
import hashlib,io,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='8bbe16b51e120527b56809f884e9ebe76083215b';H=lambda b:hashlib.sha256(b).hexdigest()

def correct(text):
    original=text;start=text.index('    subroutine ProcessMeteoDT') if '    subroutine ProcessMeteoDT' in text else text.index('   subroutine ProcessMeteoDT')
    end=text.index('    end subroutine ProcessMeteoDT',start) if '    end subroutine ProcessMeteoDT' in text[start:] else text.index('   end subroutine ProcessMeteoDT',start)
    body=text[start:end];old_body=body;changes=[]
    pairs=[
      ('if (aintcdt < small) then','if (aintcdt <= 0.d0 .OR. ((sw_inter /= 1 .AND. sw_inter /= 2) .AND. aintcdt < small)) then'),
      ('if (graidt + gird > small) then','if (graidt + gird > merge(0.d0,small,sw_inter == 1 .OR. sw_inter == 2)) then')]
    for old,new in pairs:
        assert body.count(old)==1,(old,body.count(old));body=body.replace(old,new,1);changes.append(dict(old=old,new=new,count=1))
    for q in reversed(changes):body=body.replace(q['new'],q['old'],1)
    assert body==old_body
    body=old_body
    for old,new in pairs:body=body.replace(old,new,1)
    generated=text[:start]+body+text[end:];reverse=generated
    for q in reversed(changes):reverse=reverse.replace(q['new'],q['old'],1)
    assert reverse==original
    declarations=original[:original.index('\ncontains\n')];assert generated.startswith(declarations)
    return generated,dict(original_normalized_sha256=H(original.encode()),corrected_sha256=H(generated.encode()),changes=changes,complete_inverse=True,public_and_private_declarations_literal=True,numerical_scope='Only SWINTER1/2 positive intercepted water loses the old small floor; all other law predicates retain the original threshold',new_routing_equations=0,original_balance_equations_literal=True,default_original_provider_changed=False)

def source():
    body=subprocess.check_output(['git','cat-file','blob',BASE+':reference/swap-4.3.1/source-archives/SWAP.ZIP'],cwd=ROOT);assert H(body)=='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
    original=zipfile.ZipFile(io.BytesIO(body)).read('SWAP/MOD_meteo.f90');text=original.decode().replace('\r\n','\n')
    generated,inverse=correct(text);inverse.update(original_archive_sha256=H(body),original_member_sha256=H(original),original_archive_member='SWAP/MOD_meteo.f90',model='instantaneous-interception-no-positive-loss-floor-energy22-v1')
    return generated.encode(),inverse
