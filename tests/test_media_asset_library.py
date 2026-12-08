"""Exercise the real Git/install/query/copy path, including non-blocking misses."""
import importlib.util
import json
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'runtime/workbench/scripts'))
import animation_library as local
import media_asset_library as companion
from check_animation_assets import check_assets


class MediaCompanionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.workspace = self.base / 'workspace'
        self.workspace.mkdir()
        self.repo = self.base / 'remote'
        self.repo.mkdir()
        (self.repo / 'tools').mkdir()
        (self.repo / 'catalog').mkdir()
        (self.repo / 'collections').mkdir()
        (self.repo / 'collections/series.json').write_text('{}')
        (self.repo / 'tools/query_assets.py').write_text("import json;from pathlib import Path;print((Path(__file__).resolve().parents[1]/'catalog/assets.jsonl').read_text().strip() or '[]')")
        (self.repo / 'tools/verify_catalog.py').write_text("print('verified')")
        original = self.base / 'original.png'
        original.write_bytes(b'actual paper bytes')
        archive = local.archive(self.repo, {'id': 'paper', 'kind': 'image', 'entry': 'files/paper.png',
                               'reuse_scope': {'kind': 'general'},
                               'asset': {'asset_id': 'paper', 'path': 'files/paper.png', 'medical': True,
                                         'status': 'approved_direct_use', 'visual_review': {'status': 'passed'}}},
                                [{'source': str(original), 'path': 'files/paper.png'}])
        record = local.read(self.repo / archive['record'])
        self.record = record
        self.row = {'id': 'paper:paper@' + record['revision'], 'source_id': 'paper',
                    'revision': record['revision'], 'kind': 'image', 'portable_record': archive['record'],
                    'reuse_scope': {'kind': 'general'}, 'review_boundary': {'admission': 'review_candidate'},
                    'payload': [{**record['files'][0], 'path': str(Path(archive['record']).parent/'files/paper.png')} ]}
        (self.repo / 'catalog/assets.jsonl').write_text(json.dumps(self.row) + '\n')
        # The fake query still runs through a real subprocess, returning the documented array.
        (self.repo / 'tools/query_assets.py').write_text("import json;from pathlib import Path;print(json.dumps([json.loads(s) for s in (Path(__file__).resolve().parents[1]/'catalog/assets.jsonl').read_text().splitlines() if s]))")
        subprocess.run(['git', 'init', '-b', 'main', str(self.repo)], check=True, capture_output=True)
        subprocess.run(['git', '-C', str(self.repo), 'add', '.'], check=True)
        subprocess.run(['git', '-C', str(self.repo), '-c', 'user.name=Test', '-c', 'user.email=test@example.invalid', 'commit', '-m', 'fixture'], check=True, capture_output=True)
        self.target = self.base / 'installed'
        (self.workspace / 'workbench.yaml').write_text('asset_library:\n  root: ' + str(self.target) + '\n')
        self.project = self.workspace / 'productions/s/e'
        self.project.mkdir(parents=True)
        local.write(self.project/'project.json', {'series_id':'s','episode_id':'e'})
        local.write(self.project/'asset_manifest.json', {'assets':[]})

    def test_style_policy_filters_queries_and_blocks_before_store(self):
        legacy = {**self.row, 'discovery': {'style': ['paper_collage']}}
        papercut = {**self.row, 'id': 'paper:mascot@1', 'source_id': 'mascot',
                    'discovery': {'style': ['papercut_theatre']}, 'payload': []}
        audio = {**self.row, 'id': 'paper:chime@1', 'kind': 'audio', 'source_id': 'chime',
                 'discovery': {'style': ['shared_audio']}, 'payload': []}
        (self.repo / 'catalog/assets.jsonl').write_text('\n'.join(map(json.dumps, [legacy, papercut, audio])))
        (self.repo / legacy['payload'][0]['path']).unlink()
        cache_marker = self.base / 'fetch_args.json'
        (self.repo / 'tools/media_store.py').write_text(
            'import json, sys\nfrom pathlib import Path\n'
            f'Path({str(cache_marker)!r}).write_text(json.dumps(sys.argv[1:]))\n'
            "print('{}')\nraise SystemExit(2)\n")
        library = {'root': str(self.repo), 'default_style': 'papercut_theatre',
                   'allowed_styles': ['papercut_theatre', 'shared_audio'], 'allow_legacy_collage': False}
        local.write(self.workspace / 'workbench.yaml', {'asset_library': library})
        self.assertEqual([row['id'] for row in companion.query(self.workspace, limit=1)['assets']], [papercut['id']])
        self.assertEqual([row['id'] for row in companion.query(self.workspace, kind='audio')['assets']], [audio['id']])
        self.assertEqual(companion.query(self.workspace, style='paper_collage')['count'], 0)
        blocked = companion.use(self.workspace, self.project, legacy['id'])
        self.assertEqual(blocked['status'], 'not_imported')
        self.assertIn('--include-legacy', blocked['quality_debt'][0])
        self.assertFalse(cache_marker.exists())
        self.assertEqual(companion.query(self.workspace, style='paper_collage', include_legacy=True)['count'], 1)
        companion.use(self.workspace, self.project, legacy['id'], include_legacy=True)
        self.assertIn('--include-legacy', local.read(cache_marker))

        for policy in ({'allowed_styles': library['allowed_styles']}, {'default_style': 'papercut_theatre'},
                       {'allow_legacy_collage': False}):
            local.write(self.workspace / 'workbench.yaml', {'asset_library': {'root': str(self.repo), **policy}})
            self.assertNotIn(legacy['id'], [row['id'] for row in companion.query(self.workspace)['assets']])
        local.write(self.workspace / 'workbench.yaml', {'asset_library': {'root': str(self.repo)}})
        self.assertIn(legacy['id'], [row['id'] for row in companion.query(self.workspace)['assets']])

    def test_bundle_reuse_remaps_prefixed_ids_and_limits_human_scale(self):
        identifier = 'puppet_elder_papercut_v1'
        bundle = [
            {'asset_id': identifier + '_atlas', 'path': 'files/atlas.webp', 'visual_layer': 'character'},
            {'asset_id': identifier + '_rig', 'path': 'files/rig.json', 'visual_layer': 'rig_spec'},
            {'asset_id': identifier, 'path': 'files/cane.webp', 'visual_layer': 'prop'},
            {'asset_id': 'head', 'path': 'files/head.webp'},
        ]
        scale = {'nominal_height_cm': 165}
        files = []
        for part in bundle:
            original = self.base / Path(part['path']).name
            original.write_text(part['asset_id'])
            files.append({'source': original, 'path': part['path']})
        archive = local.archive(self.repo, {'id': identifier, 'kind': 'image', 'entry': bundle[0]['path'],
                               'asset_bundle': bundle, 'human_scale': scale}, files)
        result = local.reuse(self.workspace, self.repo, self.project, identifier, archive['revision'])
        self.assertEqual([part['asset_id'] for part in result['imported_assets']],
                         [identifier + '_atlas', identifier + '_rig', identifier, identifier + '__head'])
        result = local.reuse(self.workspace, self.repo, self.project, identifier, archive['revision'], 'elder_lead')
        self.assertEqual([part['asset_id'] for part in result['imported_assets']],
                         ['elder_lead_atlas', 'elder_lead_rig', 'elder_lead', 'elder_lead__head'])
        prop = local.archive(self.repo, {'id': 'standalone_cane', 'kind': 'image', 'entry': bundle[2]['path'],
                            'asset': bundle[2], 'human_scale': scale}, [files[2]])
        local.reuse(self.workspace, self.repo, self.project, 'standalone_cane', prop['revision'])
        rows = {row['asset_id']: row for row in local.read(self.project / 'asset_manifest.json')['assets']}
        for name in ('elder_lead_rig', 'elder_lead', 'standalone_cane'):
            self.assertNotIn('human_scale', rows[name])
        self.assertEqual(rows['elder_lead_atlas']['human_scale'], scale)
        self.assertEqual(rows['elder_lead__head']['human_scale'], scale)

    def test_precipitate_cli_and_spec_register_and_import_with_medical_evidence(self):
        local.write(self.repo / 'collections/taxonomy.json', {'categories': [{'id': 'mechanism'}],
                    'medical_systems': [{'id': 'hematology'}, {'id': 'pediatrics'}, {'id': 'cardiovascular'}]})
        packer = self.repo / 'tools/pack_papercut_asset.py'
        packer.write_text(
            'import json, sys\nfrom pathlib import Path\n'
            f'sys.path.insert(0, {str(ROOT / "runtime/workbench/scripts")!r})\n'
            'from animation_library import archive, read, write\n'
            'root = Path(__file__).resolve().parents[1]\n'
            'data = read(sys.argv[-1])\n'
            'write(root / "packed-spec.json", data)\n'
            'packed = []\nfor item in data["assets"]:\n'
            '    asset = {"asset_id": item["id"], "path": "files/paper.png", "medical": item["medical"]}\n'
            '    files = [{"source": item["source"], "path": "files/paper.png"}]\n'
            '    for name in ("generation-receipt.json", "pack-receipt.json", "usage.md"):\n'
            '        files.append({"source": item["source"], "path": "evidence/" + name, "role": "evidence"})\n'
            '    entry = archive(root, {"id": item["id"], "entry": asset["path"], "kind": "medical_cutout", "asset": asset}, files)\n'
            '    record = read(root / entry["record"])\n'
            '    exact_id = "paper:" + item["id"] + "@" + entry["revision"]\n'
            '    payload = [{**f, "path": str(Path(entry["record"]).parent / f["path"])} for f in record["files"]]\n'
            '    row = {"id": exact_id, "source_id": item["id"], "revision": entry["revision"], "portable_record": entry["record"],\n'
            '           "kind": record["kind"], "discovery": {"style": ["papercut_theatre"]}, "payload": payload}\n'
            '    with (root / "catalog/assets.jsonl").open("a") as output:\n'
            '        output.write(json.dumps(row) + "\\n")\n'
            '    packed.append({"id": exact_id})\n'
            'print(json.dumps({"packed": packed}))\n')
        (self.repo / 'tools/verify_catalog.py').write_text(
            'import sys\nassert "--metadata-only" in sys.argv\nprint(\'{"errors": [], "drifted_files": []}\')\n')
        script = ROOT / 'runtime/workbench/scripts/media_asset_library.py'
        args = [sys.executable, '-B', str(script), 'precipitate', '--workspace', str(self.workspace),
                '--root', str(self.repo), '--project', str(self.project)]
        completed = subprocess.run([*args, '--id', 'test_mechanism', '--title', '测试机制',
                                    '--source', str(self.base / 'original.png'), '--category', 'mechanism',
                                    '--system', 'hematology,pediatrics', '--system', 'cardiovascular', '--medical'],
                                   capture_output=True, text=True, check=True)
        result = json.loads(completed.stdout)
        self.assertEqual(result['status'], 'packed_and_verified')
        self.assertEqual(result['packed'][0]['import']['status'], 'copied_and_verified')
        self.assertTrue(result['packed'][0]['id'].startswith('paper:test_mechanism@'))
        row = local.read(self.project / 'asset_manifest.json')['assets'][0]
        self.assertTrue(row['medical_reference'].endswith('/evidence/usage.md'))
        normalized = local.read(self.repo / 'packed-spec.json')['assets'][0]
        self.assertEqual(normalized['medical_systems'], ['hematology', 'pediatrics', 'cardiovascular'])
        self.assertEqual(normalized['pack_tier'], 'papercut-specialty')
        spec_path = self.base / 'spec.json'
        local.write(spec_path, {'assets': [{**normalized, 'id': name, 'source': 'original.png'}
                                           for name in ('test_single', 'test_second')]})
        result = companion.precipitate(self.workspace, explicit=self.repo, spec=spec_path)
        self.assertEqual(result['status'], 'packed_and_verified')
        self.assertEqual(len(result['packed']), 2)

    def test_precipitate_rejects_private_assets_and_invalid_facets_before_packing(self):
        local.write(self.repo / 'collections/taxonomy.json', {'categories': [{'id': 'mechanism'}],
                    'medical_systems': [{'id': 'hematology'}]})
        item = {'id': 'clot', 'title': '凝块', 'category': 'mechanism', 'medical_systems': ['hematology'],
                'source': str(self.base / 'original.png')}
        with patch.object(companion.subprocess, 'run') as run:
            for edit in ({'id': 'author:doctor'}, {'id': 'puppet_dr_mie'}, {'id': 'drmie_avatar'},
                         {'kind': 'brand'}, {'scope': 'author'}, {'reuse_scope': {'kind': 'author'}}):
                with self.subTest(edit=edit), self.assertRaisesRegex(ValueError, 'profiles/authors/'):
                    companion.precipitate(self.workspace, explicit=self.repo, spec={'assets': [item, {**item, **edit}]})
            for edit, diagnostic in (({'category': 'invented'}, 'category'), ({'medical_systems': []}, '临床系统'),
                                     ({'medical_systems': ['invented']}, 'invented'),
                                     ({'pack_tier': 'legacy'}, 'pack_tier'),
                                     ({'pair_group': 'clot_pair', 'state_role': 'unrecognized'}, 'state_role')):
                with self.subTest(edit=edit), self.assertRaisesRegex(ValueError, diagnostic):
                    companion.precipitate(self.workspace, explicit=self.repo, spec={**item, **edit})
            run.assert_not_called()

    def test_precipitate_forwards_the_packers_atlas_png_field_for_rigs(self):
        taxonomy = {'categories': [{'id': 'character'}], 'medical_systems': [{'id': 'pediatrics'}]}
        local.write(self.repo / 'collections/taxonomy.json', taxonomy)
        self.assertTrue((self.base / 'original.png').is_file())
        local.write(self.base / 'rig.json', {})
        item = {'id': 'puppet', 'title': '纸偶', 'category': 'character', 'medical_systems': ['pediatrics'],
                'mode': 'puppet_rig', 'rig_json': 'rig.json', 'nominal_height_cm': 160}
        packer = self.repo / 'tools/pack_papercut_asset.py'
        packer.write_text(
            'import json, sys\nfrom pathlib import Path\n'
            'item = json.loads(Path(sys.argv[-1]).read_text())["assets"][0]\n'
            'assert Path(item["atlas_png"]).is_file() and Path(item["rig_json"]).is_file()\n'
            'print(\'{"packed": [{"id": "paper:puppet@1"}]}\')\n')
        (self.repo / 'tools/verify_catalog.py').write_text('print(\'{"errors": []}\')')
        spec = self.base / 'rig-spec.json'
        for field in ('atlas_png', 'atlas_source'):
            with self.subTest(field=field):
                local.write(spec, {**item, field: 'original.png'})
                result = companion.precipitate(self.workspace, explicit=self.repo, spec=spec)
                self.assertEqual(result['status'], 'packed_and_verified')

    def test_automatic_lossless_preparation_preserves_lineage_scale_and_project_independence(self):
        companion.ensure(self.workspace, repository=str(self.repo))
        local.write(self.target/'collections/curation.json', {'assets':{}})
        encoded_file = self.base/'new.webp'; encoded_file.write_bytes(b'lossless prepared image'); encoded_file.chmod(0o444)
        prepared_root = self.base/'prepared'
        archived = local.archive(prepared_root, {'id':'paper', 'kind':'image', 'entry':'files/paper.webp',
            'reuse_scope':{'kind':'general'}, 'asset':{'asset_id':'paper','path':'files/paper.webp'},
            'delivery':{'source_asset_id':self.row['id']}},
            [{'source':str(encoded_file), 'path':'files/paper.webp'}])
        record = local.read(prepared_root/archived['record'])
        identifier = 'paper:paper@'+record['revision']
        payload_path = 'payloads/paper-theatre/paper/'+record['revision']+'/files/paper.webp'
        row = {**self.row, 'id':identifier, 'revision':record['revision'],
               'delivery':{'source_asset_id':self.row['id'], 'encoding_review':'lossless_verified'},
               'payload':[{**record['files'][0], 'path':payload_path}]}
        scale = {'source_asset_id':identifier, 'source_sha256':record['files'][0]['sha256'],
                 'calibration':{'status':'pending'}, 'design_height_cm':170}
        prepared = {'status':'prepared', 'row':row, 'record':record,
                    'resolved':{payload_path:str(encoded_file)}, 'human_scale':scale}
        reply = self.target/'prepared-response.json'; local.write(reply, prepared)
        (self.target/'tools/prepare_media.py').write_text(
            "from pathlib import Path;print((Path(__file__).resolve().parents[1]/'prepared-response.json').read_text())")
        used = companion.use(self.workspace, 'productions/s/e', self.row['id'])
        self.assertEqual(used['status'], 'copied_and_verified')
        self.assertTrue(used['entry'].endswith('.webp'))
        self.assertEqual(local.read(self.project/'asset_manifest.json')['assets'][0]['human_scale'], scale)
        decision = local.read(self.workspace/'assets/paper-theatre/curation.json')['assets'][identifier]
        self.assertEqual(decision['external_asset_id'], self.row['id'])
        self.assertEqual(decision['external_library_root'], str(self.target.resolve()))
        again = companion.use(self.workspace, 'productions/s/e', self.row['id'])
        self.assertEqual(again['status'], 'copied_and_verified')
        self.assertEqual(len(local.read(self.workspace/'assets/paper-theatre/uses.json')['uses']), 1)
        encoded_file.unlink()
        self.assertEqual(Path(used['entry']).read_bytes(), b'lossless prepared image')
        Path(used['entry']).write_bytes(b'project edit')
        self.assertEqual((prepared_root/archived['record']).with_name('files').joinpath('paper.webp').read_bytes(), b'lossless prepared image')
        self.assertEqual((self.target/self.row['payload'][0]['path']).read_bytes(), b'actual paper bytes')

    def test_complete_encoded_install_is_discovered_and_old_selection_resolves_to_its_new_record(self):
        import hashlib
        companion.ensure(self.workspace,repository=str(self.repo))
        cache=self.base/'cache';full=cache/'offline/versions/encoded'
        shutil.copytree(self.target,full)
        compressed=self.base/'compressed.webp';compressed.write_bytes(b'encoded compressed media')
        encoded=local.archive(full,{'id':'paper','kind':'image','entry':'files/paper.webp','reuse_scope':{'kind':'general'},
            'asset':{'asset_id':'paper','path':'files/paper.webp','medical':True},'delivery':{'source_asset_id':self.row['id']}},
            [{'source':str(compressed),'path':'files/paper.webp'}])
        record=local.read(full/encoded['record'])
        row={**self.row,'id':'paper:paper@'+record['revision'],'revision':record['revision'],'portable_record':encoded['record'],
            'delivery':{'source_asset_id':self.row['id']},
            'payload':[{**record['files'][0],'path':str(Path(encoded['record']).parent/'files/paper.webp')} ]}
        (full/'catalog/assets.jsonl').write_text(json.dumps(row)+'\n')
        local.write(full/'catalog/delivery-report.json',{'aliases':{self.row['id']:row['id']}})
        local.write(full/'offline-installation.json',{'source_catalog_sha256':hashlib.sha256((self.target/'catalog/assets.jsonl').read_bytes()).hexdigest(),'core_content_digest':None})
        local.write(cache/'offline/current.json',{'directory':'versions/encoded'})
        (self.workspace/'workbench.yaml').write_text('asset_library:\n  root: '+str(self.target)+'\n  cache_root: '+str(cache)+'\n')
        self.assertEqual(companion.report(self.workspace)['repo'],str(full.resolve()))
        self.assertEqual(companion.query(self.workspace)['assets'][0]['id'],row['id'])
        used=companion.use(self.workspace,'productions/s/e',self.row['id'])
        self.assertEqual(used['status'],'copied_and_verified')
        self.assertTrue(used['entry'].endswith('.webp'))
        self.assertEqual(Path(used['entry']).read_bytes(),compressed.read_bytes())
        self.assertEqual(local.read(self.project/'asset_manifest.json')['assets'][0]['visual_review']['status'],'pending')
        # A source withdrawal also revokes reuse of its encoded copy.
        local.write(full/'offline-installation.json',{'source_library_root':str(self.target),
            'source_catalog_sha256':hashlib.sha256((self.target/'catalog/assets.jsonl').read_bytes()).hexdigest(),'core_content_digest':None})
        local.write(self.target/'collections/curation.json',{'assets':{self.row['id']:{'status':'needs_rebuild','reason':'opaque source'}}})
        refused=companion.use(self.workspace,'productions/s/e',self.row['id'])
        self.assertEqual(refused['status'],'not_imported')
        # The independent project copy remains available for repair; it is not overwritten.
        self.assertEqual(Path(used['entry']).read_bytes(),compressed.read_bytes())


    def test_real_install_reuse_copy_review_and_idempotence(self):
        installed = companion.ensure(self.workspace, repository=str(self.repo))
        self.assertEqual(installed['installation'], 'installed_and_verified')
        (self.target/'local-note.md').write_text('preserve this user edit')
        reused = companion.ensure(self.workspace, repository='/not-used')
        self.assertEqual(reused['installation'], 'reused_existing')
        self.assertEqual((self.target/'local-note.md').read_text(), 'preserve this user edit')
        found = companion.query(self.workspace)
        self.assertEqual(found['count'], 1)
        self.assertTrue(Path(found['assets'][0]['resolved_payloads'][0]['path']).is_file())
        result = companion.use(self.workspace, 'productions/s/e', self.row['id'])
        self.assertEqual(result['status'], 'copied_and_verified')
        self.assertEqual(Path(result['entry']).read_bytes(), b'actual paper bytes')
        asset = local.read(self.project/'asset_manifest.json')['assets'][0]
        self.assertEqual(asset['visual_review']['status'], 'pending')
        self.assertEqual(asset['medical_review']['status'], 'pending')
        self.assertEqual(companion.use(self.workspace,'productions/s/e', self.row['id'])['status'], 'copied_and_verified')
        self.assertEqual(len(local.read(self.workspace/'assets/paper-theatre/uses.json')['uses']), 1)

    def test_catalog_installs_bundled_components_in_a_non_cone_checkout(self):
        component='payloads/paper-theatre/small_component/v1/runtime.mjs'
        (self.repo/component).parent.mkdir(parents=True)
        (self.repo/component).write_text('export const component = true;')
        (self.repo/'catalog/media-storage.json').write_text(json.dumps({'profile':'catalog','bundled_source_ids':['small_component']}))
        subprocess.run(['git','-C',str(self.repo),'add','.'],check=True)
        subprocess.run(['git','-C',str(self.repo),'-c','user.name=Test','-c','user.email=test@example.invalid','commit','-m','catalog fixture'],check=True,capture_output=True)
        installed=companion.ensure(self.workspace,repository=str(self.repo))
        self.assertEqual(installed['installation'],'installed_and_verified')
        self.assertEqual((self.target/component).read_text(),'export const component = true;')
        self.assertEqual(installed['storage_profile'],'catalog')

    def test_missing_media_uses_the_companion_cache_contract_and_preserves_project_copy(self):
        companion.ensure(self.workspace, repository=str(self.repo))
        (self.target/self.row['payload'][0]['path']).unlink()
        (self.target/'catalog/media-storage.json').write_text('{"profile":"catalog"}')
        response={'resolved':{self.row['payload'][0]['path']:str(self.base/'original.png')}}
        (self.target/'tools/media_store.py').write_text('import json;print('+repr(json.dumps(response))+')')
        (self.workspace/'workbench.yaml').write_text('asset_library:\n  root: '+str(self.target)+'\n  offline: true\n')
        imported=companion.use(self.workspace,'productions/s/e',self.row['id'])
        self.assertEqual(imported['status'],'copied_and_verified')
        self.assertEqual(Path(imported['entry']).read_bytes(),b'actual paper bytes')
        (self.base/'original.png').unlink()
        self.assertEqual(Path(imported['entry']).read_bytes(),b'actual paper bytes')

    def test_missing_media_fetch_failure_and_timeout_return_consumable_diagnostics(self):
        companion.ensure(self.workspace, repository=str(self.repo))
        (self.target/self.row['payload'][0]['path']).unlink()
        (self.target/'tools/media_store.py').write_text('import json;print(json.dumps({"status":"diagnostic","error":"offline missing"}));raise SystemExit(2)')
        self.assertEqual(companion.use(self.workspace,'productions/s/e',self.row['id'])['status'],'not_imported')
        with patch.object(companion.subprocess,'run',side_effect=subprocess.TimeoutExpired('media fetch',240)):
            failed=companion.use(self.workspace,'productions/s/e',self.row['id'])
        self.assertEqual(failed['status'],'not_imported')
        self.assertTrue(failed['quality_debt'])

    def test_central_curation_blocks_stale_catalog_exact_and_collection_imports(self):
        companion.ensure(self.workspace, repository=str(self.repo))
        (self.target / 'collections/curation.json').write_text(json.dumps({'assets': {
            self.row['id']: {'status': 'needs_rebuild', 'reason': 'invalid seat contact'}}}))
        self.assertEqual(companion.query(self.workspace)['count'], 0)
        self.assertEqual(companion.use(self.workspace, 'productions/s/e', self.row['id'])['status'], 'not_imported')
        (self.target / 'collections/assemblies.json').write_text(json.dumps({'assemblies': [
            {'id': 'seat', 'parts': [{'asset_id': self.row['id']}]}]}))
        result = companion.use_collection(self.workspace, 'productions/s/e', 'seat')
        self.assertEqual(result['imports'][0]['status'], 'not_imported')
        self.assertEqual(local.read(self.project / 'asset_manifest.json')['assets'], [])

    def test_corrupt_curation_does_not_fall_back_to_catalog(self):
        companion.ensure(self.workspace, repository=str(self.repo))
        for value in ('{', '[]', '{"assets":[]}', '{"assets":{"' + self.row['id'] + '":null}}'):
            (self.target / 'collections/curation.json').write_text(value)
            self.assertEqual(companion.query(self.workspace)['count'], 0)
            self.assertEqual(companion.use(self.workspace, 'productions/s/e', self.row['id'])['status'], 'not_imported')

    def test_import_preserves_current_review_correction_separately_from_source(self):
        companion.ensure(self.workspace, repository=str(self.repo))
        decision = {'status': 'active', 'review_boundary': {'motion': 'pending', 'static': 'pending'}}
        (self.target / 'collections/curation.json').write_text(json.dumps({'assets': {self.row['id']: decision}}))
        result = companion.use(self.workspace, 'productions/s/e', self.row['id'])
        self.assertEqual(result['status'], 'copied_and_verified')
        provenance = local.read(Path(result['directory']) / 'external-source.json')
        self.assertEqual(provenance['effective_review_boundary']['motion'], 'pending')
        self.assertEqual(provenance['curation'], decision)
        self.assertEqual(provenance['current_shot_review'], 'pending')
        copied = local.read(Path(result['directory']) / 'library-record.json')
        copied.pop('record', None)
        self.assertEqual(copied, self.record)
        cached, _ = local.managed_records(self.workspace / 'assets/paper-theatre')
        self.assertEqual(cached[0]['effective_review_boundary']['motion'], 'pending')
        reused = local.reuse(self.workspace.resolve(), (self.workspace / 'assets/paper-theatre').resolve(), 'productions/s/e', 'paper', self.record['revision'])
        self.assertEqual(reused['effective_review_boundary']['motion'], 'pending')

    def test_cached_exact_reuse_obeys_a_later_external_withdrawal(self):
        companion.ensure(self.workspace, repository=str(self.repo))
        (self.target / 'collections/curation.json').write_text('{"assets":{}}')
        companion.use(self.workspace, 'productions/s/e', self.row['id'])
        (self.target / 'collections/curation.json').write_text(json.dumps({'assets': {
            self.row['id']: {'status': 'needs_rebuild', 'reason': 'withdrawn after import'}}}))
        cache = (self.workspace / 'assets/paper-theatre').resolve()
        result = local.reuse(self.workspace.resolve(), cache, 'productions/s/e', 'paper', self.record['revision'])
        self.assertEqual(result['status'], 'not_imported')
        self.assertEqual(local.managed_records(cache)[0][0]['curation']['status'], 'needs_rebuild')
        (self.target / 'collections/curation.json').write_text('{')
        result = local.reuse(self.workspace.resolve(), cache, 'productions/s/e', 'paper', self.record['revision'])
        self.assertEqual(result['status'], 'not_imported')

    def test_animation_reference_brief_prioritizes_executable_motion_and_keeps_ceiling_open(self):
        companion.ensure(self.workspace, repository=str(self.repo))
        motion = {
            **self.row,
            'id': 'paper:motion@v1',
            'source_id': 'motion',
            'revision': 'v1',
            'kind': 'motion_recipe',
            'discovery': {'category': 'motion', 'actions': ['坐下']},
        }

        def fake_query(*args, **kwargs):
            kind = kwargs.get('kind')
            if kind == 'motion_recipe':
                return {'status': 'available', 'assets': [motion]}
            return {'status': 'available', 'assets': []}

        with patch.object(companion, 'query', side_effect=fake_query):
            brief = companion.animation_reference(self.workspace, text='坐下', limit=1)
        self.assertEqual(brief['schema'], 'med_autocast_animation_reference/v1')
        self.assertTrue(brief['baseline_only'])
        self.assertEqual(brief['creative_ceiling'], 'open')
        self.assertEqual(brief['candidates'][0]['reference_role'], 'motion_baseline')
        self.assertEqual(brief['candidates'][0]['reference_mode'], 'baseline_reference')

    def test_external_motion_use_records_exact_open_animation_reference(self):
        sequence = self.base / 'sequence.json'
        entry = self.base / 'index.html'
        sequence.write_text('{"frames": [], "events": []}')
        entry.write_text('<canvas></canvas>')
        archived = local.archive(self.repo, {
            'id': 'motion', 'kind': 'motion_recipe', 'entry': 'index.html',
            'title': '可复用坐下动作', 'registration': {'frames_ref': 'sequence.json'},
            'reuse_scope': {'kind': 'general'},
        }, [
            {'source': entry, 'path': 'index.html', 'role': 'source'},
            {'source': sequence, 'path': 'sequence.json', 'role': 'payload'},
        ])
        record = local.read(self.repo / archived['record'])
        row = {'id': 'paper:motion@' + record['revision'], 'source_id': 'motion',
               'revision': record['revision'], 'kind': 'motion_recipe',
               'portable_record': archived['record'],
               'portable_record_sha256': local.digest(self.repo / archived['record']),
               'reuse_scope': {'kind': 'general'},
               'review_boundary': {'admission': 'reusable_candidate'},
               'payload': [{**item, 'path': str(Path(archived['record']).parent / item['path'])}
                           for item in record['files']]}
        (self.repo / 'catalog/assets.jsonl').write_text(json.dumps(row) + '\n')
        imported = companion.use(self.workspace, 'productions/s/e', row['id'], explicit=self.repo)
        self.assertEqual(imported['status'], 'copied_and_verified')
        self.assertEqual(imported['animation_reference']['creative_ceiling'], 'open')
        manifest = local.read(self.project / 'asset_manifest.json')
        self.assertEqual(len(manifest['animation_references']), 1)
        reference = manifest['animation_references'][0]
        self.assertEqual(reference['external_asset_id'], row['id'])
        self.assertTrue((self.project / reference['entry']).is_file())
        manifest.update({'schema': 'medical_animation_assets/v1',
                         'shots': [{'shot_id': 'S01', 'asset_ids': []}]})
        self.project.joinpath('asset_manifest.json').write_text(json.dumps(manifest))
        self.assertEqual(check_assets(self.project / 'asset_manifest.json')['animation_references'], 1)

    def test_prepare_repairs_missing_library_through_framework_and_reuses_it(self):
        installed = self.base / 'installed-companion/mac-media-assets'
        commands = self.base / 'commands'
        commands.mkdir()
        calls = self.base / 'calls.jsonl'
        executable = commands / 'opl'
        executable.write_text(
            f"#!{sys.executable}\n"
            "import json,shutil,sys\nfrom pathlib import Path\n"
            f"with Path({str(calls)!r}).open('a') as out: out.write(json.dumps(sys.argv[1:])+'\\n')\n"
            f"dest = Path({str(installed)!r})\n"
            "if sys.argv[1:3] == ['pack', 'ensure']:\n"
            "    dest.parent.mkdir(parents=True,exist_ok=True)\n"
            f"    shutil.copytree({str(self.repo)!r}, dest, ignore=shutil.ignore_patterns('.git'))\n"
            "    print('{}')\n"
            "elif sys.argv[1:3] == ['pack', 'inspect']:\n"
            "    found = (dest / 'catalog/assets.jsonl').is_file()\n"
            "    print(json.dumps({'installed': {'package_id': 'mac-media-assets', 'install_path': str(dest)} if found else None}))\n"
            "else:\n"
            "    print('{}')\n"
        )
        executable.chmod(0o755)
        (self.workspace / 'workbench.yaml').write_text('schema: medical_video_workbench/v2\nasset_library:\n  root: ../mac-media-assets\n')
        import os
        environment = {
            **os.environ,
            'PATH': str(commands) + os.pathsep + os.environ['PATH'],
            'OPL_BIN': str(executable),
            'CODEX_HOME': str(self.base / 'codex'),
            'OPL_COMPANION_SOURCES_ROOT': str(self.base / 'sources'),
        }
        entry = ROOT / 'runtime/native_helpers/med_autocast.py'
        for expected in ['installed_via_framework', 'reused_existing']:
            completed = subprocess.run([sys.executable, str(entry), 'prepare', '--workspace', str(self.workspace)],
                                       env=environment, capture_output=True, text=True, check=True)
            result = json.loads(completed.stdout)
            self.assertFalse(result['read_only'])
            self.assertEqual(result['asset_library']['installation'], expected)
            self.assertEqual(result['asset_library']['status'], 'available')
            self.assertEqual(Path(result['asset_library']['repo']), installed.resolve())
        recorded_calls = [json.loads(line) for line in calls.read_text().splitlines()]
        self.assertEqual(
            [c for c in recorded_calls if c[:2] == ['pack', 'ensure']],
            [['pack', 'ensure', 'mac-media-assets', '--json']],
        )
        self.assertIn(['pack', 'inspect', 'mac-media-assets', '--json'], recorded_calls)
        self.assertFalse(self.target.exists())

    def test_framework_success_without_discoverable_files_is_not_reported_ready(self):
        with patch.dict('os.environ', {'OPL_BIN': '/fixture/opl'}, clear=False), \
             patch('media_asset_library.locate_installed_companion', return_value=[]), \
             patch('media_asset_library.subprocess.run', return_value=subprocess.CompletedProcess([], 0)) as run:
            result = companion.ensure(self.workspace)
        self.assertEqual(result['installation'], 'framework_install_not_discovered')
        self.assertNotEqual(result['status'], 'available')
        self.assertEqual(run.call_count, 1)

    def test_framework_failure_and_timeout_do_not_start_a_parallel_git_clone(self):
        for failure in [subprocess.CompletedProcess([], 1), subprocess.TimeoutExpired('opl', 600)]:
            with patch.dict('os.environ', {'OPL_BIN': '/fixture/opl'}, clear=False), \
                 patch('media_asset_library.locate_installed_companion', return_value=[]), \
                 patch('media_asset_library.subprocess.run') as run:
                if isinstance(failure, Exception): run.side_effect = failure
                else: run.return_value = failure
                result = companion.ensure(self.workspace)
                self.assertIn(result['installation'], ['framework_install_failed', 'framework_install_unresolved'])
                self.assertEqual(run.call_count, 1)
                self.assertFalse(self.target.exists())

    def test_framework_headless_install_is_discovered_without_a_second_download(self):
        installed = self.base / 'installed-companion/mac-media-assets'
        shutil.copytree(self.repo, installed, ignore=shutil.ignore_patterns('.git'))
        (self.workspace / 'workbench.yaml').write_text('asset_library:\n  root: ../mac-media-assets\n')
        with patch('media_asset_library.locate_installed_companion', return_value=[installed]):
            status = companion.ensure(self.workspace, repository='/must-not-download')
            self.assertEqual(status['installation'], 'reused_existing')
            self.assertEqual(Path(status['repo']), installed.resolve())
            self.assertEqual(companion.query(self.workspace)['count'], 1)

    def test_framework_located_companion_is_preferred_over_uninstalled_fallback_dir(self):
        current = self.base / 'framework-managed/mac-media-assets'
        shutil.copytree(self.repo, current, ignore=shutil.ignore_patterns('.git'))
        sources_root = self.base / 'sources'
        stale = sources_root / 'mac-media-assets'
        shutil.copytree(self.repo, stale, ignore=shutil.ignore_patterns('.git'))
        (self.workspace / 'workbench.yaml').write_text('asset_library:\n  root: ../mac-media-assets\n')
        locate_payload = json.dumps({
            'installed': {
                'package_id': 'mac-media-assets',
                'install_path': str(current),
            },
        })
        orig_run = companion.subprocess.run
        def run_locate_only(cmd, *args, **kwargs):
            if len(cmd) >= 3 and cmd[1:3] == ['pack', 'inspect']:
                return subprocess.CompletedProcess(cmd, 0, stdout=locate_payload, stderr='')
            return orig_run(cmd, *args, **kwargs)
        with patch.dict('os.environ', {'OPL_BIN': '/fixture/opl', 'OPL_COMPANION_SOURCES_ROOT': str(sources_root)}), \
             patch('media_asset_library.subprocess.run', side_effect=run_locate_only):
            found, _ = companion.locate(self.workspace)
            self.assertEqual(found, current.resolve())
            self.assertEqual(companion.query(self.workspace)['count'], 1)

    def test_framework_locate_runs_before_install_target_fallback(self):
        current = self.base / 'current-located/mac-media-assets'
        shutil.copytree(self.repo, current, ignore=shutil.ignore_patterns('.git'))
        sources_root = self.base / 'sources'
        fallback = sources_root / 'mac-media-assets'
        shutil.copytree(self.repo, fallback, ignore=shutil.ignore_patterns('.git'))
        (fallback / 'catalog/assets.jsonl').write_text('')
        (self.workspace / 'workbench.yaml').write_text('asset_library:\n  root: ../mac-media-assets\n')
        with patch.dict('os.environ', {'OPL_COMPANION_SOURCES_ROOT': str(sources_root)}), \
             patch('media_asset_library.locate_installed_companion', return_value=[current]):
            found, _ = companion.locate(self.workspace)
            self.assertEqual(found, current.resolve())
            self.assertEqual(companion.query(self.workspace)['count'], 1)

    def test_real_native_entry_selects_bundled_tool(self):
        completed = subprocess.run([sys.executable, str(ROOT/'runtime/native_helpers/workbench_tool.py'),
                                    '--workspace',str(self.workspace),'--name','media_asset_library','--','status'],
                                   capture_output=True,text=True,check=True)
        report=json.loads(completed.stdout)
        self.assertEqual(report['status'],'unavailable')
        self.assertFalse(report['blocks_production'])
        self.assertFalse(self.target.exists())

    def test_offline_empty_query_and_existing_directory_continue(self):
        report = companion.ensure(self.workspace, offline=True)
        self.assertFalse(report['blocks_production'])
        self.assertFalse(self.target.exists())
        self.assertEqual(companion.query(self.workspace)['count'], 0)
        self.target.mkdir()
        (self.target/'keep').write_text('keep')
        report = companion.ensure(self.workspace, repository=str(self.repo))
        self.assertEqual(report['installation'], 'preserved_existing')
        self.assertEqual((self.target/'keep').read_text(), 'keep')

    def test_collection_import_preserves_success_when_another_part_is_missing(self):
        companion.ensure(self.workspace, repository=str(self.repo))
        config={'assemblies':[{'id':'example','parts':[
            {'asset_id':self.row['id'],'source_id':'paper'},
            {'asset_id':'paper:missing@none','source_id':'missing'}]}]}
        (self.target/'collections/assemblies.json').write_text(json.dumps(config))
        result=companion.use_collection(self.workspace,'productions/s/e','example')
        self.assertEqual(result['status'],'copied_with_debt')
        self.assertFalse(result['blocks_production'])
        self.assertEqual(result['imports'][0]['status'],'copied_and_verified')
        self.assertTrue(Path(result['receipt']).is_file())
        self.assertEqual(len(local.read(self.project/'asset_manifest.json')['assets']),1)

    def test_empty_collection_provider_does_not_block_production(self):
        result=companion.use_collection(self.workspace,'productions/s/e','missing')
        self.assertEqual(result['status'],'not_imported')
        self.assertFalse(result['blocks_production'])

    def test_standalone_environment_original_enters_render_manifest(self):
        metadata={'id':'plain-door','kind':'environment','entry':'files/paper.png',
                  'reuse_scope':{'kind':'general'},'content_bounds':[1,2,3,4],
                  'medical_review':'not_applicable'}
        archived=local.archive(self.repo,metadata,[{'source':str(self.base/'original.png'),
                                                   'path':'files/paper.png'}])
        result=local.reuse(self.workspace.resolve(),self.repo.resolve(),'productions/s/e','plain-door',archived['revision'])
        self.assertEqual(len(result['imported_assets']),1)
        asset=local.read(self.project/'asset_manifest.json')['assets'][0]
        self.assertEqual(asset['content_bounds'],[1,2,3,4])
        self.assertEqual(asset['visual_review']['status'],'pending')
        original=local.read(self.repo/archived['record'])
        self.assertNotIn('asset',original)
        self.assertEqual(original['revision'],archived['revision'])

    def test_character_use_preserves_contact_anchors_and_resets_current_review(self):
        registration = {
            'pivot': {'x': .5, 'y': .5},
            'anchors': {'head': {'x': .5, 'y': .1},
                        'feet': {'x': .5, 'y': .95},
                        'hand_right': {'x': .7, 'y': .55}},
        }
        for wrapped in (False, True):
            with self.subTest(project_asset_wrapper=wrapped):
                identifier = 'character_wrapped' if wrapped else 'character_standalone'
                metadata = {'id': identifier, 'kind': 'transparent_subject',
                            'title': '完整人物站姿', 'entry': 'files/person.png',
                            'reuse_scope': {'kind': 'general'},
                            'registration': registration,
                            'review': {'static_alpha': 'passed'},
                            'medical_review': 'not_applicable'}
                if wrapped:
                    metadata['asset'] = {
                        'asset_id': identifier, 'path': 'files/person.png',
                        'registration': registration, 'medical': False,
                        'status': 'approved_direct_use',
                        'visual_review': {'status': 'passed'},
                    }
                archived = local.archive(self.repo, metadata, [
                    {'source': str(self.base/'original.png'), 'path': 'files/person.png'},
                ])
                original_path = self.repo / archived['record']
                original_bytes = original_path.read_bytes()
                record = local.read(original_path)
                row = {'id': f"paper:{identifier}@{record['revision']}",
                       'source_id': identifier, 'revision': record['revision'],
                       'kind': record['kind'], 'portable_record': archived['record'],
                       'portable_record_sha256': local.digest(original_path),
                       'reuse_scope': record['reuse_scope'],
                       'payload': [{**item, 'path': str(original_path.parent.relative_to(self.repo)/item['path'])}
                                   for item in record['files']]}
                (self.repo/'catalog/assets.jsonl').write_text(json.dumps(row)+'\n')
                result = companion.use(self.workspace, 'productions/s/e', row['id'],
                                       explicit=self.repo)
                self.assertEqual(result['status'], 'copied_and_verified')
                asset = next(item for item in local.read(self.project/'asset_manifest.json')['assets']
                             if item['asset_id'] == identifier)
                self.assertEqual(asset['registration'], registration)
                self.assertEqual(asset['status'], 'pending_review')
                self.assertEqual(asset['visual_review']['status'], 'pending')
                self.assertEqual((self.project/asset['path']).read_bytes(), b'actual paper bytes')
                self.assertEqual(original_path.read_bytes(), original_bytes)
                lineage = local.read(Path(result['directory'])/'external-source.json')
                self.assertEqual(lineage['asset_id'], row['id'])
                self.assertEqual(lineage['current_shot_review'], 'pending')

    def test_author_scope_filtered_and_not_importable_for_other_author(self):
        companion.ensure(self.workspace, repository=str(self.repo))
        row = dict(self.row, reuse_scope={'kind':'author','id':'another_author'})
        (self.target/'catalog/assets.jsonl').write_text(json.dumps(row)+'\n')
        with patch.object(companion, 'author_id', return_value='current_author'):
            self.assertEqual(companion.query(self.workspace)['count'], 0)
            self.assertEqual(companion.query(self.workspace,include_author_assets=True)['count'],1)
        record = local.read(self.target / row['portable_record'])
        record['reuse_scope'] = row['reuse_scope']
        local.write(self.target/row['portable_record'],record)
        with patch.object(companion, 'author_id', return_value='current_author'):
            result = companion.use(self.workspace,'productions/s/e',row['id'])
        self.assertEqual(result['status'],'not_imported')
        self.assertFalse((self.project/'assets/library').exists())

    def test_current_author_clinician_overrides_gender_alias_and_blocks_generic_import(self):
        profile_dir = self.workspace / 'profiles/authors'
        profile_dir.mkdir(parents=True)
        (profile_dir / 'dr_mie.yaml').write_text(
            'schema: medical_video_author_profile/v1\n'
            'profile_id: dr_mie\n'
            'display_name: Dr.咩\n'
            'visual_identity:\n'
            '  enabled: true\n'
            '  character_reference: assets/authors/dr_mie/reference.png\n'
            '  character_library:\n'
            '    root: assets/authors/dr_mie/library\n'
            '    poses: poses.json\n'
            '    default_for_clinician: true\n'
            '    request_aliases: [医生, 女性医生]\n'
        )
        record_dir = self.workspace / 'assets/authors/dr_mie/library/entries/dr_mie_stand/v1'
        record_dir.mkdir(parents=True)
        (record_dir / 'person.png').write_bytes(b'dr mie bytes')
        local.write(record_dir / 'record.json', {
            'id': 'dr_mie_stand', 'revision': 'v1', 'title': 'Dr.咩站姿',
            'kind': 'transparent_subject', 'reuse_scope': {'kind': 'author', 'id': 'dr_mie'},
            'registration': {'pivot': {'x': .5, 'y': .5}}, 'content_bounds': [1, 2, 30, 80],
            'review': {'identity': 'compared_with_named_master'},
            'files': [{'path': 'person.png', 'role': 'payload'}],
        })
        local.write(self.workspace / 'assets/authors/dr_mie/library/poses.json', {
            'poses': {'stand_explain': {'id': 'dr_mie_stand', 'revision': 'v1',
                                        'record': 'entries/dr_mie_stand/v1/record.json'}}
        })
        (self.workspace / 'assets/authors/dr_mie/reference.png').write_bytes(b'reference')
        (self.workspace / 'workbench.yaml').write_text(
            'active_profiles:\n  author: profiles/authors/dr_mie.yaml\n'
            'series:\n  s:\n    author_profile: profiles/authors/dr_mie.yaml\n'
        )
        queried = companion.query(self.workspace, series='s', character_role='男医生', pose='站立讲解')
        self.assertEqual(queried['library'], 'author_private')
        self.assertEqual(queried['assets'][0]['title'], 'Dr.咩站姿')
        queries = {
            'explicit_generic': companion.query(self.workspace, series='s', character_role='男性医生', pose='站立讲解',
                                                character_context='generic', explicit=self.repo),
            'generic_without_role': companion.query(self.workspace, series='s', character_context='generic', explicit=self.repo),
            'exact_external_id': companion.query(self.workspace, series='s', asset_id='paper:clinician@v1', explicit=self.repo),
            'physician_alias': companion.query(self.workspace, series='s', character_role='physician', explicit=self.repo),
            'include_author_assets': companion.query(self.workspace, series='s', asset_id='paper:clinician@v1',
                                                     include_author_assets=True, explicit=self.repo),
        }
        for name, result in queries.items():
            with self.subTest(query=name):
                self.assertEqual(result['library'], 'author_private')
                self.assertEqual(result['assets'][0]['source_id'], 'dr_mie_stand')

        generic = self.base / 'generic.png'
        generic.write_bytes(b'generic clinician bytes')
        archive = local.archive(self.repo, {
            'id': 'character_clinician_woman_stand_v1', 'kind': 'transparent_subject',
            'title': '女性医生完整讲解站姿', 'entry': 'files/person.png',
            'reuse_scope': {'kind': 'general'},
            'discovery': {'character_role': 'clinician_woman'},
        }, [{'source': str(generic), 'path': 'files/person.png'}])
        record = local.read(self.repo / archive['record'])
        row = {'id': 'paper:portrait_7_stand@v1', 'source_id': record['id'], 'revision': record['revision'],
               'kind': record['kind'], 'portable_record': archive['record'],
               'reuse_scope': record['reuse_scope'],
               'payload': [{**record['files'][0],
                            'path': str(Path(archive['record']).parent / 'files/person.png')}]}
        (self.repo / 'catalog/assets.jsonl').write_text(json.dumps(row) + '\n')
        legacy_woman = companion.query(self.workspace, series='s', asset_id=row['id'],
                                       include_author_assets=True, explicit=self.repo)
        self.assertEqual(legacy_woman['library'], 'author_private')
        self.assertEqual(legacy_woman['assets'][0]['source_id'], 'dr_mie_stand')
        broad_with_author_assets = companion.query(self.workspace, series='s', include_author_assets=True,
                                                   explicit=self.repo)
        self.assertEqual(broad_with_author_assets['count'], 0)
        denied = companion.use(self.workspace, 'productions/s/e', row['id'], explicit=self.repo)
        self.assertEqual(denied['status'], 'not_imported')
        self.assertEqual(denied['replacement']['library'], 'author_private')
        self.assertEqual(local.read(self.project / 'asset_manifest.json')['assets'], [])

        # The private query result is also usable without a public-library path.
        private = self.workspace / 'assets/authors/dr_mie/library'
        human_scale = {'nominal_height_cm': 165, 'pose': 'stand_explain',
                       'calibration': {'status': 'pending'}}
        archived = local.archive(private, {'id':'scaled_author', 'kind':'transparent_subject',
            'entry':'files/person.png', 'reuse_scope':{'kind':'author','id':'dr_mie'},
            'human_scale':human_scale}, [{'source': record_dir / 'person.png', 'path':'files/person.png'}])
        identifier = f"author:dr_mie/scaled_author@{archived['revision']}"
        imported = companion.use(self.workspace, 'productions/s/e', identifier)
        self.assertEqual(imported['library'], 'author_private')
        self.assertEqual(imported['status'], 'copied_and_verified')
        self.assertEqual(local.read(self.project / 'asset_manifest.json')['assets'][0]['human_scale'], human_scale)

    def test_author_motion_aliases_and_copied_sequence_registration(self):
        profile = self.workspace / 'author.yaml'
        profile.write_text('profile_id: example_author\nvisual_identity:\n  enabled: true\n'
                           '  character_reference: reference.png\n  character_library:\n'
                           '    root: private\n    default_for_clinician: true\n')
        (self.workspace / 'workbench.yaml').write_text('active_profiles:\n  author: author.yaml\n'
                                                       'series:\n  s:\n    author_profile: author.yaml\n')
        sequence = self.base / 'sequence.json'
        sequence.write_text('{"frames":[],"events":[]}')
        registration = {'coordinate_space': 'frame_local_pixels', 'frames_ref': 'sequence.json'}
        poses = {}
        for pose in ['walk_cycle', 'sit_cycle', 'handoff_action']:
            archived = local.archive(self.workspace / 'private', {
                'id': pose, 'kind': 'motion_recipe', 'title': pose, 'entry': 'sequence.json',
                'registration': registration, 'reuse_scope': {'kind': 'author', 'id': 'example_author'},
            }, [{'source': sequence, 'path': 'sequence.json'}])
            poses[pose] = {'id': pose, 'revision': archived['revision'], 'record': archived['record']}
        local.write(self.workspace / 'private/poses.json', {'poses': poses})
        for alias, pose in [('走上前', 'walk_cycle'), ('坐站过渡', 'sit_cycle'), ('连续递接报告', 'handoff_action')]:
            result = companion.query(self.workspace, character_role='医生', pose=alias)
            self.assertEqual([a['pose'] for a in result['assets']], [pose])
            inferred = companion.query(self.workspace, text='医生' + alias)
            self.assertEqual([a['pose'] for a in inferred['assets']], [pose])
        imported = companion.use(self.workspace, 'productions/s/e', result['assets'][0]['id'])
        self.assertEqual(imported['registration_readback']['status'], 'preserved')
        self.assertEqual(imported['registration_readback']['checked_files'], ['sequence.json'])
        self.assertEqual(Path(imported['motion_recipe_readback']['sequence']).read_bytes(), sequence.read_bytes())
        copied = Path(imported['directory'])
        (copied / 'sequence.json').unlink()
        record = local.read(copied / 'library-record.json')
        self.assertEqual(companion.motion_registration_readback(record, copied)['registration_readback']['status'], 'diagnostic')

    def test_corrupt_payload_and_static_reference_do_not_enter_motion_manifest(self):
        companion.ensure(self.workspace, repository=str(self.repo))
        row = dict(self.row, kind='reference_frame')
        (self.target/'catalog/assets.jsonl').write_text(json.dumps(row)+'\n')
        self.assertEqual(companion.use(self.workspace,'productions/s/e',row['id'])['status'],'not_imported')
        (self.target/'catalog/assets.jsonl').write_text(json.dumps(self.row)+'\n')
        (self.target/self.row['payload'][0]['path']).write_bytes(b'different')
        with self.assertRaises(ValueError):
            companion.use(self.workspace,'productions/s/e',self.row['id'])
        self.assertEqual(local.read(self.project/'asset_manifest.json')['assets'],[])

    def test_old_companion_cannot_recommend_or_import_withdrawn_material(self):
        companion.ensure(self.workspace, repository=str(self.repo))
        row = {**self.row, 'curation': {'status': 'needs_rebuild', 'reason': 'split parts first'}}
        (self.target/'catalog/assets.jsonl').write_text(json.dumps(row)+'\n')
        self.assertEqual(companion.query(self.workspace)['count'], 0)
        self.assertEqual(companion.query(self.workspace, include_reference=True)['count'], 1)
        result = companion.use(self.workspace, 'productions/s/e', row['id'])
        self.assertEqual(result['status'], 'not_imported')
        self.assertFalse(result['blocks_production'])
        self.assertEqual(local.read(self.project/'asset_manifest.json')['assets'], [])

    def test_papercut_108_slot_query_filters_shared_audio_and_collections_summary(self):
        companion.ensure(self.workspace, repository=str(self.repo))
        (self.target / 'collections/packs.json').write_text(json.dumps({
            'packs': [{'id': 'papercut-core'}, {'id': 'papercut-studio'}],
        }))
        (self.target / 'collections/papercut-coverage.json').write_text(json.dumps({
            'style_contract': {'style_id': 'papercut_theatre'},
            'summary': {'total_slots': 108, 'covered_slots': 108},
            'slot_matrix': {'big': list(range(50))},
        }))
        col = companion.collections(self.workspace)
        self.assertEqual([p['id'] for p in col['packs']], ['papercut-core', 'papercut-studio'])
        self.assertEqual(col['papercut_coverage']['summary']['covered_slots'], 108)
        self.assertNotIn('slot_matrix', col['papercut_coverage'])

        captured = self.base / 'captured_args.json'
        (self.target / 'tools/query_assets.py').write_text(
            "import argparse, json, sys\n"
            "from pathlib import Path\n"
            "p = argparse.ArgumentParser()\n"
            "for f in ('query','kind','scope','series','usable-for','author-id','category','action',"
            "'story-role','medium','style','collection','maturity','layering','character-role','pose',"
            "'id','topic','system','patient-task','pack','pair-group','state-role'):\n"
            "    p.add_argument('--' + f)\n"
            "p.add_argument('--limit', type=int)\n"
            "for flag in ('--json','--include-author-assets','--include-reference','--all-versions'):\n"
            "    p.add_argument(flag, action='store_true')\n"
            "args = p.parse_args()\n"
            f"Path({str(captured)!r}).write_text(json.dumps(vars(args)))\n"
            "rows = [\n"
            "  {'id': 'paper:sfx@1', 'source_id': 'sfx', 'revision': '1', 'kind': 'audio',\n"
            "   'discovery': {'style': ['shared_audio'], 'category': 'sfx'}, 'reuse_scope': {'kind': 'general'}, 'payload': []},\n"
            "  {'id': 'paper:bgm@1', 'source_id': 'bgm', 'revision': '1', 'kind': 'music_score',\n"
            "   'discovery': {'style': ['shared_audio'], 'category': 'bgm'}, 'reuse_scope': {'kind': 'general'}, 'payload': []},\n"
            "  {'id': 'paper:pc@1', 'source_id': 'pc', 'revision': '1', 'kind': 'medical_cutout',\n"
            "   'discovery': {'style': ['papercut_theatre'], 'pack_tier': 'papercut-core'}, 'reuse_scope': {'kind': 'general'}, 'payload': []},\n"
            "]\n"
            "if args.kind:\n"
            "    rows = [r for r in rows if r['kind'] == args.kind]\n"
            "if args.category:\n"
            "    rows = [r for r in rows if r['discovery'].get('category') == args.category]\n"
            "print(json.dumps(rows))\n"
        )
        res_visual = companion.query(
            self.workspace,
            style='papercut_theatre',
            kind='medical_cutout',
            pack='papercut-core',
            pair_group='airway_pair',
            state_role='pathology',
            layering='multi_layer',
            usable_for='comparison_card',
        )
        args_seen = json.loads(captured.read_text())
        self.assertEqual(args_seen['pack'], 'papercut-core')
        self.assertEqual(args_seen['pair_group'], 'airway_pair')
        self.assertEqual(args_seen['state_role'], 'pathology')
        self.assertEqual(args_seen['layering'], 'multi_layer')
        self.assertEqual(args_seen['usable_for'], 'comparison_card')
        self.assertEqual(args_seen['style'], 'papercut_theatre')
        self.assertEqual([a['id'] for a in res_visual['assets']], ['paper:pc@1'])

        res_audio = companion.query(self.workspace, style='papercut_theatre', kind='audio')
        audio_args = json.loads(captured.read_text())
        self.assertEqual(audio_args['style'], 'shared_audio')
        self.assertEqual([a['id'] for a in res_audio['assets']], ['paper:sfx@1'])

        res_bgm = companion.query(self.workspace, style='papercut_theatre', category='bgm')
        bgm_args = json.loads(captured.read_text())
        self.assertEqual(bgm_args['style'], 'shared_audio')
        self.assertEqual([a['id'] for a in res_bgm['assets']], ['paper:bgm@1'])

    def test_papercut_coverage_repo_defaults_exclusively_to_papercut_and_shared_audio(self):
        import init_workbench
        import yaml
        fresh_ws = self.base / 'fresh-workbench'
        fresh_ws.mkdir()
        (fresh_ws / 'workbench.yaml').write_text('schema: medical_video_workbench/v2\n')
        init_workbench._ensure_asset_library_config(fresh_ws)
        init_cfg = yaml.safe_load((fresh_ws / 'workbench.yaml').read_text())
        self.assertEqual(init_cfg['asset_library']['default_style'], 'papercut_theatre')
        self.assertEqual(init_cfg['asset_library']['allowed_styles'], ['papercut_theatre', 'shared_audio'])
        self.assertFalse(init_cfg['asset_library']['allow_legacy_collage'])

        (self.repo / 'collections/papercut-coverage.json').write_text(json.dumps({
            'style_contract': {'style_id': 'papercut_theatre'},
            'summary': {'total_slots': 129, 'covered_slots': 129},
        }))
        legacy = {**self.row, 'discovery': {'style': ['paper_collage']}}
        papercut = {**self.row, 'id': 'paper:cutout@1', 'source_id': 'cutout',
                    'discovery': {'style': ['papercut_theatre']}, 'payload': []}
        audio = {**self.row, 'id': 'paper:sfx@1', 'kind': 'audio', 'source_id': 'sfx',
                 'discovery': {'style': ['shared_audio']}, 'payload': []}
        (self.repo / 'catalog/assets.jsonl').write_text('\n'.join(map(json.dumps, [legacy, papercut, audio])))
        # Even when workbench.yaml omits style keys, papercut-coverage.json enforces papercut_theatre by default.
        local.write(self.workspace / 'workbench.yaml', {'asset_library': {'root': str(self.repo)}})
        self.assertEqual([r['id'] for r in companion.query(self.workspace)['assets']], [papercut['id']])
        self.assertEqual([r['id'] for r in companion.query(self.workspace, kind='audio')['assets']], [audio['id']])
        blocked = companion.use(self.workspace, self.project, legacy['id'])
        self.assertEqual(blocked['status'], 'not_imported')
        self.assertIn('--include-legacy', blocked['quality_debt'][0])
        self.assertEqual(companion.query(self.workspace, style='paper_collage', include_legacy=True)['count'], 1)

    def test_use_fetches_runtime_only_and_skips_missing_qa_sample_sheets(self):
        runtime_img = self.base / 'cutout.webp'
        runtime_img.write_bytes(b'lossless papercut cutout webp')
        sample_jpg = self.base / 'contact.jpg'
        sample_jpg.write_bytes(b'qa review contact sheet jpg that must not be downloaded')
        usage_md = self.base / 'usage.md'
        usage_md.write_text('# Clinical usage\n')
        archived = local.archive(
            self.repo,
            {
                'id': 'cough_cutout_papercut_v1',
                'kind': 'medical_cutout',
                'entry': 'files/cutout.webp',
                'reuse_scope': {'kind': 'general'},
                'discovery': {'style': ['papercut_theatre']},
                'delivery': {'policy': 'webp-exact-flac-verified-v2', 'encoding_review': 'lossless_verified'},
                'asset': {
                    'asset_id': 'cough_cutout_papercut_v1',
                    'path': 'files/cutout.webp',
                    'medical': True,
                    'status': 'approved_direct_use',
                    'visual_review': {'status': 'passed'},
                },
            },
            [
                {'source': str(runtime_img), 'path': 'files/cutout.webp', 'role': 'payload'},
                {'source': str(usage_md), 'path': 'evidence/usage.md', 'role': 'evidence'},
                {'source': str(sample_jpg), 'path': 'samples/contact.jpg', 'role': 'sample'},
            ],
        )
        record = local.read(self.repo / archived['record'])
        pkg_dir = Path(archived['record']).parent
        row = {
            'id': 'paper:cough_cutout_papercut_v1@' + record['revision'],
            'source_id': 'cough_cutout_papercut_v1',
            'revision': record['revision'],
            'kind': 'medical_cutout',
            'portable_record': archived['record'],
            'portable_record_sha256': local.digest(self.repo / archived['record']),
            'reuse_scope': {'kind': 'general'},
            'discovery': {'style': ['papercut_theatre']},
            'delivery': {'policy': 'webp-exact-flac-verified-v2', 'encoding_review': 'lossless_verified'},
            'review_boundary': {'admission': 'reusable_candidate'},
            'payload': [{**item, 'path': str(pkg_dir / item['path'])} for item in record['files']],
        }
        (self.repo / 'catalog/assets.jsonl').write_text(json.dumps(row) + '\n')
        # Simulate pure papercut-studio offline pack: runtime + evidence exist locally, sample JPG is absent.
        (self.repo / pkg_dir / 'samples/contact.jpg').unlink()
        fetch_marker = self.base / 'store_called.json'
        (self.repo / 'tools/media_store.py').write_text(
            'import json, sys\nfrom pathlib import Path\n'
            "assert '--runtime-only' in sys.argv\n"
            f'Path({str(fetch_marker)!r}).write_text(json.dumps(sys.argv[1:]))\n'
            + 'print(' + repr(json.dumps({
                'resolved': {
                    str(pkg_dir / 'files/cutout.webp'): str(runtime_img),
                    str(pkg_dir / 'evidence/usage.md'): str(usage_md),
                }
            })) + ')\n'
        )
        local.write(self.workspace / 'workbench.yaml', {'asset_library': {'root': str(self.repo)}})
        offline_import = companion.use(self.workspace, self.project, row['id'])
        self.assertEqual(offline_import['status'], 'copied_and_verified')
        self.assertFalse(fetch_marker.exists(), 'papercut-studio offline pack should require zero store fetches')
        self.assertEqual(Path(offline_import['entry']).read_bytes(), b'lossless papercut cutout webp')

        # Now simulate catalog-only install: runtime files absent in repo -> auto-fetches with --runtime-only.
        (self.repo / pkg_dir / 'files/cutout.webp').unlink()
        (self.repo / pkg_dir / 'evidence/usage.md').unlink()
        shutil.rmtree(self.workspace / 'assets', ignore_errors=True)
        project2 = self.workspace / 'productions/s/e2'
        project2.mkdir(parents=True)
        local.write(project2 / 'project.json', {'series_id': 's', 'episode_id': 'e2'})
        local.write(project2 / 'asset_manifest.json', {'assets': []})
        online_import = companion.use(self.workspace, project2, row['id'])
        self.assertEqual(online_import['status'], 'copied_and_verified')
        self.assertIn('--runtime-only', local.read(fetch_marker))
        self.assertFalse((Path(online_import['directory']) / 'samples/contact.jpg').exists())


if __name__ == '__main__':
    unittest.main()
