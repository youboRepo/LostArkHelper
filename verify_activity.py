"""核对四种运行方式的活动版本、支持任务与推断标记。"""
import json
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
manifest = json.loads((ROOT/'activity-manifest.json').read_text())
for name in ('server', 'windows', 'linux'):
    cfg = json.loads((ROOT/name/'service/activity.json').read_text())
    assert cfg['version'] == manifest['version'], name
    assert sorted(map(int, cfg['verified_claims'])) == manifest[name], name
    assert all(type(v) is int and v == 1 for v in cfg['verified_claims'].values()), name
    assert sorted(cfg['inferred_task_ids']) == manifest['inferred_task_ids'], name
workflow = json.loads((ROOT/'shortcuts/source/workflow.json').read_text())
claims = []
endpoints = {'partnersignlist', 'partnersignin', 'partnergetusertask', 'partnergettaskreward'}
expected_paths = {'/' + base + manifest['version'] for base in endpoints}
seen_paths = set()
for action in workflow['WFWorkflowActions']:
    p = action['WFWorkflowActionParameters']
    if not action['WFWorkflowActionIdentifier'].endswith('.downloadurl') or not isinstance(p.get('WFURL'), str):
        continue
    url = urlsplit(p['WFURL'])
    if url.hostname != 'api.bbs.lostark.qq.com':
        continue
    assert url.scheme == 'https' and url.path in expected_paths, url.path
    seen_paths.add(url.path)
    if url.path.startswith('/partnergettaskreward'):
        values = {x['WFKey']['Value']['string']: x['WFValue']['Value']['string']
                  for x in p['WFFormValues']['Value']['WFDictionaryFieldValueItems']
                  if x['WFKey']['Value']['string'] in ('task_id', 'type')}
        assert values['type'] == '1'
        claims.append(int(values['task_id']))
assert sorted(claims) == manifest['shortcuts']
assert seen_paths == expected_paths, expected_paths - seen_paths
inferred = ', '.join(map(str, manifest['inferred_task_ids']))
print(f"服务器、Windows、Linux、iPhone 的 {manifest['version']} 期活动配置一致；当期未逐项实领的任务：{inferred}。")
