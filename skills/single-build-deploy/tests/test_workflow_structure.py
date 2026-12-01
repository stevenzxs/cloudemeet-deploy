import json
from pathlib import Path
import re
import unittest
import yaml

REPO = Path(__file__).resolve().parents[3]
WORKFLOW = REPO / '.github' / 'workflows' / 'build-single.yml'

TARGETS = ['gateway', 'app-web', 'api', 'web', 'prosody', 'jicofo', 'jvb', 'electron', 'android']


class WorkflowStructureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = WORKFLOW.read_text(encoding='utf-8')
        cls.doc = yaml.safe_load(cls.text)

    def test_package_version_guard_accepts_single_service_patch_versions(self):
        script = (REPO / 'skills' / 'single-build-deploy' / 'scripts' / 'package.sh').read_text(encoding='utf-8')
        guard = next(line for line in script.splitlines() if 'Allocated display version required' in line)
        pattern = guard.split('=~ ', 1)[1].split(' ]]', 1)[0]
        for version in ('11248.0.1+r78', '11248.0.1+r78-patch.1'):
            self.assertRegex(version, pattern)
        for version in ('11248.0.1+r78-patch.0', '11248.0.1+r78-patch.10', '11248.0.1+r78-other'):
            self.assertNotRegex(version, pattern)

    def test_dispatch_inputs_complete(self):
        inputs = self.doc[True]['workflow_dispatch']['inputs']
        for name in ('base_revision', 'target', 'expected_tls_mode', 'expected_origin',
                     'architecture', 'publish_images'):
            self.assertIn(name, inputs, name)
        self.assertEqual(sorted(inputs['target']['options']), sorted(TARGETS))
        self.assertNotIn('jitsi-mgr', self.text)
        self.assertEqual(inputs['publish_images']['type'], 'boolean')
        self.assertIs(inputs['publish_images']['default'], False)

    def test_runtime_compose_matches_seven_service_contract_and_keeps_api_postgres(self):
        compose_path = REPO / 'config' / 'docker-compose.yml'
        compose = yaml.safe_load(compose_path.read_text(encoding='utf-8'))
        services = {'gateway', 'app-web', 'api', 'web', 'prosody', 'jicofo', 'jvb'}
        self.assertEqual(set(compose['services']), services | {'api-postgres'})
        self.assertNotIn('jitsi-mgr', compose['services'])
        self.assertIn('healthcheck', compose['services']['api-postgres'])
        self.assertEqual(compose['services']['api']['depends_on']['api-postgres']['condition'], 'service_healthy')
        self.assertNotIn('jitsi-mgr-postgres-data', compose.get('volumes', {}))

    def test_concurrency_guards_same_base(self):
        # The patch-number namespace is per base revision: all targets of the same
        # base must serialize, or two runs can derive the same patch number.
        concurrency = self.doc['concurrency']
        self.assertIn('inputs.base_revision', concurrency['group'])
        self.assertNotIn('inputs.target', concurrency['group'])
        self.assertIs(concurrency['cancel-in-progress'], False)

    def test_patch_numbering_and_base_evidence_precede_build(self):
        version = self.text.index('patch_release.py check-base')
        allocate = self.text.index('patch_release.py allocate')
        build = self.text.index('name: Build')
        self.assertLess(version, allocate)
        self.assertLess(allocate, build)

    def test_publish_jobs_gated_by_explicit_approval(self):
        for job in re.findall(r'if: [^\n]*publish_images[^\n]*', self.text):
            self.assertIn('inputs.publish_images', job)
        publish_indices = [i.start() for i in re.finditer(r'^  publish-', self.text, re.M)]
        self.assertTrue(publish_indices, 'expected publish jobs')
        for index in publish_indices:
            section = self.text[index:self.text.find('\n  build', index) if False else len(self.text)]
            self.assertIn('if:', section[:600])

    def test_client_checkout_derives_from_sources_lock_with_three_way_assertion(self):
        self.assertIn('sources.json', self.text)
        self.assertIn('request.sources', self.text)
        # No hardcoded 40-hex client commit in the workflow itself.
        self.assertIsNone(re.search(r'ref: [0-9a-f]{40}', self.text))

    def test_server_patch_source_is_resolved_from_github_main(self):
        self.assertNotIn('material_commit:', self.text)
        self.assertIn('test "$GITHUB_REF" = "refs/heads/main"', self.text)
        self.assertIn('git ls-remote', self.text)
        self.assertIn('refs/heads/main', self.text)
        self.assertIn('source_commit', self.text)
        self.assertNotIn('Read pinned source commit from the reviewed sources lock', self.text)

    def test_all_material_checkouts_use_workflow_commit(self):
        self.assertNotIn('inputs.material_commit', self.text)
        self.assertEqual(self.text.count('ref: ${{ github.sha }}'), 5)

    def test_no_legacy_or_shared_closure_references(self):
        self.assertNotIn('build-tools/', self.text)
        self.assertNotIn('revision-allocation.yml', self.text)

    def test_server_build_feeds_patch_record_to_package_script(self):
        self.assertIn('VERSION_RECORD', self.text)
        self.assertIn('patch-assignment.json', self.text)
        self.assertIn('skills/single-build-deploy/scripts/package.sh build', self.text)
        package = (REPO / 'skills' / 'single-build-deploy' / 'scripts' / 'package.sh').read_text(encoding='utf-8')
        self.assertIn('git -C "$destination" fetch --depth=1 "$url" "$commit"', package)
        self.assertIn('TARGET_SOURCE_COMMIT', package)
        self.assertIn("sources['services'][service]['commit']=os.environ['SOURCE_COMMIT']", package)
    def test_single_skill_does_not_reuse_other_skill_code(self):
        # Code remains self-contained; the single sanctioned data dependency is the
        # live joint revision counter owned by server-build-deploy.
        root = REPO / 'skills' / 'single-build-deploy'
        offenders = []
        for base in (root / 'tools', root / 'scripts'):
            for path in base.rglob('*'):
                if path.is_file() and path.suffix in ('.py', '.cjs', '.js', '.sh'):
                    content = path.read_text(encoding='utf-8', errors='replace')
                    for line in content.splitlines():
                        if (('full-build-deploy' in line or 'server-build-deploy' in line)
                                and 'version-policy.json' not in line
                                and 'FULL_CONFIG = ' not in line and not line.strip().startswith('#')):
                            offenders.append(f'{path.relative_to(root)}: {line.strip()[:80]}')
        self.assertEqual(offenders, [])


if __name__ == '__main__':
    unittest.main()
