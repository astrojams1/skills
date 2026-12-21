import assert from 'node:assert/strict';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
import test from 'node:test';
import { captureSubmission } from '../../skills/app-marketing/scripts/submission-evidence.mjs';

const info = {job:'sample',slot:'2026-01-01.0000',effect:'sample-form',scope:'listing.example',
              host:'tapbookapps.com',contact:'external',endpoint:'/api/form'};
const started = {status:'started',expires:'2099-01-01T00:00:00Z'};
function setup(t) {
  const root = mkdtempSync(join(tmpdir(), 'submission-'));
  t.after(() => rmSync(root, {recursive:true, force:true}));
  const file = join(root,'marketing/submissions/sample-form.jsonl');
  const capture = (f, begin=started, data=info) => captureSubmission(root, begin, data, f);
  const rows = () => readFileSync(file, 'utf8').trim().split('\n').map(JSON.parse);
  return {capture,rows};
}
const response = text => ({url:()=> 'https://tapbookapps.com/api/form?secret=sensitive',
  request:()=>({method:()=> 'POST'}),status:()=>200,text:async()=>text});

test('hold, mixed identity or unsafe path stops before the original request',async t=>{
  const {capture}=setup(t);let calls=0;
  for(const begin of [{status:'reconcile'},{...started,effect:'wrong'}, {status:'started'},
    {...started,expires:'2000-01-01'}, {...started,handoff_by:'2000-01-01'}])
    await assert.rejects(capture(()=>calls++,begin));
  await assert.rejects(capture(()=>calls++,undefined,{...info,effect:'../wrong'}));
  assert.equal(calls,0);
});
test('keep the reference and HTTP evidence even if the browser closes, without sensitive fields',async t=>{
  const {capture,rows}=setup(t);
  await capture(()=>response('{"ok":true,"ref":"TB-123A","private":"sensitive"}'));
  assert.equal(rows()[1].status,200);
  assert.equal(rows()[2].receipt,'TB-123A');
  assert.equal(rows()[2].providerOk,true);
  assert.ok(!JSON.stringify(rows()).includes('sensitive'));
  await assert.rejects(capture(()=>assert.fail('second attempt')),/EEXIST/);
});
for(const [name,body] of [['empty',''],['markup','<html>generic</html>'],['text','other'],['json','{"ref":"private"}']]){
  test('HTTP 200 with '+name+' is transport evidence only',async t=>{
    const {capture,rows}=setup(t);
    await capture(()=>response(body));
    assert.equal(rows()[2].format,name);
    assert.equal(rows()[2].receipt,null);
    assert.ok(!JSON.stringify(rows()).includes('private'));
  });
}
test('a stopped call leaves a durable marker and never retries',async t=>{
  const {capture,rows}=setup(t);let calls=0;
  await assert.rejects(capture(()=>{calls++;throw new DOMException('sensitive','TimeoutError')}));
  assert.deepEqual(rows().map(r=>r.stage),['prepared','no-response']);
  assert.equal(calls,1);
});
test('a failed body read leaves the HTTP status',async t=>{
  const {capture,rows}=setup(t);
  await assert.rejects(capture(()=>({...response(''),text:async()=>{throw Error('broken body')}})));
  assert.deepEqual(rows().map(r=>r.stage),['prepared','response','unreadable']);
});
test('redirect and wrong host never supply a receipt',async t=>{
  const {capture,rows}=setup(t);
  await assert.rejects(capture(()=>({...response(''),url:'https://other.example/'})));
  assert.equal(rows().at(-1).stage,'unmatched');
});

test('a different POST on the same host cannot supply evidence',async t=>{
  const {capture,rows}=setup(t);
  await assert.rejects(capture(()=>({...response(''),url:'https://tapbookapps.com/other'})));
  assert.equal(rows().at(-1).stage,'unmatched');
});
test('record a negative form response without the server message',async t=>{
  const {capture,rows}=setup(t);
  await capture(()=>response('{"ok":false,"error":"private"}'));
  assert.equal(rows()[2].providerOk,false);
  assert.ok(!JSON.stringify(rows()).includes('private'));
});
test('IndexNow records an empty 202 for exactly the notified host scope',async t=>{
  const {capture,rows}=setup(t);
  await capture(()=>({
    url:'https://api.indexnow.org/indexnow',status:202,text:async()=>''
  }),started,{...info,host:'api.indexnow.org',endpoint:'/indexnow',scope:'indexnow.reader.example',contact:'none'});
  assert.equal(rows()[1].status,202);
  assert.ok(rows().every(r=>r.scope==='indexnow.reader.example'));
  assert.equal(rows()[2].format,'empty');
});
