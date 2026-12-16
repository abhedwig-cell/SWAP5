"""Local O0/O2 tests of the real abortable kernel, not SWAP model periods."""
import argparse,json,os,shutil,subprocess,time
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H
from app.coupled_recovery116.kernel_source import adapter,driver,PROTOCOL

R=Path(__file__).resolve().parents[2]
SOURCES=['src/solver/mod_soil_water_accepted_step_direction_contract.f90',
 'src/transaction/mod_accepted_trajectory_directional_sensitivity.f90',
 'src/transaction/mod_accepted_trajectory_directional_publication.f90',
 'src/transaction/mod_transaction_reference.f90','src/runtime/mod_canonical_contracts.f90',
 'src/runtime/mod_canonical_interval_runtime.f90','src/kernel/mod_kernel_transactions.f90',
 'src/runtime/mod_groundwater_coupling_contract.f90','src/runtime/mod_groundwater_swap_forcing_adapter.f90',
 'src/runtime/mod_groundwater_swap_transaction_participant.f90',
 'src/runtime/mod_groundwater_interface_mass_ledger.f90','src/runtime/mod_fmr_soil_water_application_host.f90']
INIT='2\n3 1000\n0 6 1 2 3 0 0 0 -10 -20 -30\n3 2000\n0 9 2 3 4 0 0 0 -40 -50 -60\n'
SNAP='-1 1\n-1 2\n'
END='0 0\n'


def accept(column,day):
    values={(1,1):'1 7 1 0 0 0 -11 -21 -31 2 2 3 0 0 0',
            (1,2):'2 7.5 .5 0 0 0 -12 -22 -32 2.5 2 3 0 0 0',
            (2,1):'1 10 1 0 0 0 -41 -51 -61 3 3 4 0 0 0'}
    return f'{column} {day}\n0 {column} {day}\n'+values[column,day]+'\n'


def cases():
    clean=INIT+SNAP+accept(1,1)+SNAP+accept(1,2)+SNAP+END
    abort=INIT+SNAP+'1 1\n1 1 1\n'+SNAP+'1 1\n1 1 1\n'+SNAP+accept(1,1)+SNAP+'1 2\n1 1 2\n'+SNAP+accept(1,2)+SNAP+END
    result={'clean':clean,'abort-retry':abort}
    for name,control in [('foreign-column','1 2 1'),('foreign-day','1 1 2'),('foreign-kind','2 1 1'),('extra-token','1 1 1 extra'),('short-control','1 1')]:
        result[name]=INIT+SNAP+'1 1\n'+control+'\n'+SNAP+accept(2,1)+SNAP+END
    result['physical-mass-refusal']=INIT+SNAP+'1 1\n0 1 1\n1 8 1 0 0 0 -11 -21 -31 3 2 3 0 0 0\n'+SNAP+accept(2,1)+SNAP+END
    result['oversized-control']=INIT+SNAP+'1 1\n1 1 1'+' '*123+'extra\n'+END
    return result


def run(work,builds,raw):
    actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain')
    assert not list(raw.iterdir()) and all(not list(p.iterdir()) for p in builds.values())
    fc=Path(shutil.which('gfortran')).resolve()
    q=dict(status='BEFORE_TYPED_ABORT_KERNEL_PROTOCOL_OBSERVATIONS',actual_source=actor,
      protocol=PROTOCOL,compiler=dict(path=str(fc),sha256=H(fc.read_bytes())),observations={},commands=[],
      SWAP_model_executions=0,thermal_model_executions=0,original_periods_reexecuted=0,
      manufactured_protocol_only=True,real_worker_replacement_qualified=False,
      whole_coupled_private_rollback_qualified=False,whole_SWAP_energy_qualified=False,
      excluded_pair_actual_selections=0,root_task_active=True)
    def save():(raw/'PROTOCOL116.json').write_text(json.dumps(q,indent=2)+'\n')
    def child(argv,cwd,label,timeout,stdin=None):
        row=dict(label=label,argv=list(map(str,argv)),status='BEFORE_CHILD');q['commands'].append(row)
        if stdin is not None:
            (raw/(label+'.stdin')).write_bytes(stdin);row['stdin']=dict(path=label+'.stdin',bytes=len(stdin),sha256=H(stdin))
        save();start=time.perf_counter()
        try:
            p=subprocess.run(row['argv'],cwd=cwd,input=stdin,capture_output=True,timeout=timeout)
            out,err,rc,censored=p.stdout,p.stderr,p.returncode,False
        except subprocess.TimeoutExpired as e:out,err,rc,censored=e.stdout or b'',e.stderr or b'',None,True
        for suffix,data in [('stdout',out),('stderr',err)]:
            (raw/(label+'.'+suffix)).write_bytes(data);row[suffix]=dict(path=label+'.'+suffix,bytes=len(data),sha256=H(data))
        row.update(status='CHILD_CENSORED' if censored else 'CHILD_RETURNED',returncode=rc,censored=censored,seconds=time.perf_counter()-start)
        save();return row
    save()
    for opt,b in builds.items():
        generated={};inverses={}
        for name,render in [('adapter116.f90',adapter),('main116.f90',driver)]:
            body,inverse=render();(b/name).write_bytes(body);generated[name]=H(body);inverses[name]=inverse
        flags=['-'+opt,'-ffree-line-length-none','-fcheck=all','-ffp-contract=off','-march=x86-64','-mtune=generic']
        exe=b/('day-abort116.exe' if os.name=='nt' else 'day-abort116')
        source_hashes={n:H((R/n).read_bytes()) for n in SOURCES}
        q['observations'][opt]=dict(generated=generated,complete_source_inverses=inverses,
            unchanged_kernel_source_sha256=source_hashes,flags=flags,
            compile_link_command_count=1,Fortran_units_compiled=14,unchanged_dependency_units_compiled=12,
            changed_control_units_compiled=2,cases={})
        save()
        row=child([fc,*flags,*[R/n for n in SOURCES],b/'adapter116.f90',b/'main116.f90','-o',exe],b,opt+'-compile-link',120)
        assert row['returncode']==0 and not row['censored'],row
        q['observations'][opt]['executable_sha256']=H(exe.read_bytes());save()
        for label,stdin in cases().items():
            d=raw/(opt+'-'+label);d.mkdir()
            row=child([exe,'HYBRID_NOMACRO_WATER','explicit-project'],d,opt+'-'+label,10,stdin.encode())
            q['observations'][opt]['cases'][label]=row
            assert not row['censored'],row
            assert row['returncode']==0 if label!='oversized-control' else row['returncode']!=0
            save()
    q['status']='ACTUAL_O0_O2_MANUFACTURED_ABORT_KERNEL_OBSERVATIONS_RETAINED_NOT_COUPLED_SWAP_QUALIFICATION'
    save();print(json.dumps(dict(status=q['status'],profiles=list(q['observations']),actual_protocol_children=sum(len(v['cases']) for v in q['observations'].values()),SWAP_model_executions=0)))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);a=p.parse_args()
    run(a.work,{opt:a.work/('science116-abort-kernel-'+opt+'-v1') for opt in ['O0','O2']},a.raw)
