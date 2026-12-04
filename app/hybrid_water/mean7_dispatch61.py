"""Choose one explicit mean7 owner; preserve the admitted water60 owner."""
import mean7_table60_native as water
import mean7_constituents61_native as constituent


def owner(project):return constituent if constituent.enabled(project) else water
def enabled(project):return owner(project).enabled(project)
def magic(project):
 m=owner(project);return m.magic_for(project) if m is constituent else m.MAGIC
def metadata(project):return owner(project).metadata(project)
def apply_build(output,reference,project,patched):return owner(project).apply_build(output,reference,project,patched)
def validate_candidate(raw,receipt,project):return owner(project).validate_candidate(raw,receipt,project)
def validate_bundle(bundle,reference,project,identity):
 m=owner(project);foreign='mean7_table60' if m is constituent else 'mean7_constituents61'
 if identity.get(foreign) is not None:raise ValueError('Multiple or foreign mean7 parameter owners')
 return m.validate_bundle(bundle,reference,project,identity)
