const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
// The host-control block now lives in the jitsi-meet source (config.js tail).
function findWebConfig() {
  let directory = __dirname;
  while (directory !== path.dirname(directory)) {
    const candidate = path.join(directory, 'jitsi-meet', 'config.js');
    if (fs.existsSync(candidate)) return candidate;
    directory = path.dirname(directory);
  }
  throw new Error('jitsi-meet/config.js not found beside deployment workspace');
}
const source = fs.readFileSync(findWebConfig(), 'utf8');
const marker = '// CloudMeet product builds expose the transfer action by default.';
const start = source.indexOf(marker);
if (start === -1) throw new Error('host-control block missing from jitsi-meet/config.js');
const code = source.slice(start);
function run(config) {
  const context = { config };
  vm.runInNewContext(code, context);
  vm.runInNewContext(code, context);
  return config;
}
test('CloudMeet source default advertises transfer without an explicit flag', () => {
  assert.deepEqual(Array.from(run({}).customParticipantMenuButtons,
    button => button.id), ['cloudmeet-transfer-host']);
});

test('explicitly disabled deployment never advertises transfer', () => {
  assert.equal(run({ cloudmeetHostTransferEnabled: false }).customParticipantMenuButtons, undefined);
});

test('explicitly enabled deployment advertises transfer', () => {
  assert.deepEqual(Array.from(run({ cloudmeetHostTransferEnabled: true }).customParticipantMenuButtons,
    button => button.id), ['cloudmeet-transfer-host']);
});
test('enabled persistent config adds once and preserves unrelated actions', () => {
  const config = run({ cloudmeetHostTransferEnabled: true,
    customParticipantMenuButtons: [{ id: 'other' }] });
  assert.deepEqual(Array.from(config.customParticipantMenuButtons, b => b.id), ['other', 'cloudmeet-transfer-host']);
});
test('truthy strings do not enable the feature', () => {
  assert.equal(run({ cloudmeetHostTransferEnabled: 'true' }).customParticipantMenuButtons, undefined);
});
