import json
import sys
from pathlib import Path
import re
import unittest

import yaml

REPO = Path(__file__).resolve().parents[3]
SKILL = REPO / 'skills' / 'server-build-deploy'
WORKFLOW = REPO / '.github' / 'workflows' / 'build-server.yml'

SERVICES = ['gateway', 'app-web', 'api', 'jitsi-mgr', 'web', 'prosody', 'jicofo', 'jvb']


class ServerWorkflowStructureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = WORKFLOW.read_text(encoding='utf-8')
        cls.doc = yaml.safe_load(cls.text)

    def test_dispatch_only_inputs_complete(self):
        triggers = self.doc[True]
        self.assertIn('workflow_dispatch', triggers)
        self.assertNotIn('pull_request', triggers)
        self.assertNotIn('push', triggers)
        inputs = triggers['workflow_dispatch']['inputs']
        for name in ('expected_tls_mode', 'expected_origin', 'material_commit', 'architecture', 'publish_images'):
            self.assertIn(name, inputs, name)
        self.assertEqual(sorted(inputs['expected_tls_mode']['options']), ['caddy-public-acme', 'private-ca'])
        self.assertEqual(inputs['expected_tls_mode']['default'], 'private-ca')
        self.assertEqual(sorted(inputs['architecture']['options']), ['amd64', 'arm64'])
        self.assertEqual(inputs['publish_images']['type'], 'boolean')
        self.assertIs(inputs['publish_images']['default'], False)

    def test_tls_contract_has_server_owned_client_config(self):
        sys.path.insert(0, str(SKILL / 'tools'))
        try:
            from tls_contract import parse, validate
        finally:
            sys.path.pop(0)

        config_path = SKILL / 'config' / 'client.env'
        self.assertTrue(config_path.is_file(), 'missing server-owned TLS contract config')
        config = parse(config_path.read_text(encoding='utf-8'))
        public = validate(config, 'caddy-public-acme', 'https://cloudmeet.example.com')
        private = validate(config, 'private-ca', 'https://cloudmeet.example.com')
        self.assertIsNone(public['client_ca_file'])
        self.assertEqual(private['client_ca_file'], 'client-ca.crt')

    def test_version_job_allocates_server_scope_and_propagates_approval(self):
        jobs = self.text.split('\njobs:\n')[1]
        self.assertRegex(jobs, r'version:\n    permissions:\n      contents: write\n    uses: \./\.github/workflows/allocate-server-revision\.yml')
        self.assertIn("scope: '[\"server\"]'", jobs)
        self.assertIn('expected_tls_mode: ${{ inputs.expected_tls_mode }}', jobs)
        self.assertIn('expected_origin: ${{ inputs.expected_origin }}', jobs)

    def test_build_matrix_covers_all_services(self):
        build = self.doc['jobs']['build']
        self.assertEqual(sorted(build['strategy']['matrix']['service']), sorted(SERVICES))
        self.assertIn('ubuntu-24.04-arm', self.text)
        self.assertIn('build-service.sh', self.text)

    def test_source_pins_derive_from_sources_lock(self):
        sources = json.loads((SKILL / 'sources.json').read_text(encoding='utf-8'))
        self.assertEqual(sorted(sources['services']), sorted(SERVICES))
        for entry in sources['services'].values():
            self.assertRegex(entry['commit'], r'^[0-9a-f]{40}$')
        self.assertEqual(sources['services']['web']['commit'], '7f2927d280bf2c9447186acd58d1e0a599f65f64')
        self.assertEqual(sources['services']['api']['commit'], 'e2e09202abbc99e93e03830a31a904eac7e70c85')
        self.assertEqual(sources['services']['prosody']['commit'], '41b9919daf1e1df3ea6fe900dc5bed38270c0585')
        self.assertIn(".services[\"${{ matrix.service }}\"]", self.text)
        self.assertIn('Assert checkout matches source lock', self.text)
        lifecycle = sources['lifecycle']
        self.assertEqual(lifecycle['repository'], 'https://github.com/jitsi/docker-jitsi-meet.git')
        self.assertIn(lifecycle['commit'], self.text)

    def test_publish_gated_and_sync_upload(self):
        self.assertIn('if: inputs.publish_images', self.text)
        publish = self.text[self.text.index('  publish:'):]
        self.assertIn('packages: write', publish)
        self.assertIn('ghcr.io/stevenzxs/cloudmeet-${service}', publish.replace('-${service}', '-${service}'))
        self.assertIn('GH_REPO', publish)
        self.assertIn('--draft', publish)
        self.assertIn('--latest=false', publish)
        self.assertIn('gh release upload', publish)
        self.assertNotIn('assets=$(gh release view', publish)
        self.assertIn('--draft=false', publish)
        self.assertIn('NOT_DEPLOYED', publish)
        self.assertLess(publish.index('gh release create'), publish.index('gh release upload'))
        self.assertLess(publish.index('gh release upload'), publish.index('gh release edit'))

    def test_publish_verifies_archive_digests_before_push(self):
        publish = self.text[self.text.index('  publish:'):]
        self.assertIn('Archive digest mismatch', publish)
        self.assertLess(publish.index('Archive digest mismatch'), publish.index('docker push'))

    def test_no_legacy_closure_references(self):
        self.assertNotIn('build-tools/', self.text)
        self.assertNotIn('skills/full-build-deploy/scripts/package.sh', self.text)

    def test_material_identity_check_expands_github_sha(self):
        # Run 45988672971: single-quoted '$GITHUB_SHA' compared literally and
        # always failed; the variable must be expanded (double quotes).
        self.assertNotIn("'$GITHUB_SHA'", self.text)
        self.assertIn('"$GITHUB_SHA"', self.text)

    def test_maven_builds_route_through_tencent_mirror(self):
        # Central 429-throttles CI runners (run 45989299222 api job).
        script = (SKILL / 'tools' / 'build-service.sh').read_text(encoding='utf-8')
        self.assertIn('mirrors.cloud.tencent.com', script)
        self.assertIn('mirrorOf>central<', script)

    def test_lifecycle_ref_is_literal_not_fromjson(self):
        # fromJSON('2768…') is parsed as a number and breaks the workflow template.
        self.assertIsNone(re.search(r"fromJSON\('[^']*[0-9a-f]{40}[^']*'\)", self.text))

    def test_installable_release_templates_exist_and_define_eight_services(self):
        compose_path = SKILL / 'templates' / 'compose.yaml'
        env_path = SKILL / 'templates' / '.env.example'
        caddy_paths = [SKILL / 'templates' / 'Caddyfile.public-acme', SKILL / 'templates' / 'Caddyfile.private-ca']
        install_path = SKILL / 'INSTALL.md'
        image_dockerfile = SKILL / 'docker' / 'jitsi-mgr.Dockerfile'
        for path in (compose_path, env_path, *caddy_paths, install_path, image_dockerfile):
            self.assertTrue(path.is_file(), f'missing release input: {path}')

        compose = yaml.safe_load(compose_path.read_text(encoding='utf-8'))
        self.assertEqual(sorted(compose['services']), sorted((*SERVICES, 'postgres', 'api-postgres')))
        image_services = set()
        for name, service in compose['services'].items():
            self.assertNotIn('build', service)
            if 'image' in service:
                if name in SERVICES:
                    image_services.add(name)
                    self.assertRegex(service['image'], r'\$\{IMAGE_[A-Z_]+:\?required\}')
                else:
                    self.assertRegex(service['image'], r'^postgres:\d+\.\d+(?:\.\d+)?@sha256:[0-9a-f]{64}$')
        self.assertEqual(image_services, set(SERVICES))
        postgres = compose['services']['postgres']
        self.assertEqual(postgres['environment']['POSTGRES_DB'], 'jitsi_mgr')
        self.assertEqual(postgres['environment']['POSTGRES_USER'], 'jitsi_mgr')
        self.assertEqual(postgres['environment']['POSTGRES_PASSWORD'], '${JITSI_MGR_DB_PASSWORD:?generate a unique secret}')
        self.assertTrue(any(v.startswith('jitsi-mgr-postgres-data:') for v in postgres['volumes']))
        self.assertIn('jitsi-mgr-postgres-data', compose['volumes'])
        self.assertIn('healthcheck', postgres)
        api_postgres = compose['services']['api-postgres']
        self.assertEqual(api_postgres['environment']['POSTGRES_DB'], 'jitsi_meet')
        self.assertEqual(api_postgres['environment']['POSTGRES_USER'], 'jitsi_meet')
        self.assertEqual(api_postgres['environment']['POSTGRES_PASSWORD'], '${API_POSTGRES_PASSWORD:?generate a unique secret}')
        self.assertTrue(any(v.startswith('api-postgres-data:') for v in api_postgres['volumes']))
        self.assertIn('api-postgres-data', compose['volumes'])
        self.assertIn('healthcheck', api_postgres)
        api = compose['services']['api']
        self.assertEqual(api['environment']['JITSI_MEET_DB_URL'], 'jdbc:postgresql://api-postgres:5432/jitsi_meet')
        self.assertEqual(api['environment']['JITSI_MEET_DB_USERNAME'], 'jitsi_meet')
        self.assertEqual(api['environment']['JITSI_MEET_DB_PASSWORD'], '${API_POSTGRES_PASSWORD:?generate a unique secret}')
        self.assertEqual(api['depends_on']['api-postgres']['condition'], 'service_healthy')
        manager = compose['services']['jitsi-mgr']
        self.assertEqual(manager['environment']['SPRING_DATASOURCE_URL'], 'jdbc:postgresql://postgres:5432/jitsi_mgr')
        self.assertEqual(manager['environment']['SPRING_DATASOURCE_DRIVER_CLASS_NAME'], 'org.postgresql.Driver')
        self.assertEqual(manager['environment']['SPRING_JPA_DATABASE_PLATFORM'], 'org.hibernate.dialect.PostgreSQLDialect')
        self.assertEqual(manager['depends_on']['postgres']['condition'], 'service_healthy')
        self.assertIn('./artifacts/jitsi-mgr-ui:/jitsi-mgr-ui:ro', compose['services']['gateway']['volumes'])
        for path in caddy_paths:
            caddy = path.read_text(encoding='utf-8')
            self.assertIn('root * /jitsi-mgr-ui', caddy)
            self.assertIn('reverse_proxy jitsi-mgr:8080', caddy)
        self.assertIn('tls internal', caddy_paths[1].read_text(encoding='utf-8'))
        for path in caddy_paths:
            caddy = path.read_text(encoding='utf-8')
            self.assertIn('https://gateway:9443', caddy)
            self.assertIn('tls internal', caddy)
            self.assertIn('reverse_proxy api:9000', caddy)
        prosody = compose['services']['prosody']
        self.assertEqual(prosody['environment']['CLOUDMEET_HOST_CONTROL_CA'], '/host-control/caddy-root.crt')
        self.assertEqual(prosody['environment']['XMPP_MUC_MODULES'], 'muc_host_transfer')
        self.assertEqual(prosody['environment']['HOST_ROLE_CHECK_SECRET'], '${JITSI_ROLE_CHECK_SECRET:?generate a unique secret}')
        self.assertEqual(prosody['environment']['HOST_TRANSFER_ENABLED'], 'true')
        self.assertEqual(prosody['environment']['HOST_RECLAIM_ENABLED'], 'true')
        self.assertEqual(prosody['environment']['HOST_TRANSFER_ADMIN_RECOVERY_ENABLED'], 'false')
        for key, path in {
            'HOST_ROLE_CHECK_URL': '/check',
            'HOST_TRANSFER_URL': '/rotate',
            'HOST_TRANSFER_COMPLETE_URL': '/complete',
            'HOST_TRANSFER_STATUS_URL': '/status',
            'HOST_TRANSFER_REBIND_URL': '/rebind',
            'HOST_TRANSFER_CLAIM_URL': '/claim',
            'HOST_RECLAIM_URL': '/reclaim',
        }.items():
            self.assertEqual(prosody['environment'][key], f'https://gateway:9443/internal/host-role/v1{path}')
        workspace = next(parent for parent in REPO.parents if (parent / 'jitsi-meet-prosody').is_dir())
        prosody_template = (workspace / 'jitsi-meet-prosody' / 'docker' / 'prosody' / 'rootfs'
                           / 'defaults' / 'conf.d' / 'jitsi-meet.cfg.lua').read_text(encoding='utf-8')
        for option in ('host_transfer_enabled', 'host_reclaim_enabled', 'host_transfer_admin_recovery_enabled',
                       'host_role_check_secret', 'host_role_check_url', 'host_transfer_participant_domain',
                       'host_transfer_url', 'host_transfer_complete_url', 'host_transfer_status_url',
                       'host_transfer_rebind_url', 'host_transfer_claim_url', 'host_reclaim_url'):
            self.assertIn(option, prosody_template)
        self.assertIn('default "false" | toBool', prosody_template)
        self.assertIn('HOST_TRANSFER_ADMIN_RECOVERY_ENABLED', prosody_template)
        self.assertLess(prosody_template.index('Component "{{ $XMPP_MUC_DOMAIN }}" "muc"'),
                        prosody_template.index('host_transfer_enabled ='))
        ca_mount = next(v for v in prosody['volumes'] if isinstance(v, dict) and v.get('target') == '/host-control/caddy-root.crt')
        self.assertEqual(ca_mount['source'], './data/host-control/caddy-root.crt')
        self.assertTrue(ca_mount['read_only'])
        self.assertFalse(ca_mount['bind']['create_host_path'])

        config = env_path.read_text(encoding='utf-8')
        self.assertNotRegex(config, r'(?im)^(?:\w*(?:PASSWORD|SECRET|TOKEN|PRIVATE_KEY)\w*)=(?!REPLACE_WITH_RANDOM_SECRET$).+\S')
        self.assertRegex(config, r'(?m)^JITSI_MGR_DB_PASSWORD=\s*$')
        self.assertRegex(config, r'(?m)^API_POSTGRES_PASSWORD=REPLACE_WITH_RANDOM_SECRET$')
        docs = install_path.read_text(encoding='utf-8')
        self.assertIn('origin', docs.lower())
        self.assertIn('TLS', docs)
        self.assertIn('secret', docs.lower())
        self.assertIn('docker cp', docs)
        self.assertIn('root.crt', docs)
        self.assertIn('chmod 0644', docs)
        self.assertIn('JITSI_MGR_DB_PASSWORD', docs)
        self.assertIn('API_POSTGRES_PASSWORD', docs)
        self.assertIn('api-postgres-data', docs)
        self.assertLess(docs.index('docker compose -f compose.yaml up -d gateway'), docs.index('docker cp'))
        self.assertLess(docs.index('docker cp'), docs.index('up -d prosody'))

    def test_deploy_compose_uses_the_same_postgres_only_api_contract(self):
        compose = yaml.safe_load((REPO / 'config' / 'docker-compose.yml').read_text(encoding='utf-8'))
        web = compose['services']['web']
        self.assertEqual(web['environment']['PUBLIC_URL'], '${PUBLIC_URL:?required}')
        self.assertEqual(web['environment']['XMPP_BOSH_URL_BASE'], 'http://prosody:5280')
        api = compose['services']['api']
        self.assertEqual(api['environment']['JITSI_MEET_DB_URL'], 'jdbc:postgresql://api-postgres:5432/jitsi_meet')
        self.assertEqual(api['environment']['JITSI_MEET_DB_USERNAME'], 'jitsi_meet')
        self.assertEqual(api['environment']['JITSI_MEET_DB_PASSWORD'], '${API_POSTGRES_PASSWORD:?generate a unique secret}')
        self.assertEqual(api['depends_on']['api-postgres']['condition'], 'service_healthy')
        api_postgres = compose['services']['api-postgres']
        self.assertEqual(api_postgres['environment']['POSTGRES_DB'], 'jitsi_meet')
        self.assertEqual(api_postgres['environment']['POSTGRES_USER'], 'jitsi_meet')
        self.assertEqual(api_postgres['environment']['POSTGRES_PASSWORD'], '${API_POSTGRES_PASSWORD:?generate a unique secret}')
        self.assertTrue(any(v.startswith('api-postgres-data:') for v in api_postgres['volumes']))
        self.assertIn('api-postgres-data', compose['volumes'])
        self.assertIn('healthcheck', api_postgres)

    def test_caddy_handle_blocks_open_on_their_own_line(self):
        for path in (
            SKILL / 'templates' / 'Caddyfile.public-acme',
            SKILL / 'templates' / 'Caddyfile.private-ca',
        ):
            with self.subTest(path=path.name):
                for number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), start=1):
                    self.assertNotRegex(
                        line,
                        r'^\s*handle\s+\{\s+\S',
                        f'{path.name}:{number} has a directive on the handle opening line',
                    )

    def test_jitsi_mgr_backend_is_eighth_image_and_ui_remains_static(self):
        script = (SKILL / 'tools' / 'build-service.sh').read_text(encoding='utf-8')
        publish = self.text[self.text.index('  publish:'):]
        self.assertIn('jitsi-mgr.Dockerfile', script)
        self.assertIn('jitsi-mgr-ui.tar.gz', script)
        self.assertIn('for service in gateway app-web api web prosody jicofo jvb jitsi-mgr; do', publish)
        self.assertIn('jitsi-mgr-ui.tar.gz', publish)
        self.assertIn("images[$service]=", publish)
        dockerfile = (SKILL / 'docker' / 'jitsi-mgr.Dockerfile').read_text(encoding='utf-8')
        self.assertIn('cp "${filtered[0]}" "$context/backend/jitsi-mgr.jar"', script)
        self.assertIn('COPY backend/jitsi-mgr.jar', dockerfile)
        self.assertNotIn('frontend', dockerfile)

    def test_release_stages_install_assets_before_checksums(self):
        publish = self.text[self.text.index('  publish:'):]
        for asset in ('compose.yaml', '.env.example', 'Caddyfile.public-acme', 'Caddyfile.private-ca', 'jitsi-mgr-ui.tar.gz', 'INSTALL.md'):
            self.assertIn(asset, publish)
        self.assertLess(publish.index('INSTALL.md'), publish.index('find . -maxdepth 1 -type f ! -name SHA256SUMS'))
        self.assertIn('images.json', publish)
        self.assertIn('actions/checkout@', self.text[self.text.index('  publish:'):])
        self.assertIn("len(images) != 8", publish)

    def test_hidden_env_template_is_manifested_and_uploaded(self):
        publish = self.text[self.text.index('  publish:'):]
        self.assertIn('find . -maxdepth 1 -type f ! -name SHA256SUMS', publish)
        self.assertIn('find "$release_dir" -maxdepth 1 -type f -print0', publish)
        self.assertIn('gh release upload "$tag" "${release_assets[@]}"', publish)
        self.assertIn('templates/.env.example "$release_dir/default.env.example"', publish)
        self.assertIn('default.env.example', publish)
        self.assertNotIn('"$release_dir"/.env.example', publish)
        install = (SKILL / 'INSTALL.md').read_text(encoding='utf-8')
        self.assertIn('cp default.env.example .env', install)

    def test_publish_rejects_incomplete_install_bundle_before_release(self):
        publish = self.text[self.text.index('  publish:'):]
        required_assets = [
            'compose.yaml', 'default.env.example', 'Caddyfile.public-acme',
            'Caddyfile.private-ca', 'INSTALL.md', 'images.json', 'jitsi-mgr-ui.tar.gz',
        ]
        for asset in required_assets:
            self.assertIn(asset, publish)
        self.assertIn('required_assets+=("${service}-build-evidence.json")', publish)
        self.assertIn('for asset in "${required_assets[@]}"; do', publish)
        self.assertIn('Missing required release asset: $asset', publish)
        self.assertIn('sha256sum --check SHA256SUMS', publish)
        self.assertLess(publish.index('sha256sum --check SHA256SUMS'), publish.index('gh release create'))
        workflow_required = publish.index('for asset in "${required_assets[@]}"; do')
        self.assertLess(workflow_required, publish.index('gh release create'))

if __name__ == '__main__':
    unittest.main()
