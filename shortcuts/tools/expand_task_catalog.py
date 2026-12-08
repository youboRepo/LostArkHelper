"""将完整的查询→领取→确认动作块扩展到任务 1–13；重复执行不重复新增。"""
import copy
import json
from pathlib import Path
import uuid

SOURCE = Path(__file__).resolve().parents[1] / 'source/workflow.json'
MANIFEST = SOURCE.parents[2] / 'activity-manifest.json'

def expand(workflow):
    manifest = json.loads(MANIFEST.read_text(encoding='utf-8'))
    claim_url = 'https://api.bbs.lostark.qq.com/partnergettaskreward' + manifest['version']
    actions = workflow['WFWorkflowActions']
    start = next(i for i, a in enumerate(actions)
                 if a['WFWorkflowActionParameters'].get('WFConditionalActionString') == 'claim')
    group = actions[start]['WFWorkflowActionParameters']['GroupingIdentifier']
    end = next(i for i in range(start + 1, len(actions))
               if actions[i]['WFWorkflowActionParameters'].get('GroupingIdentifier') == group)
    # 每个任务块以读取配置 token 开始；仅取 claim 条件直接子层，排除块内的再次查询。
    depth = 0
    starts = []
    for i in range(start + 1, end):
        p = actions[i]['WFWorkflowActionParameters']
        if depth == 0 and p.get('WFDictionaryKey') == 'form.token':
            starts.append(i)
        if p.get('WFControlFlowMode') == 0:
            depth += 1
        elif p.get('WFControlFlowMode') == 2:
            depth -= 1
    assert depth == 0 and starts[0] == start + 1
    blocks = {}
    for left, right in zip(starts, starts[1:] + [end]):
        block = actions[left:right]
        claims = [a['WFWorkflowActionParameters'] for a in block
                  if a['WFWorkflowActionParameters'].get('WFURL') == claim_url]
        assert len(claims) == 1
        form = claims[0]['WFFormValues']['Value']['WFDictionaryFieldValueItems']
        task_id = int(next(f['WFValue']['Value']['string'] for f in form
                           if f['WFKey']['Value']['string'] == 'task_id'))
        blocks[task_id] = block
    template = blocks[5]
    def clone(task_id):
        ids = {}
        for a in template:
            for key in ('UUID', 'GroupingIdentifier'):
                value = a['WFWorkflowActionParameters'].get(key)
                if value:
                    ids.setdefault(value, str(uuid.uuid4()).upper())
        def remap(value):
            if isinstance(value, dict):
                return {k: remap(v) for k, v in value.items()}
            if isinstance(value, list):
                return [remap(v) for v in value]
            return ids.get(value, value) if isinstance(value, str) else value
        block = remap(copy.deepcopy(template))
        for a in block:
            p = a['WFWorkflowActionParameters']
            if p.get('WFNumberValue') == 5:
                p['WFNumberValue'] = task_id
            if p.get('WFURL') == claim_url:
                for field in p['WFFormValues']['Value']['WFDictionaryFieldValueItems']:
                    if field['WFKey']['Value']['string'] == 'task_id':
                        field['WFValue']['Value']['string'] = str(task_id)
            if p.get('WFTextActionText') == '任务 5：领取已确认。':
                p['WFTextActionText'] = f'任务 {task_id}：领取已确认。'
        return block
    actions[start + 1:end] = [a for task_id in manifest['shortcuts']
                              for a in (blocks[task_id] if task_id in blocks else clone(task_id))]
    for a in actions:
        p = a['WFWorkflowActionParameters']
        if p.get('WFMatchTextPattern') == '^(?:2|3|4|5|12|13)$':
            p['WFMatchTextPattern'] = '^(?:[1-9]|1[0-3])$'
    return workflow

if __name__ == '__main__':
    workflow = expand(json.loads(SOURCE.read_text(encoding='utf-8')))
    SOURCE.write_text(json.dumps(workflow, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('Updated iPhone catalog from activity-manifest.json.')
