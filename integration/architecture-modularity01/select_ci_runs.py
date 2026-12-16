"""Cancel only unselected automatic PR campaigns at one exact owned head."""
import argparse
import json
from pathlib import Path
import subprocess
import urllib.request
import urllib.error

P = Path(__file__).resolve().parent
R = P.parents[1]
SELECTED = {'ARCH-MOD01 explicit hydraulic isolation', 'F-CI canonical qualification',
            'ARCH-MOD10 original crop root heat private state',
            'ARCH-MOD11 complete annual crop and heat seasons',
            'ARCH-MOD12 full active macro seasons',
            'ARCH-MOD13 normalized active macro seasons',
            'F-CI58P F-SI35 postimage reconciliation and preservation',
            'F-CI96 F-ROSS12 postimage preservation', 'Joint RC1 admission'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--head', required=True)
    p.add_argument('--name', required=True)
    p.add_argument('--aggregate-pr', type=int)
    p.add_argument('--owned-pr',type=int,choices=(2118,2119,2120,2121,2123,2124,2125,2126,2127,2128,2129,2130))
    p.add_argument('--event',choices=('pull_request','push'),default='pull_request')
    p.add_argument('--inherit-qualified-tree',action='store_true')
    p.add_argument('--inherit-season11',action='store_true',help='Reuse actual terminal seasonal actors only under literal declared execution closure')
    p.add_argument('--branch',choices=('codex/architecture-closure02','codex/architecture-candidate-receipt04','codex/architecture-public-interface05','codex/architecture-private-owner06','codex/architecture-public-boundaries07','codex/architecture-free-drainage09','codex/architecture-private-process10','codex/architecture-crop-heat-seasons11','codex/architecture-active-macro-seasons12','codex/architecture-normalized-macro-seasons13','codex/architecture-normalized-emission-preservation13'),default='codex/architecture-closure02')
    p.add_argument('--owned-open-pr',type=int)
    p.add_argument('--inherit-emission-native13',action='store_true')
    a = p.parse_args()
    assert len(a.head) == 40 and all(c in '0123456789abcdef' for c in a.head)
    assert a.name.replace('_', '').isalnum()
    cred = subprocess.check_output(['git', 'credential', 'fill'], cwd=R,
        input=b'protocol=https\nhost=github.com\n\n').decode()
    cred = dict(x.split('=', 1) for x in cred.splitlines() if '=' in x)
    headers = {'Authorization': 'Bearer ' + cred['password'], 'Accept': 'application/vnd.github+json',
               'X-GitHub-Api-Version': '2022-11-28'}

    def request(path, method='GET'):
        req = urllib.request.Request('https://api.github.com/repos/abhedwig-cell/SWAP5/' + path,
            headers=headers, method=method, data=b'' if method == 'POST' else None)
        with urllib.request.urlopen(req, timeout=30) as reply:
            raw = reply.read()
            return reply.status, json.loads(raw) if raw else None

    branch = a.branch
    if a.owned_open_pr is not None:
        if branch=='codex/architecture-normalized-emission-preservation13':
            assert a.owned_open_pr==2130 and a.head=='823b0d70a8db52b60b9f51632ada8730632c0762'
            assert subprocess.check_output(['git','rev-parse','refs/heads/'+branch],cwd=R).decode().strip()==a.head
        elif branch=='codex/architecture-normalized-macro-seasons13':
            assert subprocess.check_output(['git','rev-parse','refs/heads/'+branch],cwd=R).decode().strip()==a.head
            subprocess.run(['git','merge-base','--is-ancestor','294fa484ca21173b79f259289604343f13840763',a.head],cwd=R,check=True)
        elif branch=='codex/architecture-active-macro-seasons12':
            assert subprocess.check_output(['git','rev-parse','refs/heads/'+branch],cwd=R).decode().strip()==a.head
            subprocess.run(['git','merge-base','--is-ancestor','beac63c43d9eb4399a36611af2f9ab453190562c',a.head],cwd=R,check=True)
        elif branch=='codex/architecture-crop-heat-seasons11':
            assert subprocess.check_output(['git','rev-parse','refs/heads/'+branch],cwd=R).decode().strip()==a.head
            subprocess.run(['git','merge-base','--is-ancestor','1c3badbffccf662873522a744f0a3b58d6bc7416',a.head],cwd=R,check=True)
        elif branch=='codex/architecture-private-process10':
            assert subprocess.check_output(['git','rev-parse','refs/heads/'+branch],cwd=R).decode().strip()==a.head
            subprocess.run(['git','merge-base','--is-ancestor','afec0682814f98765be2829ad913b74d9bab4b30',a.head],cwd=R,check=True)
        elif branch in ('codex/architecture-private-owner06','codex/architecture-public-boundaries07','codex/architecture-free-drainage09'):
            assert subprocess.check_output(['git','rev-parse','refs/heads/'+branch],cwd=R).decode().strip()==a.head
            subprocess.run(['git','merge-base','--is-ancestor',('edb590270a9c8d87c6a7f3b6066d195a1efbcd0c' if branch=='codex/architecture-free-drainage09' else 'cd5544b51e4b03c7ac0023f90d066f8d79c259e2' if branch=='codex/architecture-public-boundaries07' else 'b29085df7edbdee01d220478856029b28379fbe5'),a.head],cwd=R,check=True)
        else:
            assert branch=={2120:'codex/architecture-candidate-receipt04',2121:'codex/architecture-public-interface05'}[a.owned_open_pr]
        assert a.event=='pull_request'
        assert a.owned_pr is None and a.aggregate_pr is None
        _, opened=request('pulls/'+str(a.owned_open_pr))
        assert opened['state']=='open' and opened['head']['ref']==branch and opened['head']['sha']==a.head
        assert opened['base']['ref']=='integration/f-ci-canonical'
    ownership = None
    if a.owned_pr is not None:
        assert a.branch=={2118:'codex/architecture-closure02',2119:'codex/architecture-closure02',2120:'codex/architecture-candidate-receipt04',2121:'codex/architecture-public-interface05',2123:'codex/architecture-private-owner06',2124:'codex/architecture-public-boundaries07',2125:'codex/architecture-free-drainage09',2126:'codex/architecture-private-process10',2127:'codex/architecture-crop-heat-seasons11',2128:'codex/architecture-active-macro-seasons12',2129:'codex/architecture-normalized-macro-seasons13',2130:'codex/architecture-normalized-emission-preservation13'}[a.owned_pr]
        _, ownership = request('pulls/'+str(a.owned_pr))
        expected = {2118:'c030077a2f1e2ee305376f00a81e114650a4239d',
                    2119:'47d4df27f24f40c16a7a6111a9c6cd9af268f9c6',
                    2120:'60d3463644d612c13c8ef1b36803722af3658593',
                    2121:'4cd3fca533eecfd465c2a110521f6b31c1f391ea',
                    2123:'8ea879ac00336aa86c0a974bfa110f652af7e56d',
                    2124:'1a94ddcd717dc0897b22ee0ebe3581fecfa55955',
                    2125:'7b2c57d8371dfc7e81928f58015eb2fa50e91ffc',2126:'ac22bdda3ef4ba6bb3835313ccf8d05349023217',2127:'91c914ec5d99d39558c25d153ec3e7237ef6bf11',2128:'7b72249fbe555ad31216d24123166cd4d71791c8',2129:'5fd43d2106bd5dd8c5b1d67088d10f2fc2f2ac8a',2130:'823b0d70a8db52b60b9f51632ada8730632c0762'}[a.owned_pr]
        assert ownership['merged'] and ownership['merge_commit_sha']==a.head
        assert ownership['base']['ref']=='integration/f-ci-canonical'
        assert ownership['head']['ref']==branch and ownership['head']['sha']==expected
        branch='integration/f-ci-canonical'
    if a.aggregate_pr is not None:
        # This is the automatic cascade of this task's admitted PR2118, never
        # a license to cancel another chat/head or advance aggregate PR58.
        assert a.aggregate_pr == 58
        assert a.head == '1900d9715397ee43e52e03de58cf443b2d998f39' or ownership is not None
        branch = 'integration/f-ci-canonical'
    if a.event=='push':
        assert ownership is not None and a.aggregate_pr is None
    inherited = set()
    if a.inherit_emission_native13:
        assert a.owned_open_pr==2130 or a.owned_pr==2130
        candidate='823b0d70a8db52b60b9f51632ada8730632c0762'
        actual_native='5fd43d2106bd5dd8c5b1d67088d10f2fc2f2ac8a'
        changed=subprocess.check_output(['git','diff','--name-only',actual_native,candidate],cwd=R,text=True).splitlines()
        assert changed==['integration/architecture-modularity01/EMISSION_SCOPE_SUCCESSOR13.md','integration/architecture-modularity01/test_season_emission_scope13.py','integration/architecture-modularity01/verify_season_emission11.py']
        proof=json.loads((P/'CI13_CANDIDATE_NATIVE_RECEIPT.json').read_text())
        assert proof['head']==actual_native and proof['run']==49832543106 and proof['full_run_terminal_success']
        natives=[x for x in proof['artifacts'] if x['descriptor']['name'] in ('arch-mod01-O0','arch-mod01-O2')]
        assert len(natives)==2
        for artifact in natives:
            assert next(v for n,v in artifact['reports'].items() if n.endswith('REPORT.json'))['status']=='ALL_PASS'
            assert next(v for n,v in artifact['reports'].items() if n.endswith('NATIVE_CHECKS.json'))['status']=='PASS'
        inherited.add('ARCH-MOD01 explicit hydraulic isolation')
        if ownership is not None:
            tree=lambda ref:subprocess.check_output(['git','rev-parse',ref+'^{tree}'],cwd=R)
            assert tree(a.head)==tree(candidate)
            annual=json.loads((P/'CI13_EMISSION_ANNUAL_RECEIPT.json').read_text())
            assert annual['head']==candidate and annual['full_run_terminal_success']
            assert len(annual['artifacts'])==2
            for artifact in annual['artifacts']:
                assert artifact['descriptor']['name'] in ('arch-mod11-O0','arch-mod11-O2')
                assert next(v for n,v in artifact['reports'].items() if n=='season11/REPORT.json')['status']=='ACTUAL_FULL_SEASON_PLATFORM_QUALIFICATION_PASS'
            inherited.add('ARCH-MOD11 complete annual crop and heat seasons')
    if a.inherit_qualified_tree and a.owned_pr==2129:
        assert ownership is not None
        def same_tree(ref):
            return subprocess.check_output(['git','rev-parse',ref+'^{tree}'],cwd=R)
        assert same_tree(a.head)==same_tree(ownership['head']['sha'])
        proof=json.loads((P/'CI13_CANDIDATE_RECEIPT.json').read_text())
        assert proof['head']==ownership['head']['sha']
        assert next(x for x in proof['runs'] if x['id']==49832543106)['conclusion']=='success'
        assert next(x for x in proof['runs'] if x['id']==49832543458)['conclusion']=='success'
        raw=json.loads((P/'CI13_CANDIDATE_NATIVE_RECEIPT.json').read_text())
        assert raw['head']==proof['head'] and raw['run']==49832543106 and raw['full_run_terminal_success']
        natives=[x for x in raw['artifacts'] if x['descriptor']['name'] in ('arch-mod01-O0','arch-mod01-O2')]
        assert len(natives)==2
        for artifact in natives:
            reports=artifact['reports']
            assert next(v for n,v in reports.items() if n.endswith('REPORT.json'))['status']=='ALL_PASS'
            assert next(v for n,v in reports.items() if n.endswith('NATIVE_CHECKS.json'))['status']=='PASS'
        rc1=json.loads((P/'CI13_RC1_QUALIFIED_RECEIPT.json').read_text())
        assert rc1['head']==proof['head']
        assert len(rc1['runs'])==1 and rc1['runs'][0]['conclusion']=='success'
        inherited.add('ARCH-MOD01 explicit hydraulic isolation')
    if a.inherit_qualified_tree and a.owned_pr!=2129:
        assert a.owned_pr in (2119,2120,2121,2123,2124,2125,2126,2127) and ownership is not None
        def git_tree(ref):
            return subprocess.check_output(['git','rev-parse',ref+'^{tree}'],cwd=R)
        assert git_tree(a.head)==git_tree(ownership['head']['sha'])
        if a.owned_pr==2127:
            qualified=json.loads((P/'CI11_QUALIFIED_RECEIPT.json').read_text())
            assert qualified['head']==ownership['head']['sha']
            for rid in (49785881676,49785881685):
                assert next(x for x in qualified['runs'] if x['id']==rid)['conclusion']=='success'
            rc1=json.loads((P/'CI11_RC1_QUALIFIED_RECEIPT.json').read_text())
            assert rc1['head']==ownership['head']['sha']
            assert next(x for x in rc1['runs'] if x['id']==49785957072)['conclusion']=='success'
            receipt_name='CI11_QUALIFIED_RECEIPT.json'
        elif a.owned_pr==2126:
            qualified=json.loads((P/'CI10_QUALIFIED_RECEIPT.json').read_text())
            assert qualified['head']==ownership['head']['sha']
            for rid in (49762107154,49762107779,49762107278):
                assert next(x for x in qualified['runs'] if x['id']==rid)['conclusion']=='success'
            rc1=json.loads((P/'CI10_RC1_QUALIFIED_RECEIPT.json').read_text())
            assert rc1['head']==ownership['head']['sha']
            assert next(x for x in rc1['runs'] if x['id']==49762205993)['conclusion']=='success'
            assert len(qualified['artifacts'])==2
            for artifact in qualified['artifacts']:
                reports=[v for n,v in artifact['reports'].items() if n.endswith('REPORT.json')]
                assert len(reports)==6
                assert all(v['status'].endswith(('PASS','EXACT')) for v in reports)
            receipt_name='CI10_QUALIFIED_RECEIPT.json'
        elif a.owned_pr==2125:
            qualified=json.loads((P/'CI09_QUALIFIED_RECEIPT.json').read_text())
            assert qualified['head']==ownership['head']['sha']
            for rid in (49600660483,49600660498,49600660972):
                assert next(x for x in qualified['runs'] if x['id']==rid)['conclusion']=='success'
            rc1=json.loads((P/'CI09_RC1_QUALIFIED_RECEIPT.json').read_text())
            assert rc1['head']==ownership['head']['sha']
            assert next(x for x in rc1['runs'] if x['id']==49601042400)['conclusion']=='success'
            for artifact in qualified['artifacts']:
                for name,report in artifact['reports'].items():
                    if name.endswith('REPORT.json'):assert report['status']=='ALL_PASS'
                    if name.endswith('NATIVE_CHECKS.json'):assert report['status']=='PASS'
            receipt_name='CI09_QUALIFIED_RECEIPT.json'
        elif a.owned_pr==2124:
            qualified=json.loads((P/'CI07_QUALIFIED_RECEIPT.json').read_text())
            assert qualified['head']==ownership['head']['sha']
            for rid in (49579277138,49579277262):
                assert next(x for x in qualified['runs'] if x['id']==rid)['conclusion']=='success'
            rc1=json.loads((P/'CI07_RC1_QUALIFIED_RECEIPT.json').read_text())
            assert rc1['head']==ownership['head']['sha']
            assert next(x for x in rc1['runs'] if x['id']==49579597574)['conclusion']=='success'
            reuse=json.loads((P/'CI07_NATIVE_REUSE.json').read_text())
            assert reuse['candidate']==ownership['head']['sha']
            changed=subprocess.check_output(['git','diff','--name-only',reuse['actual_native_authority'],ownership['head']['sha']],cwd=R).decode().splitlines()
            assert changed==reuse['changed_paths']
            assert not any(x.startswith(('src/','tests/','.github/')) for x in changed)
            gates=json.loads((P/'CI06_NATIVE_GATE_RECEIPT.json').read_text())
            assert gates['actual_head']==reuse['actual_native_authority']=='867ed55bfacb5f29f8fe7719a492003e9d7148cc'
            assert all(x['actual_returncode']==0 for x in gates['actual_floor_and_rollback_gates'].values())
            receipt_name='CI06_QUALIFIED_RECEIPT.json'
        elif a.owned_pr==2123:
            recovered=json.loads((P/'CI06_RECOVERY_QUALIFIED_RECEIPT.json').read_text())
            assert recovered['head']==ownership['head']['sha']
            for rid in (49568115458,49568115469,49568115476):
                assert next(x for x in recovered['runs'] if x['id']==rid)['conclusion']=='success'
            changed=subprocess.check_output(['git','diff','--name-only','867ed55bfacb5f29f8fe7719a492003e9d7148cc',ownership['head']['sha']],cwd=R).decode().splitlines()
            assert not any(x.startswith(('src/','app/','tests/','.github/')) for x in changed)
            gates=json.loads((P/'CI06_NATIVE_GATE_RECEIPT.json').read_text())
            assert gates['actual_head']=='867ed55bfacb5f29f8fe7719a492003e9d7148cc'
            assert all(x['actual_returncode']==0 for x in gates['actual_floor_and_rollback_gates'].values())
            receipt_name='CI06_QUALIFIED_RECEIPT.json'
        elif a.owned_pr==2121:
            public=json.loads((P/'CI05_QUALIFIED_RECEIPT.json').read_text())
            assert public['head']==ownership['head']['sha']
            for rid in (49553363039,49553363293):
                assert next(x for x in public['runs'] if x['id']==rid)['conclusion']=='success'
            reuse=json.loads((P/'CI05_NATIVE_REUSE.json').read_text())
            assert reuse['candidate']==ownership['head']['sha'] and reuse['unchanged_core_tests_workflows_recipes']
            actual_changed=subprocess.check_output(['git','diff','--name-only',reuse['actual_native_authority'],ownership['head']['sha']],cwd=R).decode().splitlines()
            assert actual_changed==reuse['changed_paths']
            assert not any(x.startswith(('src/','tests/','.github/')) for x in actual_changed)
            receipt_name='CI04_QUALIFIED_RECEIPT.json'
        else:
            receipt_name='CI04_QUALIFIED_RECEIPT.json' if a.owned_pr==2120 else 'CI03_QUALIFIED_RECEIPT.json'
        proof=json.loads((P/receipt_name).read_text())
        assert proof['head']==('867ed55bfacb5f29f8fe7719a492003e9d7148cc' if a.owned_pr in (2123,2124) else '60d3463644d612c13c8ef1b36803722af3658593' if a.owned_pr==2121 else ownership['head']['sha'])
        for rid in ((49785881676,49785881685) if a.owned_pr==2127 else (49762107154,49762107779) if a.owned_pr==2126 else (49600660483,49600660972) if a.owned_pr==2125 else (49566269357,49566268877) if a.owned_pr in (2123,2124) else (49539601442,49539601392) if a.owned_pr in (2120,2121) else (49535654917,49535654994)):
            assert next(x for x in proof['runs'] if x['id']==rid)['conclusion']=='success'
        inherited=({'ARCH-MOD01 explicit hydraulic isolation'} if a.owned_pr==2127 else {'ARCH-MOD01 explicit hydraulic isolation','ARCH-MOD10 original crop root heat private state'} if a.owned_pr==2126 else {'ARCH-MOD01 explicit hydraulic isolation','F-CI58P F-SI35 postimage reconciliation and preservation'})
    if a.inherit_season11:
        proof=json.loads((P/'CI11_SEASONS_QUALIFIED_RECEIPT.json').read_text())
        assert proof['head']=='0e198b79fcc3427793a05a70d96931997d3b58d0'
        assert next(x for x in proof['runs'] if x['id']==49783840235)['conclusion']=='success'
        closure=json.loads((P/'SEASON_EXECUTION_CLOSURE11.json').read_text())
        assert closure['actual_actor']==proof['head']
        current={line.split('\t',1)[1]:line.split('\t',1)[0].split()[2] for line in subprocess.check_output(['git','ls-tree','-r',a.head],cwd=R,text=True).splitlines()}
        for path,blob in closure['files'].items():
            assert current.get(path)==blob,('Changed seasonal execution input',path)
        inherited.add('ARCH-MOD11 complete annual crop and heat seasons')
    query = 'actions/runs?head_sha=' + a.head + '&event='+a.event+'&per_page=100'
    _, data = request(query)
    assert data['total_count'] <= 500
    runs = list(data['workflow_runs'])
    for page in range(2, (data['total_count'] + 99)//100 + 1):
        _, later = request(query + '&page=' + str(page))
        runs.extend(later['workflow_runs'])
    assert len({x['id'] for x in runs}) == data['total_count']
    result = {'head': a.head, 'event': a.event, 'branch': branch,
              'aggregate_pr': a.aggregate_pr,
              'owned_merged_pr':a.owned_pr,
              'inherited_identical_tree_native_workflows':sorted(inherited-{'ARCH-MOD11 complete annual crop and heat seasons'}),
              'inherited_literal_season_execution_workflows':['ARCH-MOD11 complete annual crop and heat seasons'] if a.inherit_season11 else [],
              'inherited_native_fresh_PASS_claim':False,
              'inherited_emission_annual_identical_tree':bool(a.inherit_emission_native13 and ownership is not None),
              'selected_workflow_names': sorted(SELECTED), 'runs': []}
    path = P / (a.name + '.json')
    # Roles at one fully verified owned head are independent. Retain the
    # complete original pre-cancellation journal before bounded parallel API
    # mutations; serialize all receipt writes on this main thread.
    pending=[]
    for run in runs:
        assert run['head_sha'] == a.head and run['event'] == a.event
        assert run['head_branch'] == branch
        if a.aggregate_pr is not None:
            assert [x['number'] for x in run['pull_requests']] == [a.aggregate_pr]
            assert run['pull_requests'][0]['head']['sha'] == a.head
            assert run['pull_requests'][0]['base']['ref'] == 'main'
        selected = (run['name'] in SELECTED or 'RC1' in run['name']) and run['name'] not in inherited
        entry = {'id': run['id'], 'name': run['name'], 'status': run['status'],
                 'conclusion': run['conclusion'], 'selected': selected, 'run_attempt': run['run_attempt']}
        result['runs'].append(entry)
        if not selected and run['status'] != 'completed':
            entry['original_run_before_cancellation']=run
            pending.append(entry)
    from concurrent.futures import ThreadPoolExecutor
    def original_jobs(entry):
        _, jobs=request('actions/runs/'+str(entry['id'])+'/jobs?per_page=100')
        return jobs
    with ThreadPoolExecutor(max_workers=4) as pool:
        for entry,jobs in zip(pending,pool.map(original_jobs,pending)):
            entry['actual_jobs_before_cancellation']=jobs
            entry['cancellation_confirmed']=False
    path.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    def cancel(entry):
        try:
            status,_=request('actions/runs/'+str(entry['id'])+'/cancel','POST')
            return {'cancellation_response':status}
        except urllib.error.HTTPError as error:
            if error.code not in (409,502,503,504):raise
            return {'cancellation_response':error.code,'cancellation_confirmed':False,
                    'upstream_error_body':error.read().decode(errors='replace')}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for entry,receipt in zip(pending,pool.map(cancel,pending)):
            entry.update(receipt)
            path.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'runs_seen': len(result['runs']), 'selected': [x for x in result['runs'] if x['selected']],
                      'unselected_counts_are_not_zero_execution_claims': True}))


if __name__ == '__main__':
    main()
