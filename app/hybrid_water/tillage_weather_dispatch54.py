"""Choose current tillage root ownership without evaluating old53 on a foreign context."""
def owner(project):
 import tillage_weather54,tillage_weather53
 if tillage_weather54.enabled(project):return tillage_weather54
 if tillage_weather53.enabled(project):return tillage_weather53
 return None

def apply_build(output,project,patched):
 selected=owner(project)
 return patched if selected is None else selected.apply_build(output,project,patched)

def metadata(project,version):
 assert version in (53,54)
 selected=owner(project)
 return selected.metadata(project) if selected is not None and selected.__name__=='tillage_weather'+str(version) else None
