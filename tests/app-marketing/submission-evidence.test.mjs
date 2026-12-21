import assert from 'node:assert/strict';
import { mkdirSync, writeFileSync, appendFileSync, mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
import test from 'node:test';
import { createHash } from 'node:crypto';
import { retiredAttempts, dailyEdition, captureSubmission } from '../../skills/app-marketing/scripts/submission-evidence.mjs';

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

function retired(t, daily=false) {
  const root=mkdtempSync(join(tmpdir(),'past-'));
  t.after(()=>rmSync(root,{recursive:true,force:true}));
  const folder=join(root,'marketing/submissions');
  mkdirSync(folder,{recursive:true});
  const path=join(folder,'old.jsonl');
  const identity={job:'cloud',slot:'2020-01-02.0710',effect:'old',acknowledged:null,
    host:daily?'api.indexnow.org':'www.directory.example',object:daily?'reader.example':'123',
    scope:daily?'indexnow.reader.example':'directory.listing.app'};
  const before=JSON.stringify({...identity,stage:'historical-review',
    urls:daily?['https://reader.example/today','https://reader.example/day/2020-01-01']:undefined})+'\n';
  const after={...identity,stage:'retired',retry:false,reason:'reviewed',
    decision:daily?'superseded-edition':'once-per-directory',
    evidenceSha256:createHash('sha256').update(before).digest('hex')};
  writeFileSync(path,before+JSON.stringify(after)+'\n');
  const held={old:{job:identity.job,slot:identity.slot,scopes:[identity.scope],in_progress:false}};
  return {root,path,held,identity,before,after};
}

test('retire pursuit only on matching inactive gate and unchanged evidence',t=>{
  const {root,path,held,before,after}=retired(t);
  assert.equal(retiredAttempts(root,held).length,1);
  for(const patch of [{job:'other'},{slot:'later'},{scopes:['unrelated']},{in_progress:true}])
    assert.equal(retiredAttempts(root,{old:{...held.old,...patch}}).length,0);
  assert.equal(retiredAttempts(root,{}).length,0);
  for(const patch of [{retry:true},{acknowledged:true},{object:'other'},{reason:''},{evidenceSha256:'stale'}]){
    writeFileSync(path,before+JSON.stringify({...after,...patch})+'\n');
    assert.equal(retiredAttempts(root,held).length,0);
  }
  writeFileSync(path,before+JSON.stringify(after)+'\n');
  appendFileSync(path,'{"stage":"new-evidence"}\n');
  assert.equal(retiredAttempts(root,held).length,0);
});
test('no repeat under a different directory action or job',async t=>{
  const {root,identity}=retired(t);
  const request=()=>assert.fail('made a request');
  const renamed={...info,...identity,job:'mac',host:'directory.example',effect:'other'};
  await assert.rejects(captureSubmission(root,started,renamed,request),/Retired/);
  await assert.rejects(captureSubmission(root,started,{...renamed,scope:'other'},request),/Retired/);
  await captureSubmission(root,started,{...renamed,scope:'other',object:'other'},()=>({
    url:'https://directory.example/api/form',status:200,text:async()=>''
  }));
});
test('only a genuinely new edition works, once across engines',async t=>{
  const {root,identity}=retired(t,true);
  const now=new Date();
  const yesterday=new Date(+now-86400000).toISOString().slice(0,10);
  const feed={time_zone:'UTC',current:{checked_at:now.toISOString(),url:'https://reader.example/today'},
    days:[{date:yesterday,url:'https://reader.example/day/'+yesterday}]};
  const edition=dailyEdition(feed,identity.object,'2020-01-01',now);
  assert.throws(()=>dailyEdition(feed,identity.object,yesterday,now));
  assert.throws(()=>dailyEdition({...feed,days:[]},identity.object,'2020-01-01',now));
  assert.throws(()=>dailyEdition(feed,identity.object,'2020-01-01',new Date(+now+86400000)));
  const input={job:'cloud',slot:'sample',...edition,editionFeed:feed};
  let calls=0;
  const run=urls=>{calls++;assert.deepEqual(urls,edition.urls);
    return {url:'https://api.indexnow.org/indexnow',status:202,text:async()=>''};};
  for(const patch of [{effect:'other'},{urls:['https://reader.example/day/2020-01-01']},
    {scope:'renamed',editionFeed:undefined},{job:'wrong'},{object:undefined}])
    await assert.rejects(captureSubmission(root,started,{...input,...patch},run));
  assert.equal(calls,0);
  await captureSubmission(root,started,input,run);
  await assert.rejects(captureSubmission(root,started,{...input,slot:'later'},run),/EEXIST/);
  assert.equal(calls,1);
});
test('preserve the public object and refuse private query strings',async t=>{
  const {capture,rows}=setup(t);
  await assert.rejects(capture(()=>assert.fail('request'),started,{...info,object:'https://reader.example/?private=value'}));
  await capture(()=>response(''),started,{...info,object:'https://reader.example/'});
  assert.equal(rows()[0].object,'https://reader.example');
});
test('a recognized receipt can never become unknown by adding a retirement',t=>{
  const {root,path,held,before,after}=retired(t);
  const record=JSON.parse(before);
  const evidence=JSON.stringify({...record,stage:'prepared'})+'\n';
  const mark=prior=>writeFileSync(path,prior+JSON.stringify({...after,
    evidenceSha256:createHash('sha256').update(prior).digest('hex')})+'\n');
  mark(evidence);
  assert.equal(retiredAttempts(root,held).length,1);
  mark(evidence+JSON.stringify({...record,stage:'body',providerOk:true})+'\n');
  assert.deepEqual(retiredAttempts(root,held),[]);
});
