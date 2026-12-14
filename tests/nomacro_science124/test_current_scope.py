"""Coherent source, scientific-role, dispatch and seal corruption controls."""
import copy
import json
import sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git,blobs
from tests.nomacro_science124 import current_scope as s
from tests.nomacro_science124.verify import sealed,validate_sealed,SEAL


def main():
    positive=s.check();sealed()
    original=s.tree('HEAD')
    names=sorted(set(s.fixed_source())|s.DISPATCH|s.META|s.OWNER)
    bodies=blobs('HEAD',names);results=[]
    def reject(label,path=None,body=None,delete=False,seal=False):
        now=dict(original);changed=dict(bodies)
        if delete:now.pop(path)
        elif path is not None:
            changed[path]=body;now[path]=s.blob_entry(body)
        try:
            if seal:
                validate_sealed(s.tree(SEAL),now,lambda p:git('show',SEAL+':'+p),changed.__getitem__)
            else:s.validate(now,changed.__getitem__)
        except (AssertionError,KeyError):results.append(dict(control=label,refused=True))
        else:raise AssertionError('Coherent counterfactual accepted: '+label)
    for path in sorted(s.fixed_source()):
        reject('qualified/inherited source:'+path,path,bodies[path]+b'\n! coherent source mutation124\n')
    for path in sorted(s.DISPATCH):
        for i,chunk in enumerate(s.insertions()[path]):
            raw=chunk.encode();assert bodies[path].count(raw)==1
            reject('remove current dispatch:'+path+':'+str(i),path,bodies[path].replace(raw,b'',1))
            reject('duplicate current dispatch:'+path+':'+str(i),path,bodies[path].replace(raw,raw+raw,1))
        reject('alter prior dispatch body:'+path,path,bodies[path]+b'\n# changed prior dispatch\n')
    for path in ['tests/nomacro_science122/verify.py','tests/nomacro_science121/verify.py','tests/macro_integration05/verify.py']:
        assert path in original
        reject('old closed owner:'+path,path,git('show','HEAD:'+path)+b'\n# changed closed owner\n')
    reject('uncontracted new public source','app/joint_native124/uncontracted.py',b'raise RuntimeError("uncontracted")\n')
    reject('missing qualified public caller','app/joint_native124/original_project.py',delete=True)
    status_path=s.PREFIX+'STATUS.json';status=json.loads(bodies[status_path])
    changes={'whole_SWAP_energy_qualified':True,'whole_crop_energy_qualified':True,
             'original_frozen_material_full_energy_qualified':True,
             'historical_scientific_equivalence':'QUALIFIED','canonical_admitted':True,
             'total_normal_profiles':7,'total_normal_public_processes':13,
             'total_normal_thermal_prefixes':3545,'local_caller_accepted_thermal_prefixes':2779,
             'local_caller_persistent_accepted_not_durable_failures':0,
             'same_legacy_worker_private_heap_restored':True,
             'physical_Fortran_units_compiled':False,
             'excluded_pair_actual_or_negative_model_selections':1}
    for key,value in changes.items():
        assert key in status
        altered=copy.deepcopy(status);altered[key]=value
        reject('scientific fact/type/role:'+key,status_path,(json.dumps(altered,indent=2)+'\n').encode())
    custody_path=s.PREFIX+'CURRENT_CUSTODY_V1.json';custody=json.loads(bodies[custody_path])
    for key,field,value in [('local_public124','actual_public_producer','0'*40),
                            ('first_native124','Windows_qualified',True),
                            ('completed_native124','Windows2022_archival_unequal_role_preserved',False),
                            ('caller_faults124','actual_unpublished_accepted_pair_evidence_capsules',0)]:
        altered=copy.deepcopy(custody);altered[key][field]=value
        reject('source or failure custody:'+key+':'+field,custody_path,(json.dumps(altered,indent=2)+'\n').encode())
    reject('recovery altered',s.PREFIX+'RECOVERY.md',bodies[s.PREFIX+'RECOVERY.md']+b'\nchanged\n')
    for name in ['CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json']:
        path=s.PREFIX+name;altered=json.loads(bodies[path]);altered['canonical_admitted']=True
        reject('premature actual admission:'+name,path,(json.dumps(altered,indent=2)+'\n').encode())
    contract=json.loads(bodies[s.CONTRACT]);contract['qualified_source']='0'*40
    reject('source contract anchor changed',s.CONTRACT,(json.dumps(contract,indent=2)+'\n').encode())
    for path in sorted(s.OWNER):reject('sealed current owner:'+path,path,bodies[path]+b'\n# changed owner after seal\n',seal=True)
    out=dict(status='CURRENT124_COHERENT_SOURCE_CUSTODY_ROLE_AND_SEAL_CORRUPTIONS_REFUSED',
             actual_head=git('rev-parse','HEAD').decode().strip(),positive=positive,
             controls=len(results),counterfactuals=results,compiler_executions=0,model_executions=0,
             excluded_pair_actual_or_negative_model_selections=0)
    print(json.dumps(out,indent=2))
    return out


if __name__=='__main__':main()
