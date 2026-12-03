"""Resource integrity checks, not semantic quality approval."""
import ast
import json
import re
from pathlib import Path
import yaml

R = Path(__file__).resolve().parents[1]
assert not (R / 'plugins' / 'med-autocast').exists(), 'v2 包不得保留旧版 plugins/med-autocast 镜像目录'
for p in (R / 'contracts').glob('*.json'):
    json.loads(p.read_text(encoding='utf-8'))
manifest = json.loads((R / 'agent/stages/manifest.json').read_text(encoding='utf-8'))
for stage in manifest['stages']:
    for ref in [stage['policy_ref'], stage['prompt_ref'], *stage['knowledge_refs'], *stage['quality_gate_refs'], *stage.get('skill_refs', [])]:
        assert (R / ref).is_file(), ref
for p in [R / 'agent/primary_skill/SKILL.md', *sorted((R / 'agent/professional_skills').glob('*/SKILL.md'))]:
    body = p.read_text(encoding='utf-8')
    header = yaml.safe_load(body.split('---', 2)[1])
    assert header.get('name') and header.get('description'), p
    for target in re.findall(r'\]\(([^)]+)\)', body):
        if '://' not in target:
            assert (p.parent / target.split('#')[0]).resolve().is_file(), (p, target)
print(json.dumps({'status': 'passed', 'stages': len(manifest['stages']), 'professional_skills': len(list((R / 'agent/professional_skills').glob('*/SKILL.md')))}, ensure_ascii=False))

package = json.loads((R / 'opl-package.json').read_text(encoding='utf-8'))
assert package['schema_version'] == 'opl.package.v2'
assert package['identity']['id'] == 'med-autocast'
assert isinstance(package.get('dependencies', {}).get('packages'), list)
provides = package['provides']
assert (R / provides['agent']['stages_ref']).is_file()
assert (R / provides['skills'][0]['path'] / 'SKILL.md').is_file()
assert (R / provides['contribution_handler']['argv'][1]).is_file()
assert (R / provides['mcp_servers'][0]['args'][0]).is_file()
print(json.dumps({'distribution_identity': 'passed', 'version': package['identity']['version']}))

for directory in ['agent/professional_skills', 'docs', 'runtime/workbench']:
    for p in (R / directory).rglob('*.md'):
        if any(part in p.parts for part in ['node_modules', '__pycache__', 'dist']):
            continue
        for target in re.findall(r'\]\(([^)]+)\)', p.read_text(encoding='utf-8')):
            target = target.split('#')[0]
            if target and '://' not in target:
                assert (p.parent / target).resolve().exists(), ('缺失方法资源', p, target)
for p in (R / 'runtime').rglob('*.py'):
    ast.parse(p.read_text(encoding='utf-8'), filename=str(p))
print(json.dumps({'portable_resource_links': 'passed', 'runtime_syntax': 'passed'}))
