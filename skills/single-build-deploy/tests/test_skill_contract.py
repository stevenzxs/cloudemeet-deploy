from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[3]
SKILL_DIR = ROOT / 'skills' / 'single-build-deploy'
SKILL = SKILL_DIR / 'SKILL.md'
WORKFLOW = ROOT / '.github' / 'workflows' / 'build-single.yml'


class SkillContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = SKILL.read_text(encoding='utf-8')
        cls.workflow = WORKFLOW.read_text(encoding='utf-8')

    def test_skill_identity_and_server_only_scope(self):
        self.assertIn('name: cloudmeet-single-build-deploy', self.text)
        for service in ('gateway', 'app-web', 'api', 'web', 'prosody', 'jicofo', 'jvb'):
            self.assertIn(service, self.text)
        self.assertIn('适用于七个服务', self.text)
        self.assertNotIn('jitsi-mgr', self.text)
        self.assertIn('GitHub', self.text)
        self.assertIn('main', self.text)

    def test_workflow_inputs_and_request_authorization(self):
        for key in ('base_revision', 'target', 'expected_tls_mode', 'expected_origin',
                    'architecture', 'publish_images'):
            self.assertIn(key, self.workflow)
            self.assertIn(key, self.text)
        self.assertIn('不再二次确认', self.text)
        self.assertNotIn('material_commit', self.text)

    def test_deployment_is_digest_pinned_and_target_scoped(self):
        for term in ('digest', 'SSH profile', 'Compose', 'architecture',
                     'target service', 'health check'):
            self.assertIn(term, self.text)

    def test_build_workflow_references_are_present(self):
        for path in ('scripts/package.sh', 'tools/patch_release.py', 'tools/origin_contract.py',
                     'tools/tls_contract.py', 'tools/clients/build-clients.cjs',
                     'tools/maven-route.py', 'sources.json', 'config/client.env',
                     'config/client-ca.crt'):
            self.assertTrue((SKILL_DIR / path).is_file(), path)

    def test_generated_output_paths_are_not_required_in_git(self):
        self.assertIn('output/${{ inputs.target }}', self.workflow)

    def test_skill_keeps_deployment_scope_minimal(self):
        self.assertNotIn('database', self.text.lower())
        self.assertNotIn('release-r', self.text)
        self.assertNotIn('historical compose', self.text.lower())
        self.assertIn('expected_origin', self.text)
        self.assertIn('architecture', self.text)


if __name__ == '__main__':
    unittest.main()
