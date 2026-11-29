const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
// The host-control block now lives in the jitsi-meet source (config.js tail).
const source = fs.readFileSync(path.join(__dirname, '../../jitsi-meet/config.js'), 'utf8');
const marker = '// Append to the persistent Jitsi /config/custom-config.js';
const start = source.indexOf(marker);
if (start === -1) throw new Error('host-control block missing from jitsi-meet/config.js');
const code = source.slice(start);
function run(config) {
  const context = { config };
  vm.runInNewContext(code, context);
  vm.runInNewContext(code, context);
  return config;
}
test('disabled deployment never advertises transfer', () => {
  assert.equal(run({}).customParticipantMenuButtons, undefined);
});
test('enabled persistent config adds once and preserves unrelated actions', () => {
  const config = run({ cloudmeetHostTransferEnabled: true,
    customParticipantMenuButtons: [{ id: 'other' }] });
  assert.deepEqual(Array.from(config.customParticipantMenuButtons, b => b.id), ['other', 'cloudmeet-transfer-host']);
});
test('truthy strings do not enable the feature', () => {
  assert.equal(run({ cloudmeetHostTransferEnabled: 'true' }).customParticipantMenuButtons, undefined);
});
