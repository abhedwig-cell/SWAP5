"""Read-only actual local-equation/material exports; original body inverse exact."""
from pathlib import Path
import re
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from tests.nomacro_science07.head_observer import instrument

MATERIAL='''subroutine science55_material()
 use MOD_SoilTemperature,only:tsoil
 use MOD_MvG,only:swsophy,sw_use_elas,iHWCKmodel
 use MOD_grid,only:layer
 use variables,only:indeks
 integer::node,unit
 open(newunit=unit,file='science55-material.txt',status='unknown',position='append',action='write')
 write(unit,'(a,1x,*(g0,1x))')'MATERIAL_STAGE',t1900,dt,NN,swsophy,sw_use_elas,swkmean,size(cofgen,1)
 do node=1,NN
  write(unit,'(a,1x,i0,1x,i0,1x,i0,1x,*(es26.17e3,1x))')'MATERIAL_NODE',node,layer(node),iHWCKmodel(layer(node)), &
   dble(indeks(node)),tsoil(node),k(node),rfcp(node),cofgen(:,node)
 enddo
 close(unit)
end subroutine science55_material
'''


def render(source):
    observed=instrument(source)
    assert observed.count('         call science07_measure()\n')==1
    observed=observed.replace('         call science07_measure()\n',
        '         call science07_measure()\n         call science55_material()\n',1)
    target='! SCIENCE07 OBSERVER END\nsubroutine vector_F(iTask, hgrad)'
    assert observed.count(target)==1
    observed=observed.replace(target,MATERIAL+target,1)
    inverse=re.sub(r'! SCIENCE07 OBSERVER BEGIN\n.*?! SCIENCE07 OBSERVER END\n','',observed,flags=re.S)
    assert inverse==source
    return observed
