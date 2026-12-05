"""Independent original-prefix lookup A read, including literal SDK excerpt identity."""
from pathlib import Path
import hashlib,json,re,subprocess
from mean7_table60_module import SOURCE_LF
from mean7_table60_archive_science import numeric
H=lambda b:hashlib.sha256(b).hexdigest()


def observe(read,source,optimization):
 originals={name:read.get('original-provider/build/swap-selected/'+name) for name in SOURCE_LF}
 assert all(H(raw.replace(b'\r\n',b'\n'))==SOURCE_LF[name] for name,raw in originals.items())
 grid=re.search(br'(?ims)^module MOD_grid\r?\n.*?^end module MOD_grid\r?\n',originals['variables.f90'])
 function=re.search(br'(?ims)^[ \t]*function hcomean\(.*?^[ \t]*end function hcomean\r?\n',originals['functions.f90'])
 assert grid and function
 selected={'arrays.f90':originals['arrays.f90'],'grid.f90':grid.group(),
           'MOD_Kavg_Szym.f90':originals['MOD_Kavg_Szym.f90'],'hcomean.f90':function.group()}
 pins={name:H(raw.replace(b'\r\n',b'\n')) for name,raw in selected.items()}
 repository=Path(__file__).resolve().parents[2]
 driver_path='tests/nomacro_drainage/mean7_table60_driver.f90'
 old_driver=subprocess.check_output(['git','cat-file','blob',source+':'+driver_path],cwd=repository)
 current_driver=subprocess.check_output(['git','cat-file','blob','HEAD:'+driver_path],cwd=repository)
 assert read.get('numeric-A-build/driver.f90')==old_driver==current_driver
 prep=json.loads(read.get('original-provider/PREPARED.json'));raw=read.get('numeric-A/RESULT.json');report=json.loads(raw)
 assert report['optimization']==optimization and report['compiler']['sha256']==prep['toolchain']['gfortran']['sha256']
 q=numeric(read,'numeric-A','numeric-A-build',source,pins)
 q.update(original_numeric_result_sha256=H(raw),actual_literal_SDK_excerpt_LF_sha256=pins,
          original_numeric_compiler_sha256=report['compiler']['sha256'],original_objects_not_rewritten=True,
          original_and_current_Git_driver_bytes_sha256=H(old_driver),
          full_source_and_literal_excerpts_exact=True)
 return q
