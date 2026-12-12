"""Explicit archived member locations; original SOURCE/BUILD identities stay literal."""
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource

DATA='39657e62f545596e4760b34be9853acc005c437b'
STEMS={
 1:'SWKMEAN61_ORIGINAL_INPUTS_SOURCE_REFUSALS_NATIVE_INVERSES_AND_FRONTEND_RAW_V1',
 2:'SWKMEAN61_FIRST_ORIGINAL_CDE_PILOT_NATIVE_PARAMETER_WITNESS_AND_STOCK_GAP_RAW_V2',
 3:'SWKMEAN61_READ_ONLY_CDE_STOCK_GUARD_EXPLICIT_NATIVE_BRIDGE_AND_PUBLIC_RAW_V3',
 4:'SWKMEAN61_WINDOWS_CONSERVATIVE_PRIMARY_AND_REACTIVE_STOCK_INVERSE_FAILURE_RAW_V4',
 5:'SWKMEAN61_REAL_SORPTION_A_CORRECTED_CDE_NATIVE_PUBLIC_AND_ORIGINAL_AGE_INPUT_FAILURE_RAW_V5',
 6:'SWKMEAN61_CORRECTED_CDE_O2_AGE_MOMENT_REFUSAL_AND_NUMERIC_PROTOTYPE_RAW_V6',
 7:'SWKMEAN61_FIRST_COMPENSATED_AGE_NATIVE_PUBLIC_CACHE_AND_HOST_INTERFACE_FAILURES_RAW_V7',
 8:'SWKMEAN61_WINDOWS_COMPLETE_SIX_CONSTITUENTS_NATIVE_PUBLIC_CACHE_AND_FRONTEND_RAW_V8'}


class Windows:
    def __init__(self,repository,stack):
        self.proof=GitArchiveSource(repository,DATA);self.stack=stack;self.archives={};self.mapping={}
        def add(logical,v,actual):self.mapping[logical]=(v,actual)
        add('evidence/mean7-constituents61-inputs-v2',5,'actual-inputs-v2')
        add('m61w0c0v1/bundle',2,'original-Windows-O0-build/bundle')
        add('m61w0g1/bundle',3,'actual-guard-build/bundle')
        add('m61w0restv1',4,'original-Windows-O0-builds')
        add('m61w2v1',4,'original-Windows-O2-builds')
        add('m61rw0v1',5,'actual-builds/m61rw0v1')
        add('m61rw2v1',6,'actual-builds/m61rw2v1')
        for name in ('m61rl0v1','m61ag2v1'):add(name,7,'actual-builds-or-source/'+name)
        for name in ('m61ag0restv1','m61ag2restv1'):add(name,8,'actual-builds-or-probes/'+name)
        base='evidence/mean61-Windows-O0/'
        for leaf in ('conservative-ordinary-v1','conservative-native-witness-v1','conservative-native-stock-gap-v2'):
            add(base+leaf,2,'original-Windows-O0-pilot-and-native-observations/'+leaf)
        for leaf in ('conservative-stock-readonly-build-v1','conservative-stock-bridge-v1','conservative-native-guard-controls-v1','conservative-bridge-public-v1'):
            add(base+leaf,3,'actual-B/'+leaf)
        add(base+'conservative-complete-public-B-v1',8,'actual-first-conservative-complete-public-B')
        add(base+'remaining-v1',4,'original-Windows-O0-stopped-matrix')
        for leaf in ('reactive-ordinary-corrected-v1','reactive-corrected-native-v1','reactive-corrected-stock-v1','reactive-corrected-public-v1','reactive-corrected-witness-v1','reactive-coherent-CML-public-refusal-v1'):
            add(base+leaf,5,'actual-corrected-O0-B-C/'+leaf)
        add(base+'reactive-log81-corrected-v1',7,'actual-corrected-CDE-O0-log81')
        base2='evidence/mean61-Windows-O2/'
        for leaf in ('conservative-cde-ordinary-profile','conservative-cde-log81-profile'):
            add(base2+leaf,4,'original-Windows-O2-stopped-matrix/'+leaf)
        for name in ('ordinary','log81'):
            leaf='reactive-cde-'+name+'-corrected-profile-v1'
            add(base2+leaf,6,'actual-Windows-O2/'+leaf)
        for leaf in ('age-ordinary-compensated-v1','age-ordinary-compensated-v2','age-ordinary-compensated-v3','age-compensated-native-v1','age-compensated-public-v1','age-compensated-witness-v1','age-compensated-cache-controls-v1'):
            add(base2+leaf,7,'actual-first-compensated-AGE/'+leaf)
        for opt in ('O0','O2'):
            for leaf in ('remaining-B-v1','remaining-AGE-primary-v1','remaining-AGE-B-v1'):
                add('evidence/mean61-Windows-'+opt+'/'+leaf,8,'actual-Windows-'+opt+'/'+leaf)
        self.names=None

    def archive(self,v):
        if v not in self.archives:self.archives[v]=Archive(self.proof,STEMS[v],self.stack)
        return self.archives[v]

    def get(self,name):
        matches=[prefix for prefix in self.mapping if name==prefix or name.startswith(prefix+'/')]
        assert matches,('Unmapped original retained member',name)
        key=max(matches,key=len);v,actual=self.mapping[key]
        return self.archive(v).get(actual+name[len(key):])

    def profile_members(self,prefix):
        matches=[p for p in self.mapping if prefix==p or prefix.startswith(p+'/')]
        assert matches;key=max(matches,key=len);v,actual=self.mapping[key]
        root=actual+prefix[len(key):]
        return [prefix+name[len(root):] for name in self.archive(v).names if name.startswith(root+'/')]


def ubuntu(repository,opt,stack):
    assert opt in ('O0','O2')
    return Archive(GitArchiveSource(repository,DATA),'SWKMEAN61_UBUNTU_'+opt+'_ORIGINAL_ARTIFACT_V1',stack)
