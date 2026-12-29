"""Current public writer atomic refusal and actual new-envelope owner controls."""
import argparse, csv, hashlib, json, os, re, shutil, struct, subprocess, sys, tarfile, time, zipfile, zlib
from pathlib import Path
from production_diagnostic_guards import ROOT, qualify as nested, windows_bundle

BASE = ROOT/'integration/dataqual15_hupsel'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def instrument(source):
    marker = "        call require(code==0,'source complete rotation checkpoint')\n"
    assert source.count(marker) == 1
    source = source.replace(marker, marker+'        if(t1==2d0)call probe_diagnostic_writer()\n')
    marker = '\ncontains\n'; assert source.count(marker) == 1
    procedure = '''
  subroutine probe_diagnostic_writer()
    use iso_fortran_env,only:int8
    use ieee_arithmetic,only:ieee_value,ieee_quiet_nan,ieee_positive_inf,ieee_negative_inf
    integer(int8),allocatable::before(:),after(:)
    real(real64)::saved_p,saved_g,bad(3)
    integer::n,n_after,u,io,j,field,probe_log
    saved_p=potato%last_pressure;saved_g=grass%last_pressure
    bad=[ieee_value(0d0,ieee_quiet_nan),ieee_value(0d0,ieee_positive_inf), &
         ieee_value(0d0,ieee_negative_inf)]
    inquire(file='checkpoint.bin',size=n,iostat=io)
    call require(io==0.and.n>0.and.n<=16777216,'writer probe original size')
    allocate(before(n),after(n))
    open(newunit=u,file='checkpoint.bin',access='stream',form='unformatted',status='old',action='read')
    read(u,iostat=io)before;close(u);call require(io==0,'writer probe original read')
    open(newunit=probe_log,file='writer_probe.dat',status='new',action='write')
    do field=1,2
      do j=1,3
        potato%last_pressure=saved_p;grass%last_pressure=saved_g
        if(field==1)potato%last_pressure=bad(j)
        if(field==2)grass%last_pressure=bad(j)
        call write_hupsel_rotation_restart('checkpoint.bin',column_id,template,p%parameter_set_id,p,water,solute, &
          hupsel_germination,potato,grass,scheduled_irrigation,code)
        call require(code==1,'nonfinite writer must refuse normally')
        inquire(file='checkpoint.bin',size=n_after,iostat=io)
        call require(io==0.and.n_after==n,'failed writer changed target size')
        open(newunit=u,file='checkpoint.bin',access='stream',form='unformatted',status='old',action='read')
        read(u,iostat=io)after;close(u)
        call require(io==0.and.all(before==after),'failed writer changed target bytes')
        write(probe_log,'(3(i0,1x))')field,j,code
      end do
    end do
    close(probe_log);potato%last_pressure=saved_p;grass%last_pressure=saved_g;code=0
  end subroutine
'''
    return source.replace(marker,marker+procedure,1)


def check_modular_writer_inputs(bundle, record, objects):
    """Bind the clean POSIX rotation build before replacing only its last object."""
    assert record['status'] == 'BUILT' and record['build_mode'] == 'clean-source'
    assert record['reuse_candidate'] is None
    sources = record['source_sha256']
    assert len(sources) == len(objects) == record['provider_count'] == 232
    names = []
    for i, (name, pin) in enumerate(sources.items()):
        path = Path(name)
        if path == bundle/'legacy_swp_original.f90':
            names.append(path.name)
        else:
            names.append(path.relative_to(ROOT).as_posix())
        assert Path(objects[i]) == bundle/f'{i}.o'
        assert sha(path) == pin, name
    # Ordered repository paths plus the generated reader basename, one LF each.
    assert names[-1] == 'app/solute_project/main.f90'
    assert hashlib.sha256(('\n'.join(names)+'\n').encode()).hexdigest() == (
        'c29da562d86261f3ca4aa7c885169a944d32b7865f245a38dbd834e15a38aa0b')
    assert sha(bundle/'swap5_hupsel_germination') == record['executable_sha256']


