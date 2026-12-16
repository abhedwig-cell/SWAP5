"""Independent four-host observation from immutable Git archives only."""
import json,subprocess
from mean7_constituents61_archive_science import H,positive,table
from mean7_constituents61_interface_science import refusals,stock,witness,public,first_adoption

CASES=['conservative-cde-ordinary','conservative-cde-log81','reactive-cde-ordinary','reactive-cde-log81','age-ordinary','age-log81']
PRODUCERS={
 'old':'0bc5da3a9218468fd4c43afba7de691e0b7966be',
 'matrix':'dd81ab2b4080da685911e15abd20bd3fc75da0c4',
 'sorp0':'f915afd902985f816615e939611673b4872cc233',
 'sorplog0':'d824eb4cc539adebe108031d6382b1ad5ab46b65',
 'sorp2':'ff03453173b120550bf713ff30056b465ac640fa',
 'age2':'b096906b0ebb5e837af2d9c82f6b46138953428b',
 'latest':'70ee2fbc4118734c701b1e3c3979fccede2fd546',
 'linux':'4df08e09c08554c8797963f8d8e6cbbad2510626'}


def locations(host,opt,i):
    name=CASES[i]
    if host=='Ubuntu':
        return 'builds/'+name+'/bundle','qualification/'+name+'-profile',{
            key:'qualification/'+name+'-'+key for key in ('native','stock','cache','public','witness')},'inputs/'+name,'linux'
    assert host=='Windows'
    if opt=='O0':
        build=['m61w0c0v1/bundle','m61w0restv1/conservative-cde-log81/bundle','m61rw0v1/bundle','m61rl0v1/bundle',
               'm61ag0restv1/age-ordinary/bundle','m61ag0restv1/age-log81/bundle'][i]
        leaf=['conservative-ordinary-v1','remaining-v1/conservative-cde-log81-profile','reactive-ordinary-corrected-v1',
              'reactive-log81-corrected-v1','remaining-AGE-primary-v1/age-ordinary-profile','remaining-AGE-primary-v1/age-log81-profile'][i]
        producer=['old','matrix','sorp0','sorplog0','latest','latest'][i]
    else:
        assert opt=='O2'
        build='m61w2v1/'+name+'/bundle' if i<2 else 'm61rw2v1/'+name+'/bundle' if i<4 else 'm61ag2v1/bundle' if i==4 else 'm61ag2restv1/'+name+'/bundle'
        leaf=name+'-profile' if i<2 else name+'-corrected-profile-v1' if i<4 else 'age-ordinary-compensated-v3' if i==4 else 'remaining-AGE-primary-v1/age-log81-profile'
        producer=['matrix','matrix','sorp2','sorp2','age2','latest'][i]
    base='evidence/mean61-Windows-'+opt+'/'
    if opt=='O0' and i==2:prefixes={k:base+'reactive-corrected-'+k+'-v1' for k in ('native','stock','cache','public','witness')}
    elif opt=='O2' and i==4:prefixes={k:base+'age-compensated-'+('cache-controls' if k=='cache' else k)+'-v1' for k in ('native','stock','cache','public','witness')}
    else:prefixes={k:base+('remaining-AGE-B-v1/' if i>=4 else 'remaining-B-v1/')+name+'-'+k for k in ('native','stock','cache','public','witness')}
    return build,base+leaf,prefixes,'evidence/mean7-constituents61-inputs-v2/'+name,producer


def observe(a,host,opt,work,repository):
    assert host in ('Windows','Ubuntu') and opt in ('O0','O2');work.mkdir();contexts=[]
    for i,name in enumerate(CASES):
        build,profile,b,input_prefix,producer=locations(host,opt,i)
        if host=='Windows':a.names=a.profile_members(profile)
        value=positive(a,profile,build,a,input_prefix,work/str(i),suffix='.exe' if host=='Windows' else '')
        assert value['actual_model_producer']==PRODUCERS[producer]
        meta=json.loads(a.get(build+'/BUILD.json'));parameters=None
        inputs={n:a.get(input_prefix+'/'+n) for n in meta['inputs']};parameters=table(inputs['Kavg_Szymkiewicz_0001_0034.unf'])
        if host=='Windows' and opt=='O0' and i==0:
            source=subprocess.check_output(['git','cat-file','blob',PRODUCERS['latest']+':app/hybrid_water/daily_coupling.py'],cwd=repository)
            value['interfaces']=first_adoption(a,'evidence/mean61-Windows-O0',build,'m61w0g1/bundle',parameters,inputs,source)
        else:
            origin=a.get(profile+'/trajectory/accepted-column-1-day-2.zip')
            interfaces=dict(native=refusals(a,b['native'],build,origin),witness=witness(a,b['witness'],build,parameters))
            if i>=4:interfaces['cache']=refusals(a,b['cache'],build,origin,cache=True)
            else:interfaces['stock']=stock(a,b['stock'],build,origin)
            pub=json.loads(a.get(b['public']+'/RESULT.json'))
            source=subprocess.check_output(['git','cat-file','blob',pub['actual_observer']+':app/hybrid_water/daily_coupling.py'],cwd=repository)
            interfaces['public']=public(a,b['public'],build,profile,meta,parameters,inputs,source)
            value['interfaces']=interfaces
        contexts.append(dict(name=name,**value));print('INDEPENDENT_RETAINED_CONSTITUENT61_CONTEXT_PASS',host,opt,name,flush=True)
    return dict(status='SIX_ORIGINAL_CONSTITUENT61_GIT_ARCHIVED_NATIVE_LEDGER_COLD_AND_PUBLIC_CONTEXTS_INDEPENDENT_PASS',
                host=host,optimization=opt,contexts=contexts,primary_days=24,exact_full_native_cold_windows=6,
                compiled_footer_refusals=174,compiled_AGE_cache_refusals=50,public_early_refusals=224,
                genuine_footer_and_cache_controls=16,CDE_constitutive_zero_day_controls=12,
                public_endpoints=48,public_one_day_trials_separate=24,compiler_executions=0,model_executions=0,canonical_admission=False)
