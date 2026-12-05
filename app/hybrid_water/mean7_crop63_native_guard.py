"""Read-only crop/root finite boundary for explicitly selected crop63 inputs."""
from pathlib import Path
from mean7_crop63 import project_selection
from mean7_thermal62_native_guard import RESTORE_GATE,DAY_GATE
USE='use MOD_wofost,only:hybrid_apply_wofost\n'
IMPORTS=('use MOD_wofost,only:hybrid_apply_wofost,crop63_actual=>s_act,crop63_potential=>s_pot\n'
         'use plant_interface,only:crop63_rd=>rd,crop63_nodes=>noddrz,crop63_dvs=>dvs,crop63_tsum=>tsum\n'
         'use MOD_cropdevelopment,only:crop63_mass=>wroot_node,crop63_density=>wroot_node_top, &\n'
         '   crop63_cumulative=>cumdens_top,crop63_length=>lrv_node\n')


def gate(stage,indent):
 lines=['block','   integer::crop63_leaves']
 lines+=['   if(crop63_nodes<0.or.crop63_nodes>numnod) &',
         "      error stop 'Invalid mean7 crop63 root count "+stage+"'",
         '   if(.not.all(ieee_is_finite([crop63_rd,crop63_dvs,crop63_tsum, &',
         '      crop63_mass(1:numnod),crop63_density(1:numnod), &',
         '      crop63_cumulative(1:numnod+1),crop63_length(1:numnod)]))) &',
         "      error stop 'Nonfinite mean7 crop63 root state "+stage+"'"]
 for owner in ('crop63_actual','crop63_potential'):
  lines+=['   crop63_leaves='+owner+'%ilv',
          '   if(crop63_leaves<0.or.crop63_leaves>size('+owner+'%sla)) &',
          "      error stop 'Invalid mean7 crop63 leaf count "+stage+"'",
          '   if(.not.all(ieee_is_finite(['+owner+'%wrt,'+owner+'%wst,'+owner+'%wlv, &',
          '      '+owner+'%wso,'+owner+'%dwrt,'+owner+'%dwst,'+owner+'%dwlv, &',
          '      '+owner+'%laiexp,'+owner+'%lai,'+owner+'%sla(1:crop63_leaves), &',
          '      '+owner+'%lvage(1:crop63_leaves),'+owner+'%lv(1:crop63_leaves)]))) &',
          "      error stop 'Nonfinite mean7 crop63 WOFOST state "+stage+"'"]
 lines+=['end block']
 return ''.join(indent+line+'\n' for line in lines)


RESTORE=gate('before readiness','   ')
DAY='      if(flDayEnd)then\n'+gate('before day acceptance','         ')+'      end if\n'


def source(text):
 text=text.replace('\r\n','\n')
 if any(text.count(v)!=1 for v in (USE,RESTORE_GATE,DAY_GATE)) or IMPORTS in text or RESTORE in text or DAY in text:
  raise ValueError('Foreign crop63 original finite boundary preimage')
 return text.replace(USE,IMPORTS,1).replace(RESTORE_GATE,RESTORE_GATE+RESTORE,1).replace(DAY_GATE,DAY_GATE+DAY,1)


def parent(text):
 text=text.replace('\r\n','\n');actual=text
 if any(text.count(v)!=1 for v in (IMPORTS,RESTORE,DAY)):raise ValueError('Missing actual crop63 native finite boundary')
 text=text.replace(IMPORTS,USE,1).replace(RESTORE,'',1).replace(DAY,'',1)
 if source(text)!=actual:raise ValueError('Changed crop63 source beyond read-only state boundary')
 return text


def apply_build(output,project,patched):
 if project_selection(project) is None:return patched
 path=Path(output)/'swap.f90'
 if 'swap' not in patched:raise ValueError('Missing actual crop63 state owner')
 path.write_text(source(path.read_text(encoding='cp1252')),encoding='cp1252')
 return patched


def validate_sources(bundle,project):
 if project_selection(project) is not None:parent((Path(bundle)/'swap.f90').read_text(encoding='cp1252'))

# NEVER MERGE crop63 source ownership negative
