"""Resource integrity & <500 LOC lightweight DomainPack contract checks for med-autocast."""
import ast
import json
import re
from pathlib import Path
import yaml

R = Path(__file__).resolve().parents[1]
assert not (R / "plugins" / "med-autocast").exists(), "v2 package must not retain plugins/med-autocast"

dp = json.loads((R / "domain_pack.json").read_text(encoding="utf-8"))
assert dp["schema"] == "opl.autocast.domain_pack.v1"
assert dp["id"] == "medical" and dp["package_id"] == "med-autocast"

for p in (R / "contracts").glob("*.json"):
    json.loads(p.read_text(encoding="utf-8"))

manifest = json.loads((R / "agent/stages/manifest.json").read_text(encoding="utf-8"))
for stage in manifest["stages"]:
    for ref in [
        stage["policy_ref"],
        stage["prompt_ref"],
        *stage["knowledge_refs"],
        *stage["quality_gate_refs"],
        *stage.get("skill_refs", []),
        *stage.get("tool_refs", []),
    ]:
        assert (R / ref).is_file(), f"Missing stage ref: {ref}"

for p in [R / "agent/primary_skill/SKILL.md", *sorted((R / "agent/professional_skills").glob("*/SKILL.md"))]:
    body = p.read_text(encoding="utf-8")
    header = yaml.safe_load(body.split("---", 2)[1])
    assert header.get("name") and header.get("description"), p
    for target in re.findall(r"\]\(([^)]+)\)", body):
        if "://" not in target and not target.startswith("#"):
            assert (p.parent / target.split("#")[0]).resolve().is_file(), (p, target)

package = json.loads((R / "opl-package.json").read_text(encoding="utf-8"))
assert package["schema_version"] == "opl.package.v2"
assert package["identity"]["id"] == "med-autocast"
dep_ids = {d["id"] for d in package.get("dependencies", {}).get("packages", [])}
assert "opl-autocast" in dep_ids and "mac-media-assets" in dep_ids, dep_ids
provides = package["provides"]
assert (R / provides["domain_pack_ref"]).is_file()
assert (R / provides["agent"]["stages_ref"]).is_file()
assert (R / provides["skills"][0]["path"] / "SKILL.md").is_file()
assert (R / provides["contribution_handler"]["argv"][1]).is_file()
assert (R / provides["mcp_servers"][0]["command"]).is_file()
assert provides["mcp_servers"][0].get("args", []) == []
assert not (R / "media-review").exists(), "med-autocast must delegate media-review to opl-autocast SSOT"
assert not (R / "contracts/animation_style_registry.json").exists()

for directory in ["agent/professional_skills", "docs"]:
    for p in (R / directory).rglob("*.md"):
        for target in re.findall(r"\]\(([^)]+)\)", p.read_text(encoding="utf-8")):
            t = target.split("#")[0]
            if t and "://" not in t:
                assert (p.parent / t).resolve().exists(), ("Broken doc link", p, target)

runtime_loc = 0
for p in sorted((R / "runtime").rglob("*.py")):
    src = p.read_text(encoding="utf-8")
    ast.parse(src, filename=str(p))
    runtime_loc += len(src.splitlines())

assert runtime_loc < 500, f"med-autocast runtime/ must stay < 500 LOC (got {runtime_loc})"
print(
    json.dumps(
        {
            "status": "passed",
            "domain_pack": dp["id"],
            "version": package["identity"]["version"],
            "stages": len(manifest["stages"]),
            "runtime_python_loc": runtime_loc,
        },
        ensure_ascii=False,
    )
)
