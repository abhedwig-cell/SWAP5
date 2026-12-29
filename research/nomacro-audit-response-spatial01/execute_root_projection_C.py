"""Compile/link actual original public root projection and enumerate its outputs."""
from decimal import Decimal as D
from fractions import Fraction
from pathlib import Path
import csv, hashlib, io, json, os, subprocess, sys, time, zipfile
from retained_spatial_diagnosis import grid_and_tokens

R=Path(__file__).resolve().parents[2]
W=Path('C:/Users/Veldh012/SWAP5-work/01a1e8b4-228b-75f1-8ac4-b07ca1e15713-a9ded600')
E=W/'evidence/audit-response-spatial01/block-C-v3'
S=Path('C:/Users/Veldh012/OneDrive - Wageningen University & Research/Documents/ChatGPT/SWAP5-finaliseren')
P=Path('C:/Users/Veldh012/swap5-coverage-evidence/J_windows_provider')
TASK='01a1e8b4-228b-75f1-8ac4-b07ca1e15713'
AUDIT='60527ce30ef106ba37dda708d5c56769e49ed6e7'
SHA=lambda b:hashlib.sha256(b).hexdigest()
DRIVER='''program root_projection
  use MOD_grid,only:numnod,zbotcp
  use plant_interface,only:rd,noddrz,fl_start_cropemergence
  use MOD_cropdevelopment,only:initialize_rootextension
  implicit none
  integer::i,j,ncases,ngrid
  read(*,*)ngrid
  do j=1,ngrid
    read(*,*)numnod,ncases
    read(*,*)zbotcp(1:numnod)
    do i=1,ncases
      read(*,*)rd
      fl_start_cropemergence=.false.
      call initialize_rootextension()
      write(*,'(i0,1x,i0,1x,es25.17e3,1x,i0,1x,es25.17e3)')j,i,rd,noddrz,zbotcp(noddrz)
    end do
  end do
end program
'''

