"""One predeclared finer uniform mesh; preserve actual budget refusal and native owners."""
import json,zlib
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from audit_science03_time_refine import inventory
RAW=PREVIOUS.parent/'time-refine20'
def load(p):return json.loads(Path(p).read_text())
def run():
    profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));assert r['status']=='REFINEMENT_REFUSED_REQUIRES_DIAGNOSIS'
        assert r['steps']==32 and r['step_duration']==2**-20 and len(r['runs'])==2
        for x in r['runs']:
            assert x['returncode']!=0 and x['seconds']<20
            assert '20001' in x['stdout'] and 'legacy-reference-retry' in x['stdout'] and 'work-limit' in x['stdout']
        folder=Path(r['folder']);files={}
        for p in folder.rglob('*.bin'):
            data=p.read_bytes();assert zlib.crc32(data[:-4])==int.from_bytes(data[-4:],'little');files[p.relative_to(folder).as_posix()]=sha(p)
        for i in range(2,5):assert files[f'write/step{i:03d}.bin']==files[f'read/step{i:03d}.bin']
        assert files['write/step004.bin']==files['write/refusal-owner.bin']==files['read/refusal-owner.bin']
        for mode in ('write','read'):
            for p in (folder/mode).glob('step*-before.bin'):assert p.read_bytes()==p.with_name(p.name.replace('-before','-after')).read_bytes()
            assert files[mode+'/step005-before.bin']==files[mode+'/step004.bin']
        rows=inventory(r['runs']);assert len(rows)==21
        work=[int(l.split()[1]) for l in r['runs'][0]['stdout'].splitlines() if l.lstrip().startswith('FMR_SOURCE')]
        assert work==[9147,10771,15766,19686,20001]
        states=[l.split()[1:] for l in r['runs'][0]['stdout'].splitlines() if l.startswith('ARRIVAL_FMR_STATE')];assert len(states)==4 and float(states[-1][1])<0
        assert float(states[-1][0])==1+4*2**-20
        profiles[opt]=dict(files=files,inventory=rows,work=work,last_accepted_state=states[-1],max_native_seconds=max(x['seconds'] for x in r['runs']))
    for k in ('files','inventory','work','last_accepted_state'):assert profiles['O0'][k]==profiles['O2'][k],k
    result=dict(status='PREDECLARED_UNIFORM20_FOUR_ACCEPTS_EXACT_OWN_READER_FIFTH_ORDINARY_WORK_REFUSAL_TIME_CONVERGENCE_OPEN',profiles=profiles,
       decision='No time convergence claim. A32step requested uniform2^-20mesh from same original physical start accepts4proposals, preserving8fine-half grown upper history frames. Fifth full proposal from1+4*2^-20to1+5*2^-20refuses20001ordinary coupled material work before a contact-arrival root; source status2work-limit/legacy-reference-retry. No failed state committed. Original state/histories differ from other meshes at same physical clock and may not be interchanged.',
       independent='All21completed physical proposal intervals pass independent Decimal80native retention increment plus actual matrix/macro inventory minus exact external input. ExactO0/O2currentfiles and separately read own continuation/refused owner. This is a true fixed work-limit refusal, not a proof of absent physical/discrete root, event phase change or Jacobian defect. Full endpoint/event/history convergence remains unqualified.',
       next='Localize ordinary source work on exactly this fifth full attempt, including immutable-history reference preparation, per-frame birth-reference queries, actual same-state source/iteration calls and paid prefix reuse. Derive a reusable read-only immutable prefix plan only if measured repeated work supports it; retain all physical source/error/owner/budget gates. Do not repair a new Jacobian or enlarge caps.',original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status']);print('refused owner',profiles['O0']['files']['write/refusal-owner.bin'])
if __name__=='__main__':run()