def writer_build(bundle, out, compiler, windows=False):
    out.mkdir(); r = json.loads((bundle/'BUILD.json').read_text())
    record = r['baseline'] if windows else r
    compiler = compiler.resolve()
    assert subprocess.check_output([str(compiler),'--version'],text=True).splitlines()[0] == record['compiler']
    if windows:
        objects = list(r['linked_objects_sha256']); pins = r['linked_objects_sha256']
        assert sha(bundle/'hupsel_rotation_restart.f90') == r['source_sha256']
        assert hashlib.sha256((ROOT/'app/solute_project/hupsel_rotation_restart.f90').read_bytes().replace(b'\r\n',b'\n')).hexdigest() == r['source_sha256']
    else: objects = list(record['object_sha256']); pins = record['object_sha256']
    if not windows and (ROOT/'src/runtime/mod_macropore_runtime_policy.f90').is_file():
        check_modular_writer_inputs(bundle, record, objects)
    else:
        assert len(objects) == 236
    assert all(sha(Path(p)) == digest for p,digest in pins.items())
    provider = record['publication_provider']
    for key in ('source','object'): assert sha(Path(provider[key])) == provider[key+'_sha256']
    assert sha(Path(record['ttutil_archive'])) == record['archive_sha256']
    for p in bundle.glob('*.mod'): shutil.copyfile(p,out/p.name)
    source = out/'main_writer_probe.f90'; source.write_text(instrument((ROOT/'app/solute_project/main.f90').read_text()),encoding='utf-8',newline='\n')
    flags = [p for p in record['flags'] if not p.startswith(('-I','-J'))]+['-I'+str(out),'-J'+str(out)]
    events = []
    def run(cmd):
        start=time.monotonic();p=subprocess.run(list(map(str,cmd)),cwd=out,capture_output=True,timeout=300)
        i=len(events);(out/f'{i}.stdout').write_bytes(p.stdout);(out/f'{i}.stderr').write_bytes(p.stderr)
        events.append(dict(command=list(map(str,cmd)),returncode=p.returncode,seconds=time.monotonic()-start))
        (out/'EVENTS.json').write_text(json.dumps(events,indent=2)+'\n');assert p.returncode==0,p.stderr
    obj=out/'writer_probe.o';run([compiler,*flags,'-c',source,'-o',obj]);objects[-1]=str(obj)
    exe=out/('writer-probe.exe' if os.name=='nt' else 'writer-probe')
    args=['-fopenmp']+(['-Wl,--stack,16777216'] if os.name=='nt' else [])+objects+[provider['object'],record['ttutil_archive'],'-o',str(exe)]
    response=out/'link.args';response.write_text('\n'.join('"'+p.replace('\\','/')+'"' for p in args)+'\n')
    run([compiler,'@'+str(response)])
    (out/'BUILD.json').write_text(json.dumps(dict(executable_sha256=sha(exe),instrumented_main_sha256=sha(source),
        parent_build_sha256=sha(bundle/'BUILD.json'),current_app_source_sha256=hashlib.sha256((ROOT/'app/solute_project/hupsel_rotation_restart.f90').read_bytes().replace(b'\r\n',b'\n')).hexdigest(),events=events),indent=2)+'\n')
    return exe