def main():
    os.environ.update(PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',OMP_NUM_THREADS='1')
    os.environ['PATH']='C:/msys64/ucrt64/bin;'+os.environ['PATH']
    assert not E.exists();E.mkdir(parents=True)
    def git(*args):return subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false',*args],cwd=R)
    head=git('rev-parse','HEAD').decode().strip()
    report=dict(source=head,audit=AUDIT,protocol='629bcef240',events=[],grids=[],status='RUNNING',advancing_model_executions=0)
    def save(): (E/'RESULT.json').write_text(json.dumps(report,indent=2)+'\n')
    def run(label,cmd,cwd,timeout,stdin=None):
        event=dict(label=label,command=list(map(str,cmd)),cwd=str(cwd));report['events'].append(event);save()
        start=time.perf_counter()
        p=subprocess.run(event['command'],cwd=cwd,input=stdin,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout)
        (E/(label+'.stdout')).write_bytes(p.stdout);(E/(label+'.stderr')).write_bytes(p.stderr)
        event.update(returncode=p.returncode,seconds=time.perf_counter()-start,stdout_sha256=SHA(p.stdout),stderr_sha256=SHA(p.stderr));save()
        assert p.returncode==0,(label,p.stderr[-2000:]);return p.stdout
    try:
        raw=git('show',AUDIT+':docs/audits/SWAP5-NOMACRO-SCIENCE-AUDIT01/evidence/RAW_AUDIT_OUTPUTS.zip')
        assert SHA(raw)=='b29cac8b884f840291185f664283f76ab8f07401f5adca9d02751047c9173f7a'
        z=zipfile.ZipFile(io.BytesIO(raw));requests=[];inputlines=['6'];checks=[]
        for project in ['grass','hupsel']:
            for f in [1,2,4]:
                root=f'canonical-v2/{project}-dt0.01-grid{f}'
                swp=z.read(root+'-input/swap.swp');_,cells,_,_,_=grid_and_tokens(swp)
                csvraw=z.read(root+'-full/original/result_output.csv')
                rows=list(csv.DictReader(l for l in csvraw.decode('cp1252').splitlines() if l.strip() and not l.startswith('*')))
                assert len(rows)==401
                eligible=[(i,r['DATE'],Fraction(D(r['RD']))) for i,r in enumerate(rows) if i>0 and D(r['RD'])>0]
                excluded=[dict(day=i,date=r['DATE'],RD=r['RD']) for i,r in enumerate(rows) if i>0 and D(r['RD'])<=0]
                label=f'{project}-g{f}';requests.append((label,eligible,cells))
                inputlines += [f'{len(cells)} {len(eligible)}',' '.join(str(-float(b)) for a,b,soil in cells)]
                inputlines += [str(float(rd)) for day,date,rd in eligible]
                report['grids'].append(dict(label=label,nodes=len(cells),actual_recorded_positive_RD_states=len(eligible),
                    no_crop_or_nonpositive_RD_exclusions=excluded,input_swp_sha256=SHA(swp),original_csv_sha256=SHA(csvraw)))
                for day,date,rd in eligible:
                    # Source's first bottom strictly deeper than RD-1e-8.
                    node=next(i+1 for i,(a,b,soil) in enumerate(cells) if b>rd-Fraction(D('1e-8')))
                    checks.append(dict(label=label,day=day,date=date,RD=str(float(rd)),node=node,bottom=str(float(cells[node-1][1])),
                        physical_support_overshoot=str(float(cells[node-1][1]-rd))))
        data=('\n'.join(inputlines)+'\n').encode();(E/'actual-recorded-RD-component-input.txt').write_bytes(data)
        (E/'root_projection.f90').write_text(DRIVER)
        original=(P/'build/swap-selected/MOD_cropdevelopment.f90').read_bytes()
        originalarchive=P/'distribution/SWAP_4.3.1/tools/SWAP/source/SWAP.ZIP'
        assert SHA(originalarchive.read_bytes())=='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
        originalzip=zipfile.ZipFile(originalarchive)
        matches=[n for n in originalzip.namelist() if n.lower().endswith('/mod_cropdevelopment.f90') or n.lower()=='mod_cropdevelopment.f90']
        assert len(matches)==1
        literal=originalzip.read(matches[0]);(E/'literal-ZIP-MOD_cropdevelopment.f90').write_bytes(literal)
        sys.path.insert(0,str(R/'tools/vq'))
        from b0_source_runner import select_dec_branches
        assert select_dec_branches(literal.decode('cp1252')).encode('cp1252')==original
        routine=lambda b:b.split(b'   subroutine initialize_rootextension ()',1)[1].split(b'   end subroutine initialize_rootextension',1)[0]
        assert routine(literal)==routine(original)
        report['literal_ZIP_module_sha256']=SHA(literal)
        report['official_compiler_selection_source_sha256']=SHA((R/'tools/vq/b0_source_runner.py').read_bytes())
        report['literal_root_projection_routine_unchanged']=True
        (E/'literal-original-MOD_cropdevelopment.f90').write_bytes(original)
        obj=P/'build/swap-obj';tt=P/'build/ttutil-obj/libttutil.a'
        originalobjs=[p for p in sorted(obj.glob('*.o')) if p.name.lower() not in ['swap_main.o','mod_cropdevelopment.o']]
        report.update(literal_original_module_sha256=SHA(original),driver_sha256=SHA(DRIVER.encode()),input_sha256=SHA(data),
            original_provider_SHA256=SHA((P/'PREPARED.json').read_bytes()),provider_objects={p.name:SHA(p.read_bytes()) for p in originalobjs},
            original_ttutil_sha256=SHA(tt.read_bytes()),compiler_sha256=SHA(Path('C:/msys64/ucrt64/bin/gfortran.exe').read_bytes()),profiles={});save()
        for opt in ['O0','O2']:
            allocation=subprocess.check_output([sys.executable,'-B',str(S/'tools/storage/cleanup.py'),'allocate','--task',TASK,'--kind','build','--name','spatialC-root-'+opt+'-v3','--variant',opt,'--source-ref',head,'--recipe','Compiler-selected original MOD_cropdevelopment.f90 and root_projection.f90 -'+opt+'; link unchanged provider object manifest and TTUTIL; exact argv in block-C-v3/RESULT.json'],cwd=S)
            (E/(opt+'-allocation.json')).write_bytes(allocation);build=Path(json.loads(allocation)['path'])
            flags=['gfortran','-'+opt,'-ffree-line-length-none','-fcheck=all','-ffp-contract=off','-march=x86-64','-mtune=generic','-I'+str(obj),'-I'+str(P/'build/ttutil-obj')]
            run(opt+'-module',flags+['-c',E/'literal-original-MOD_cropdevelopment.f90','-o',build/'original_crop.o'],build,120)
            run(opt+'-driver',flags+['-I'+str(build),'-c',E/'root_projection.f90','-o',build/'driver.o'],build,120)
            exe=build/'projection.exe'
            run(opt+'-link',['gfortran','-o',exe,build/'driver.o',build/'original_crop.o',*originalobjs,tt],build,120)
            output=run(opt+'-component',[exe],build,30,data)
            lines=output.decode().splitlines();assert len(lines)==len(checks)
            maxres=D(0)
            for line,expected in zip(lines,checks):
                g,i,rd,node,bottom=line.split()
                assert int(node)==expected['node'] and abs(D(rd)-D(expected['RD']))<=D('1e-10')
                residual=abs(D(bottom)+D(expected['bottom']));maxres=max(maxres,residual);assert residual<=D('1e-10')
            report['profiles'][opt]=dict(actual_component_states=len(lines),all_exact_enumeration_nodes_match=True,
                max_bottom_residual_cm=str(maxres),executable_sha256=SHA(exe.read_bytes()),
                scope='Original root module and driver optimization only; other authentic provider objects mixed')
            save()
        report['O0_O2_component_outputs_byte_identical']=(E/'O0-component.stdout').read_bytes()==(E/'O2-component.stdout').read_bytes()
        assert report['O0_O2_component_outputs_byte_identical']
        (E/'independent-projection-details.json').write_text(json.dumps(checks,indent=2)+'\n')
        report['projection_summary']={r[0]:dict(min_overshoot_cm=min(float(c['physical_support_overshoot']) for c in checks if c['label']==r[0]),
            max_overshoot_cm=max(float(c['physical_support_overshoot']) for c in checks if c['label']==r[0])) for r in requests}
        report['status']='ORIGINAL_PUBLIC_ROOT_PROJECTION_MEASURED_CONTAINING_COMPARTMENT_SUPPORT_NOT_CAUSAL_ET_PROOF'
    except Exception as exc:
        report.update(status='FAILED_OR_CENSORED_NOT_PROMOTED',error=repr(exc));raise
    finally: save()
    print(report['status']);print(json.dumps(report['projection_summary'],indent=2))

if __name__=='__main__':main()
