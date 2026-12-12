"""Native input compatibility, currentness and inherited review boundaries."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

import yaml

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO/'runtime/native_helpers'))
sys.path.insert(0, str(REPO/'runtime/workbench/scripts'))
from workbench_adapter import preflight_native, tool_inventory, run_tool
from build_release_packages import platform_text


class NativeContractTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.ep = self.root/'productions/s/01_example'
        self.publish = self.root/'publish/s/01_example'
        self.ep.mkdir(parents=True)
        self.publish.mkdir(parents=True)
        for name in ('audio.wav', 'text.srt', 'candidates/scene.mp4', 'review/video.mp4'):
            p=self.ep/name; p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(b'contract fixture; no media claim')
        self.plan={'schema':'video_production_plan/v3','episode_id':'01_example',
                   'audio':{'source':'audio.wav','duration_seconds':3},'subtitles':{'source':'text.srt'},
                   'visual_timeline':[{'segment_id':'V01','source_id':'scene','source':'scene.mp4','start':0,'end':3,'source_start':0,'source_end':3}]}
        self.dump('workbench.yaml', {'schema':'medical_video_workbench/v2','series':{'s':{
            'production_root':'productions/s','publish_root':'publish/s','release_catalog':'content/catalog.yaml'}}})
        self.entry={'id':'01_example','xiaohongshu_title':'标题','xiaohongshu_copy':'已审正文',
                    'xiaohongshu_tags':['科普'],'channels_title':'标题','channels_copy':'正文',
                    'channels_tags':['科普'],'pinned_comment':'已审评论'}
        self.dump('content/catalog.yaml',{'series_id':'s','episodes':[self.entry]})
        self.dump('productions/s/01_example/review/production_plan.yaml',self.plan)
        self.master='productions/s/01_example/review/video.mp4'
        shutil.copyfile(self.root/self.master,self.publish/'video.mp4')
        self.dump('publish/s/manifest.json',{'schema':'medical_video_review_package/v1','series_id':'s',
            'full_listening':'pending','medical_review':'pending','episodes':[{'id':'01_example','source':self.master}]})
        self.dump('source-review.json',{'scene':{'accepted':True,'source_ref':'productions/s/01_example/candidates/scene.mp4','usable_range':[0,3]}})
        for platform,name in [('xiaohongshu','小红书文案.txt'),('channels','微信视频号文案.txt')]:
            (self.publish/name).write_text(platform_text(self.entry,platform))
        (self.publish/'发布交付包.md').write_text('审看包，医学与听感待审')

    def dump(self,name,value):
        p=self.root/name;p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(yaml.safe_dump(value,allow_unicode=True) if p.suffix=='.yaml' else json.dumps(value,ensure_ascii=False))

    def check(self):
        return preflight_native(self.root,'s','01_example','productions/s/01_example/review/production_plan.yaml',self.master,source_review_ref='source-review.json')

    def test_original_yaml_and_review_manifest_without_conversion(self):
        before=sorted(str(p.relative_to(self.root)) for p in self.root.rglob('*'))
        result=self.check()
        self.assertEqual(result['status'],'passed')
        self.assertEqual(result['review_claims']['medical_review'],'pending')
        self.assertFalse(result['domain_quality_approved'])
        self.assertEqual(before,sorted(str(p.relative_to(self.root)) for p in self.root.rglob('*')))

    def test_formal_v2_manifest_and_plan_v2(self):
        self.plan['schema']='video_production_plan/v2'
        self.dump('productions/s/01_example/review/production_plan.yaml',self.plan)
        self.dump('publish/s/manifest.json',{'schema':'medical_video_series_delivery/v2','series_id':'s',
            'path_base':'manifest_directory','episodes':[{'episode_id':'01_example','video':'01_example/video.mp4'}]})
        self.assertTrue(self.check()['video_bytes_equal'])

    def test_rejected_source_even_with_residual_range(self):
        self.dump('source-review.json',{'scene':{'accepted':False,'usable_range':[0,10]}})
        with self.assertRaisesRegex(ValueError,'拒绝'):self.check()

    def test_legacy_unbound_review_stays_debt(self):
        self.dump('source-review.json',{'scene':{'accepted':True,'usable_range':[0,3]}})
        self.assertEqual(self.check()['quality_debt'][0]['status'],'needs_evidence')

    def test_plan_linked_rejection_is_not_overridden_by_another_approval(self):
        self.dump('new-review.json',{'scene':{'accepted':False,'usable_range':[0,3]}})
        self.plan['visual_timeline'][0]['source_review']='new-review.json'
        self.dump('productions/s/01_example/review/production_plan.yaml',self.plan)
        with self.assertRaisesRegex(ValueError,'拒绝'):self.check()

    def test_stale_video_is_rejected(self):
        (self.publish/'video.mp4').write_bytes(b'old')
        with self.assertRaisesRegex(ValueError,'字节'):self.check()

    def test_js_delivery_cannot_skip_asset_admission(self):
        self.plan['animation'] = {'renderer': 'javascript'}
        self.dump('productions/s/01_example/review/production_plan.yaml',self.plan)
        with self.assertRaisesRegex(ValueError,'文件引用'):self.check()

    def test_stale_platform_copy_is_rejected(self):
        (self.publish/'微信视频号文案.txt').write_text('旧稿')
        with self.assertRaisesRegex(ValueError,'文案'):self.check()

    def test_out_of_range_source_and_wrong_episode_are_rejected(self):
        self.plan['visual_timeline'][0]['source_end']=4
        self.dump('productions/s/01_example/review/production_plan.yaml',self.plan)
        with self.assertRaisesRegex(ValueError,'范围'):self.check()
        self.plan['episode_id']='02_other'
        self.dump('productions/s/01_example/review/production_plan.yaml',self.plan)
        with self.assertRaisesRegex(ValueError,'集号'):self.check()

    def test_local_script_precedence_and_workspace_cwd(self):
        scripts=self.root/'scripts';scripts.mkdir()
        (scripts/'workbench_config.py').write_text("from pathlib import Path\nimport os\nassert Path.cwd()==Path(os.environ['MED_AUTOCAST_WORKSPACE_ROOT'])\n")
        item=next(t for t in tool_inventory(self.root)['tools'] if t['name']=='workbench_config')
        self.assertEqual(item['implementation'],'workspace')
        self.assertEqual(run_tool(self.root,'workbench_config',[]),0)
        self.assertTrue(all(t['exists'] for t in tool_inventory(self.root)['tools']))

    def test_unknown_tool_cannot_execute(self):
        with self.assertRaises(ValueError):run_tool(self.root,'../../other',[])

    def test_review_packager_preserves_other_episodes_and_previous_bytes(self):
        manifest_path=self.root/'publish/s/manifest.json'
        manifest=json.loads(manifest_path.read_text())
        other={'id':'02_other','source':'unchanged','custom_review':'pending'}
        manifest['episodes'].append(other)
        manifest_path.write_text(json.dumps(manifest))
        self.dump('review.json',{'episode':'01_example','production_plan':'productions/s/01_example/review/production_plan.yaml',
            'video_source':self.master,'audio_source':'productions/s/01_example/audio.wav',
            'srt_source':'productions/s/01_example/text.srt','segments':self.plan['visual_timeline'],
            'medical_review':'pending','full_listening':'pending'})
        # Relative source paths in the record use the same episode candidates base.
        args=['--series','s','--episode','01_example','--plan',str(self.root/'productions/s/01_example/review/production_plan.yaml'),
              '--master',str(self.root/self.master),'--review',str(self.root/'review.json')]
        shutil.copytree(REPO/'runtime/workbench/scripts',self.root/'scripts')
        self.assertEqual(run_tool(self.root,'package_review',args),0)
        updated=json.loads((self.root/"deliveries/s/manifest.json").read_text())
        self.assertEqual(next(e for e in updated['episodes'] if e.get('id')=='02_other')['custom_review'], 'pending')
        self.assertFalse(manifest_path.exists())
        self.assertFalse((self.publish/'审看记录.json').exists())
        self.assertTrue((self.root/'deliveries/s/01_example/审看记录.json').is_file())
        backups=list((self.root/'archive/deliveries/s/01_example').glob('*/publish/video.mp4'))
        self.assertEqual(len(backups),1)
        self.assertEqual(backups[0].read_bytes(),(self.root/self.master).read_bytes())
        self.assertEqual(run_tool(self.root, 'package_review', args), 0)
        verified_backups = list((self.root/'archive/deliveries/s/01_example').glob('*/publish/video.mp4'))
        self.assertEqual(len(verified_backups), 1)
        snapshot = verified_backups[0].parent.parent
        restored = self.root/'restored'
        self.assertEqual(run_tool(self.root, 'project_lifecycle', [
            'verify-rollback', '--workspace', str(self.root), '--snapshot', str(snapshot),
            '--restore-to', str(restored),
        ]), 0)
        self.assertEqual((restored/'publish/video.mp4').read_bytes(), (self.root/self.master).read_bytes())

    def test_incorrect_review_cannot_replace_delivery(self):
        before=(self.publish/'video.mp4').read_bytes()
        self.dump('review.json',{'episode':'02_other'})
        args=['--series','s','--episode','01_example','--plan',str(self.root/'productions/s/01_example/review/production_plan.yaml'),
              '--master',str(self.root/self.master),'--review',str(self.root/'review.json')]
        self.assertNotEqual(run_tool(self.root,'package_review',args,True),0)
        self.assertEqual((self.publish/'video.mp4').read_bytes(),before)

    def test_review_packager_does_not_mix_into_formal_v2_manifest(self):
        self.dump('publish/s/manifest.json',{'schema':'medical_video_series_delivery/v2','series_id':'s','episodes':[]})
        self.dump('review.json',{'episode':'01_example'})
        before=(self.root/'publish/s/manifest.json').read_bytes()
        args=['--series','s','--episode','01_example','--plan',str(self.root/'productions/s/01_example/review/production_plan.yaml'),
              '--master',str(self.root/self.master),'--review',str(self.root/'review.json')]
        self.assertNotEqual(run_tool(self.root,'package_review',args,True),0)
        self.assertEqual((self.root/'publish/s/manifest.json').read_bytes(),before)

    def _setup_paper_project_split_delivery(self, *, reviews=None, extra_debt=None, editorial_review='pending'):
        import hashlib
        sha = lambda b: hashlib.sha256(b).hexdigest()
        proj = self.root / 'productions/s/01_paper'
        pub = self.root / 'publish/s/01_paper'
        rec = self.root / 'deliveries/s/01_paper'
        for d in (proj / 'dist', proj / 'audio', proj / 'preproduction', proj / 'out', pub, rec):
            d.mkdir(parents=True, exist_ok=True)
        score_bytes = json.dumps({'duration': 4.0, 'cues': [{'start': 0.0, 'end': 4.0, 'text': '医学证据核验'}]}).encode()
        narration_bytes = json.dumps({'beats': [{'id': 'B1', 'text': '医学证据核验'}]}).encode()
        bundle_bytes = b'console.log("paper film");'
        voice_bytes = b'RIFF-voice-pcm'
        mix_bytes = b'RIFF-mix-pcm'
        video_bytes = b'MP4-paper-master-bytes'
        (proj / 'score.json').write_bytes(score_bytes)
        (proj / 'preproduction/narration.json').write_bytes(narration_bytes)
        (proj / 'dist/film.js').write_bytes(bundle_bytes)
        (proj / 'audio/narration-normalized.wav').write_bytes(voice_bytes)
        (proj / 'audio.wav').write_bytes(mix_bytes)
        master_file = proj / 'out/review-current.mp4'
        master_file.write_bytes(video_bytes)
        self.dump('productions/s/01_paper/project.json', {
            'schema': 'paper_project/v1',
            'series_id': 's',
            'episode_id': '01_paper',
            'score': 'score.json',
            'narration': 'preproduction/narration.json',
            'voice': 'audio/narration-normalized.wav',
            'audio': 'audio.wav',
        })
        self.dump('productions/s/01_paper/dist/build-receipt.json', {
            'inputs': {'score.json': sha(score_bytes)},
            'bundle_sha256': sha(bundle_bytes),
        })
        self.dump('productions/s/01_paper/audio/mix-receipt.json', {
            'voice_sha256': sha(voice_bytes),
            'score_sha256': sha(score_bytes),
            'audio_sha256': sha(mix_bytes),
        })
        self.dump('productions/s/01_paper/out/current.json', {
            'status': 'rendered',
            'path': str(master_file),
            'sha256': sha(video_bytes),
            'score_sha256': sha(score_bytes),
            'bundle_sha256': sha(bundle_bytes),
            'audio_sha256': sha(mix_bytes),
        })
        wb = yaml.safe_load((self.root / 'workbench.yaml').read_text())
        wb['series']['s'].setdefault('episodes', {})['01_paper'] = {
            'project': 'productions/s/01_paper',
            'entry': 'project.json',
        }
        self.dump('workbench.yaml', wb)

        # Split layout: video.mp4 & subtitles.srt ONLY in publish/, manifest/score/narration ONLY in deliveries/
        (pub / 'video.mp4').write_bytes(video_bytes)
        (pub / 'subtitles.srt').write_text('1\n00:00:00,000 --> 00:00:04,000\n医学证据核验\n', encoding='utf-8')
        (rec / 'score.json').write_bytes(score_bytes)
        (rec / 'narration.json').write_bytes(narration_bytes)
        manifest_file = rec / 'manifest.json'
        self.dump('deliveries/s/01_paper/manifest.json', {
            'schema': 'paper_review_delivery/v1',
            'series_id': 's',
            'episode_id': '01_paper',
            'delivery_layout': 'latest_only',
            'video': 'video.mp4',
            'sha256': sha(video_bytes),
            'score_sha256': sha(score_bytes),
            'bundle_sha256': sha(bundle_bytes),
            'audio_sha256': sha(mix_bytes),
            'reviews': reviews or {
                'technical': 'decoded_by_renderer',
                'visual': 'approved',
                'full_motion': 'needs_revision',
                'full_listening': 'pending',
                'medical': 'pending',
            },
            'quality_debt': list(extra_debt or [{'code': 'cover_pending', 'owner_stage': 'review-handoff'}]),
            'artifacts': {
                'video': 'video.mp4',
                'subtitles': 'subtitles.srt',
                'score': str(rec / 'score.json'),
                'narration_script': str(rec / 'narration.json'),
            },
            'publication_copy': {
                'editorial_review': editorial_review,
            },
        })
        self.dump('deliveries/s/01_paper.json', {
            'current': str(pub),
            'manifest': str(manifest_file),
            'layout': 'latest_only',
        })
        return master_file

    def test_paper_project_split_publish_and_deliveries_layout_preflight(self):
        master_file = self._setup_paper_project_split_delivery()
        self.assertFalse((self.root / 'deliveries/s/01_paper/video.mp4').exists())
        self.assertFalse((self.root / 'deliveries/s/01_paper/subtitles.srt').exists())
        res = preflight_native(
            self.root,
            's',
            '01_paper',
            'productions/s/01_paper/project.json',
            str(master_file),
        )
        self.assertEqual(res['status'], 'passed')
        self.assertEqual(res['publish_directory'], str((self.root / 'publish/s/01_paper').resolve()))
        debt_codes = {d.get('code') or f"{d.get('review')}:{d.get('status')}" for d in res['quality_debt']}
        self.assertIn('cover_pending', debt_codes)
        self.assertIn('full_motion:needs_revision', debt_codes)
        self.assertIn('medical:pending', debt_codes)
        self.assertIn('editorial_review:pending', debt_codes)
        self.assertNotIn('visual:approved', debt_codes)
        self.assertNotIn('technical:decoded_by_renderer', debt_codes)

    def test_paper_project_rejects_failed_review_and_empty_subtitles(self):
        master_file = self._setup_paper_project_split_delivery(
            reviews={'technical': 'decoded_by_renderer', 'medical': 'rejected'}
        )
        with self.assertRaisesRegex(ValueError, '未通过的审查项.*cover_pending.*medical'):
            preflight_native(
                self.root,
                's',
                '01_paper',
                'productions/s/01_paper/project.json',
                str(master_file),
            )

        master_file = self._setup_paper_project_split_delivery(
            reviews={'technical': 'decoded_by_renderer', 'medical': 'approved'},
            editorial_review='failed',
        )
        with self.assertRaisesRegex(ValueError, '文案审查未通过'):
            preflight_native(
                self.root,
                's',
                '01_paper',
                'productions/s/01_paper/project.json',
                str(master_file),
            )

    def test_video_plan_deliveries_manifest_resolves_publish_video_and_checks_failed_reviews(self):
        (self.root / 'publish/s/manifest.json').unlink()
        shutil.copyfile(self.ep / 'text.srt', self.publish / '字幕.srt')
        self.dump('deliveries/s/manifest.json', {
            'schema': 'medical_video_review_package/v1',
            'series_id': 's',
            'delivery_layout': 'latest_only',
            'episodes': [{'id': '01_example', 'source': self.master, 'video': 'video.mp4'}],
        })
        self.dump('deliveries/s/01_example/审看记录.json', {
            'episode': '01_example',
            'production_plan': 'productions/s/01_example/review/production_plan.yaml',
            'video_source': self.master,
            'audio_source': 'productions/s/01_example/audio.wav',
            'srt_source': 'productions/s/01_example/text.srt',
            'technical_qa': 'passed',
            'medical_review': 'pending',
        })
        res = self.check()
        self.assertEqual(res['status'], 'passed')
        review_debts = {d.get('review'): d.get('status') for d in res['quality_debt'] if 'review' in d}
        self.assertEqual(review_debts.get('medical_review'), 'pending')
        self.assertNotIn('technical_qa', review_debts)

        manifest_path = self.root / 'deliveries/s/manifest.json'
        manifest = json.loads(manifest_path.read_text())
        manifest['episodes'][0]['reviews'] = {'technical_qa': 'failed'}
        self.dump('deliveries/s/manifest.json', manifest)
        with self.assertRaisesRegex(ValueError, '未通过的审查项.*technical_qa'):
            self.check()
        del manifest['episodes'][0]['reviews']
        self.dump('deliveries/s/manifest.json', manifest)

        # Missing subtitles in latest_only deliveries layout must fail closed
        (self.publish / '字幕.srt').unlink()
        with self.assertRaisesRegex(ValueError, '缺少字幕文件'):
            self.check()
        shutil.copyfile(self.ep / 'text.srt', self.publish / '字幕.srt')

        # Failed medical_review must fail preflight
        self.dump('deliveries/s/01_example/审看记录.json', {
            'episode': '01_example',
            'production_plan': 'productions/s/01_example/review/production_plan.yaml',
            'medical_review': 'failed',
        })
        with self.assertRaisesRegex(ValueError, '未通过的审查项.*medical_review'):
            self.check()


if __name__=='__main__':unittest.main()
