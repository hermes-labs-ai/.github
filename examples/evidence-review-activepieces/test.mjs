// Run with node --test test.mjs. All responses are local fixtures.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';

const file = new URL('./incident-handoff.json', import.meta.url);
const first = JSON.parse(readFileSync(file)).flows[0].trigger.nextAction;
const second = first.nextAction;
const last = second.nextAction;
const load = async step => (await import('data:text/javascript,' +
  encodeURIComponent(step.settings.sourceCode.code))).code;
const start = await load(first);
const check = await load(second);
const finish = await load(last);
const flags = first.settings.input;
const message = (status, missing) => ({
  jsonrpc: '2.0', id: 1, result: { structuredContent: { status, missing } },
});

test('only four validated fields reach the fixed endpoint', async t => {
  const request = await start({ ...flags, extra: 'ignored' });
  t.mock.method(globalThis, 'fetch', async (url, options) => {
    assert.equal(url, 'https://hermes-labs.ai/api/mcp');
    assert.equal(options.redirect, 'error');
    assert.deepEqual(JSON.parse(options.body), {
      jsonrpc: '2.0', id: 1, method: 'tools/call',
      params: { name: 'check_evidence_review_brief', arguments: {
        system_identified: true, expected_behavior_described: true,
        observed_behavior_described: false, evidence: 'none',
      } },
    });
    return Response.json(message('checklist_ready', []));
  });
  assert.equal((await finish(await check({ request }))).status, 'checklist_ready');
  await assert.rejects(start({ ...flags, evidence: 'log text' }));
  await assert.rejects(start({ ...flags, system_identified: 'maybe' }));
});

test('restricted evidence goes to the record owner', async () => {
  const reply = message('details_needed', [{ field: 'evidence', next_step: 'Redact.' }]);
  const output = await finish({ body: 'event: message\r\ndata: ' + JSON.stringify(reply) + '\r\n\r\n' });
  assert.deepEqual(output.tasks, [{ owner: 'Record owner', task: 'Redact.' }]);
});

test('stop on service errors, missing data or contradictory status', async t => {
  t.mock.method(globalThis, 'fetch', async () => new Response('', { status: 503 }));
  await assert.rejects(check({ request: await start(flags) }));
  for (const body of ['invalid', {}, message('details_needed', []),
    message('checklist_ready', [{}]), message('details_needed', [{ field: 'bogus' }])]) {
    await assert.rejects(finish({ body }));
  }
});
