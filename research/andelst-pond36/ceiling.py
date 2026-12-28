"""Private 4.3.1 counterfactual. Change only the main domain inflow ceiling on one day."""
from pathlib import Path
import shutil, subprocess as sp, sys, json, hashlib, time

root=Path(sys.argv[1]).resolve()
n=int(sys.argv[2])
if n not in (104,301,410,438):
    raise ValueError('Unplanned day')
work=root/f'cap{n}'
work.mkdir()
b=Path('../b34/O2/build').resolve()
obj=b/'swap-obj'
src=b/'swap-selected/macrorate.f90'
original=src.read_bytes()
key=b'WaSrMpDmMax = VlMpUndrGwL'
if original.count(key)!=1:
    raise ValueError('Historical assignment')
edited=original.replace(key,b'then\r\n'+
    f'               if (id /= 1 .or. t1900-35795d0 < {n-1}d0 .or. t1900-35795d0 >= {n}d0) WaSrMpDmMax = VlMpUndrGwL\r\n            end if'.encode())
(work/src.name).write_bytes(edited)
flags=['gfortran','-O2','-cpp','-Dlinux','-finit-local-zero','-ffree-line-length-none','-fallow-argument-mismatch','-I',str(obj),'-I',str(b/'ttutil-obj')]
sp.run([*flags,'-c',src.name,'-o','macrorate.o'],cwd=work,check=True)
exe=work/'observe'
sp.run(['gfortran','-o',str(exe),str(root/'event0/obs.o'),'macrorate.o',
        *[str(p) for p in sorted(obj.glob('*.o')) if p.name not in ('swap.o','macrorate.o')],
        str(b/'ttutil-obj/libttutil.a')],cwd=work,check=True)
p=work/'obs_water'
shutil.copytree(Path('../b33/buildO2/macro-release06-O2/build006/input/water-view'),p)
start=time.monotonic()
with (p/'console.txt').open('wb') as out:
    run=sp.run([str(exe),'./swap.swp'],cwd=p,stdout=out,stderr=sp.STDOUT,timeout=1000)
seconds=time.monotonic()-start
if run.returncode!=100 or not (p/'swap.ok').exists() or ((p/'swap.err').exists() and (p/'swap.err').read_bytes().strip()):
    raise ValueError('Run failed')
lines=(p/'daily34.txt').read_bytes().splitlines()
base=(root/'event0/obs_water/daily34.txt').read_bytes().splitlines()
if len(lines)!=482 or len(base)!=482 or lines[:n]!=base[:n]:
    raise ValueError('Prior trajectory changed')
sha=lambda raw:hashlib.sha256(raw).hexdigest()
info=dict(day=n,returncode=run.returncode,seconds=seconds,source=sha(original),modified=sha(edited),
          unchanged_prior_rows=n,initial=sha(lines[n-1]),original_end=sha(base[n]),modified_end=sha(lines[n]))
(work/'receipt.json').write_text(json.dumps(info,indent=2)+'\n')
print(n,float(base[n].split()[2]),float(lines[n].split()[2]))