def measure(exe, probe, inputs, out):
    out.mkdir(); events=[]; env=os.environ.copy();env.pop('SWAP5_DIAG_PREDECESSOR',None)
    def run(name,end,seed=None,program=exe):
        case=out/name;case.mkdir()
        for p in inputs.iterdir():
            if p.suffix.lower() in ('.swp','.crp','.dra','.met','.nml'):shutil.copyfile(p,case/p.name)
        ends=[float(v) for v in re.search(r'^ends_day=(.*)$',(case/'input.nml').read_text(),re.M)[1].split(',')if v.strip()]
        stop=next(i+1 for i,v in enumerate(ends)if v==end)
        cmd=[str(program),'input.nml',str(seed)if seed else '-',str(stop),'swap.swp','maize.crp']
        start=time.monotonic();p=subprocess.run(cmd,cwd=case,env=env,capture_output=True,timeout=120)
        (case/'stdout').write_bytes(p.stdout);(case/'stderr').write_bytes(p.stderr)
        events.append(dict(command=cmd,returncode=p.returncode,seconds=time.monotonic()-start));assert p.returncode==0,p.stdout+p.stderr
        raw=(case/'checkpoint.bin').read_bytes();assert raw[:8]==b'S5HR0004'
        return case
    first=run('day1',1);whole=run('continuous2',2);restart=run('restart2',2,first/'checkpoint.bin');attempt=run('writer2',2,program=probe)
    assert (whole/'checkpoint.bin').read_bytes()==(restart/'checkpoint.bin').read_bytes()==(attempt/'checkpoint.bin').read_bytes()
    assert (whole/'budget.csv').read_bytes()==(attempt/'budget.csv').read_bytes()
    assert (whole/'crop.csv').read_bytes()==(attempt/'crop.csv').read_bytes()
    expected=['1 1 1','1 2 1','1 3 1','2 1 1','2 2 1','2 3 1']
    assert [' '.join(line.split())for line in (attempt/'writer_probe.dat').read_text().splitlines()]==expected
    assert not list(attempt.glob('checkpoint.bin.*'))
    result=dict(status='CURRENT_S5HR4_TWO_DAY_OWN_RESTART_AND_SIX_PUBLIC_WRITER_REFUSALS_PASS',
                executable_sha256=sha(exe),probe_executable_sha256=sha(probe),checkpoint_sha256=sha(whole/'checkpoint.bin'),
                finite_writer_refusals=6,each_failed_write_preserves_prior_target_bytes=True,strict_restart_exact=True,events=events)
    (out/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');return whole


def mature_case(bundle,out,windows):
    if windows:
        case=bundle.parent/'measurement/uninterrupted525'
        assert (case/'checkpoint.bin').is_file();return case
    # This is a nonadvancing input-bound prior-build codec control, never a
    # substitute for the separate own-build day1-to2 continuation above.
    manifest=json.loads((BASE/'DEFAULT_DIAGNOSTIC_POSIX_20261104.json').read_text())
    archive=BASE/'DEFAULT_DIAGNOSTIC_POSIX_20261104.zip';assert sha(archive)==manifest['artifact_zip_sha256']
    current=json.loads((bundle/'BUILD.json').read_text())
    opt=next(p[1:] for p in current['flags']if p in ('-O0','-O2'))
    prefix='measurement-'+opt+'/uninterrupted525/'
    case=out/'prior-default-525';case.mkdir()
    with zipfile.ZipFile(archive)as z:
        old=json.loads(z.read('build-'+opt+'/BUILD.json'))
        assert old['compiler']==current['compiler']
        clean=lambda flags:[p for p in flags if not p.startswith(('-I','-J'))]
        assert clean(old['flags'])==clean(current['flags'])
        for name,digest in old['source_sha256'].items():
            relative=next((area+'/'+name.split('/'+area+'/',1)[1]for area in ('src','app')if '/'+area+'/'in name),None)
            if relative:
                assert hashlib.sha256((ROOT/relative).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==digest,relative
        for name in z.namelist():
            if name.startswith(prefix)and not name.endswith('/'):
                leaf=name[len(prefix):];assert '/'not in leaf and leaf not in ('.','..')
                (case/leaf).write_bytes(z.read(name))
    (case/'COMPATIBILITY_SCOPE.json').write_text(json.dumps(dict(
        scope='NONADVANCING_INPUT_BOUND_SAME_PLATFORM_PRIOR_BUILD_CODEC_CONTROLS_NOT_OWN_TRAJECTORY',
        actual_artifact_zip_sha256=sha(archive),compiler=current['compiler'],numerical_policy='unchanged default'))+'\n')
    return case


def app_refusals(exe,case,out):
    out.mkdir();original=(case/'checkpoint.bin').read_bytes();events=[]
    assert original[:8]==b'S5HR0004'
    mutations=['legacy3','missing','extra','crc','changed_input']+[
        f'{field}_{kind}'for field in (0,1)for kind in ('nan','posinf','neginf')]
    env=os.environ.copy();env.pop('SWAP5_DIAG_PREDECESSOR',None)
    ends=[float(v)for v in re.search(r'^ends_day=(.*)$',(case/'input.nml').read_text(),re.M)[1].split(',')if v.strip()]
    stop=next(i+1 for i,v in enumerate(ends)if v==2)
    for kind in mutations:
        folder=out/kind;folder.mkdir()
        for p in case.iterdir():
            if p.suffix.lower()in('.swp','.crp','.met','.dra','.nml'):shutil.copyfile(p,folder/p.name)
        data=bytearray(original)
        if kind=='legacy3':data[:8]=b'S5HR0003'
        elif kind=='missing':del data[-20:-4]
        elif kind=='extra':data[-4:-4]=b'unsupported'
        elif kind=='crc':data[-20]^=1
        elif kind=='changed_input':
            p=folder/'grass.crp';p.write_bytes(p.read_bytes()+b'\n')
        else:
            field,value=kind.split('_');value={'nan':float('nan'),'posinf':float('inf'),'neginf':-float('inf')}[value]
            struct.pack_into('=d',data,len(data)-20+8*int(field),value)
        if kind!='crc':struct.pack_into('=I',data,len(data)-4,zlib.crc32(data[:-4]))
        seed=folder/'input.bin';seed.write_bytes(data)
        command=[str(exe),'input.nml',str(seed),str(stop),'swap.swp','maize.crp']
        r=subprocess.run(command,cwd=folder,env=env,capture_output=True,timeout=30)
        (folder/'stdout').write_bytes(r.stdout);(folder/'stderr').write_bytes(r.stderr)
        assert r.returncode==1 and b'source rotation envelope rejected before publication'in r.stdout,kind
        assert not any((folder/n).exists()for n in ('budget.csv','crop.csv','checkpoint.bin'))
        events.append(dict(case=kind,returncode=r.returncode,command=command))
    (out/'RESULT.json').write_text(json.dumps(dict(status='CURRENT_APP_LEGACY_SOURCE_CRC_AND_SIX_NONFINITE_REFUSALS_PASS',events=events),indent=2)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('bundle','compiler','inputs','output'):p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();bundle=a.bundle.resolve();out=a.output.resolve();out.mkdir(exist_ok=True)
    probe_dir=out/'writer-build'
    if (probe_dir/'BUILD.json').is_file():
        old=json.loads((probe_dir/'BUILD.json').read_text());probe=probe_dir/('writer-probe.exe'if os.name=='nt'else'writer-probe')
        assert sha(probe)==old['executable_sha256']
        assert old['instrumented_main_sha256']==hashlib.sha256(instrument((ROOT/'app/solute_project/main.f90').read_text()).encode()).hexdigest()
        assert old['current_app_source_sha256']==hashlib.sha256((ROOT/'app/solute_project/hupsel_rotation_restart.f90').read_bytes().replace(b'\r\n',b'\n')).hexdigest()
    else:probe=writer_build(bundle,probe_dir,a.compiler,windows=os.name=='nt')
    qualified=out/'ordinary-bundle'if os.name=='nt'else bundle
    if os.name=='nt'and not qualified.exists():qualified=windows_bundle(bundle,qualified)
    exe=qualified/('swap5_hupsel_germination.exe'if os.name=='nt'else'swap5_hupsel_germination')
    if (out/'publication/RESULT.json').is_file():
        old=json.loads((out/'publication/RESULT.json').read_text())
        assert old['executable_sha256']==sha(exe)and old['probe_executable_sha256']==sha(probe)
        assert old['status']=='CURRENT_S5HR4_TWO_DAY_OWN_RESTART_AND_SIX_PUBLIC_WRITER_REFUSALS_PASS'
    else:measure(exe,probe,a.inputs.resolve(),out/'publication')
    app_refusals(exe,out/'publication/continuous2',out/'app-refusals')
    case=mature_case(bundle,out,os.name=='nt')
    nested(qualified,case,case/'checkpoint.bin',out/'nested-mature')
    print('CURRENT_PRODUCTION_ENVELOPE_PUBLICATION_WRITER_AND_37_OWNER_CONTROLS_PASS')
