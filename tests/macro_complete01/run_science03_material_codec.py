"""Bounded component codec checks using the existing owned-history fixtures.

This does not qualify a complete file/CRC/FMR/cold-process restart adapter.
The generated probe changes no existing fixture or original ownership check.
"""
import json
import sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_material_candidate import RAW as PREVIOUS

RAW=PREVIOUS.parent/'material-word-codec';RAW.mkdir(exist_ok=True)
HERE=Path(__file__).parent

CONTROL='''
  subroutine check_codec(source)
    type(macropore_continuation_state_t),intent(in)::source
    type(macropore_continuation_state_t)::decoded,unchanged,signed,legacy
    integer(int64),allocatable::words(:),again(:),bad_words(:)
    logical::valid
    integer::prefix,counter,slot
    call encode_macropore_material_words(source,words,valid)
    if(.not.valid)error stop 'codec encoding'
    call decode_macropore_material_words(words,decoded,valid)
    if(.not.valid.or..not.decoded%same_values(source))error stop 'codec exact roundtrip'
    call encode_macropore_material_words(decoded,again,valid)
    if(.not.valid.or.any(words/=again))error stop 'codec canonical reencoding'
    legacy=source;deallocate(legacy%material_history)
    call encode_macropore_material_words(legacy,again,valid)
    if(valid.or.allocated(again))error stop 'codec silently converts legacy scalar history'
    unchanged=decoded;counter=0
    do prefix=0,size(words)-1
      call decode_macropore_material_words(words(:prefix),decoded,valid)
      if(valid.or..not.decoded%same_values(unchanged))error stop 'codec truncated atomic refusal'
      counter=counter+1
    enddo
    signed=source;signed%theta_sorption_ref(1,1)=-0d0
    signed%material_history%patches%wet_birth_day=-0d0
    call encode_macropore_material_words(signed,bad_words,valid)
    if(.not.valid)error stop 'signed zero encode'
    call decode_macropore_material_words(bad_words,decoded,valid)
    if(.not.valid.or..not.decoded%same_values(signed))error stop 'signed zero payload changed'
    decoded=unchanged
    bad_words=[words,0_int64]
    call decode_macropore_material_words(bad_words,decoded,valid)
    if(valid.or..not.decoded%same_values(unchanged))error stop 'codec trailing-word refusal'
    do slot=1,10
      bad_words=words
      select case(slot)
      case(1);bad_words(1)=0
      case(2);bad_words(2)=2
      case(3);bad_words(3)=huge(0_int64)
      case(4);bad_words(4)=-1
      case(5);bad_words(5)=20001
      case(6);bad_words(6)=huge(0_int64)
      case(7);bad_words(7)=-1
      case(8);bad_words(8)=huge(0_int64)
      ! The first actual real field follows header7 and domain-bottom nd.
      case(9);bad_words(8+source%num_domains)=int(z'7FF0000000000001',int64)
      case(10);bad_words(8+source%num_domains)=int(z'7FF0000000000000',int64)
      end select
      call decode_macropore_material_words(bad_words,decoded,valid)
      if(valid.or..not.decoded%same_values(unchanged))error stop 'codec malformed atomic refusal'
      counter=counter+1
    enddo
    open(71,file='codec-fixture-'//achar(48+size(source%material_history%closed_epochs))//'.bin', &
      access='stream',form='unformatted',status='replace',action='write')
    write(71)words
    close(71)
    write(*,'(A,3I8)')'MATERIAL_WORD_CODEC_PASS ',size(words),counter,size(source%material_history%closed_epochs)
  end subroutine
'''

def child(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-material-codec';folder.mkdir(exist_ok=True)
    original=HERE/'science03_material_state_probe.f90';text=original.read_text()
    text=text.replace('program material_state_probe','program material_codec_probe')
    text=text.replace('  use mod_macropore_continuation_state','  use mod_macropore_material_codec\n  use mod_macropore_continuation_state',1)
    for label,name in [('history fixture','accepted'),('closed epochs','closed')]:
        anchor=f"  if(.not.{name}%ready())error stop '{label}'"
        assert text.count(anchor)==1;text=text.replace(anchor,anchor+f'\n  call check_codec({name})')
    text=text.replace('contains\n','contains\n'+CONTROL,1)
    probe=folder/'material_codec_probe.f90';probe.write_text(text)
    sources=[REPO/'src/runtime/mod_macropore_continuation_state.f90',
        REPO/'src/process/macropore/mod_macropore_material_reference.f90',
        REPO/'src/adapter/mod_macropore_material_codec.f90',probe]
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(folder),'-J'+str(folder)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    exe=folder/'codec.exe';build=command([COMPILER,*flags,*sources,'-o',exe],folder)
    (RAW/(opt+'-build.json')).write_text(json.dumps(dict(recipe=build,source_sha256={str(p):sha(p) for p in sources},
        fixture_source=str(original),fixture_source_sha256=sha(original),generated_probe=str(probe),
        executable=str(exe)),indent=2)+'\n')
    assert build['returncode']==0,build
    previous=json.loads((PREVIOUS.parent/'material-state-native'/(opt+'-result.json')).read_text())
    # Bind the original native geometry fixture already admitted by the
    # owned-state qualification, rather than invent a new geometry input.
    path=Path(previous['checkpoint']);assert sha(path)==previous['checkpoint_sha256']
    native=command([exe,path],folder)
    result=dict(native=native,executable=str(exe),executable_sha256=sha(exe),input=str(path),input_sha256=sha(path),
        fixtures={p.name:dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size) for p in folder.glob('codec-fixture-*.bin')},
        scope='Material component word codec only; no file integrity, FMR owner metadata or cold process restart yet.')
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    assert native['returncode']==0 and native['stdout'].count('MATERIAL_WORD_CODEC_PASS')==2,native
    print(native['stdout'],flush=True)

if __name__=='__main__':child(sys.argv[1])
