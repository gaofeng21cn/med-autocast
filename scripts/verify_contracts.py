"""Resource integrity checks, not semantic quality approval."""
import json
import re
import subprocess
from pathlib import Path
import yaml
R=Path(__file__).resolve().parents[1]
assert not (R/'plugins'/'med-autocast').exists(), 'v2 包不得保留旧版 plugins/med-autocast 镜像目录'
for p in (R/'contracts').glob('*.json'):json.loads(p.read_text())
manifest=json.loads((R/'agent/stages/manifest.json').read_text())
for stage in manifest['stages']:
    for ref in [stage['policy_ref'],stage['prompt_ref'],*stage['knowledge_refs'],*stage['quality_gate_refs'],*stage.get('skill_refs',[])]:
        assert (R/ref).is_file(),ref
for p in [R/'agent/primary_skill/SKILL.md',*sorted((R/'agent/professional_skills').glob('*/SKILL.md'))]:
    body=p.read_text();header=yaml.safe_load(body.split('---',2)[1]);assert header.get('name') and header.get('description'),p
    for target in re.findall(r'\]\(([^)]+)\)',body):
        if '://' not in target:assert (p.parent/target.split('#')[0]).resolve().is_file(),(p,target)
print(json.dumps({'status':'passed','stages':len(manifest['stages']),'professional_skills':len(list((R/'agent/professional_skills').glob('*/SKILL.md')))},ensure_ascii=False))
# Distribution identifiers and versions must agree before creating a release.
package=json.loads((R/'opl-package.json').read_text())
companion=json.loads((R/'contracts/opl_agent_package_manifest.json').read_text())['capability_dependencies'][0]
assert package['schema_version']=='opl.package.v2'
assert package['identity']['id']=='med-autocast'
assert package['dependencies']['packages']==[{
    'id': companion['package_id'],
    'presence': 'required' if companion['required'] else 'optional',
    'required_capabilities': companion['required_export_ids'],
    'required_module_ids': companion['required_module_ids'],
}]
provides=package['provides']
assert (R / provides['agent']['stages_ref']).is_file()
assert (R / provides['skills'][0]['path'] / 'SKILL.md').is_file()
assert (R / provides['contribution_handler']['argv'][1]).is_file()
assert (R / provides['mcp_servers'][0]['args'][0]).is_file()
print(json.dumps({'distribution_identity':'passed','version':package['identity']['version']}))

# Portable resources must stay reachable after installation, not only in the source workbench.
for directory in ['agent/professional_skills','docs','runtime/workbench']:
    for p in (R/directory).rglob('*.md'):
        if any(part in p.parts for part in ['node_modules', '__pycache__', 'dist']):
            continue
        for target in re.findall(r'\]\(([^)]+)\)',p.read_text()):
            target=target.split('#')[0]
            if target and '://' not in target:
                assert (p.parent/target).resolve().exists(),('缺失方法资源',p,target)
import ast
for p in (R/'runtime').rglob('*.py'):
    ast.parse(p.read_text(),filename=str(p))
print(json.dumps({'portable_resource_links':'passed','runtime_syntax':'passed'}))
