'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const script=fs.readFileSync(__dirname+'/../public/preferences.js','utf8');let passed=0;
function start({stored=null,dark=false,reduce=false,blocked=false}={}){let saved=stored;const listeners={},media={};const context={document:{documentElement:{dataset:{}},querySelector:()=>({content:''})},localStorage:{getItem(){if(blocked)throw Error('blocked');return saved},setItem(k,v){if(blocked)throw Error('blocked');saved=v}},matchMedia(query){return media[query]={matches:query.includes('color-scheme')?dark:reduce,addEventListener(event,cb){this.changed=cb}}},CustomEvent:class{constructor(type,args){this.type=type;this.detail=args.detail}},window:{addEventListener(type,cb){listeners[type]=cb},dispatchEvent(){}}};vm.runInNewContext(script,context);return {api:context.window.ViVuPreferences,root:context.document.documentElement.dataset,media,storage:()=>saved,event:()=>listeners.storage({key:'vivuPreferences'}),replace:v=>saved=v}}
function check(name,fn){fn();passed++;console.log('PASS '+name)}
check('Default follows a light device',()=>assert.equal(start().root.theme,'light'));
check('Default follows a dark device',()=>assert.equal(start({dark:true}).root.theme,'dark'));
check('Explicit light overrides a dark device',()=>assert.equal(start({dark:true,stored:'{"theme":"light"}'}).root.theme,'light'));
check('Explicit dark survives reload',()=>{const c=start();c.api.set({theme:'dark'});assert.equal(start({stored:c.storage()}).root.theme,'dark')});
check('System theme reacts to device changes',()=>{const c=start();const m=c.media['(prefers-color-scheme: dark)'];m.matches=true;m.changed();assert.equal(c.root.theme,'dark')});
check('Motion is enabled without reduced-motion',()=>assert.equal(start().root.motion,'on'));
check('User can disable motion and persist it',()=>{const c=start();c.api.set({motion:false});assert.equal(c.root.motion,'off');assert.equal(start({stored:c.storage()}).root.motion,'off')});
check('Reduced-motion takes precedence',()=>{const c=start({reduce:true});c.api.set({motion:true});assert.equal(c.root.motion,'off')});
check('Device motion changes are applied',()=>{const c=start();const m=c.media['(prefers-reduced-motion: reduce)'];m.matches=true;m.changed();assert.equal(c.root.motion,'off')});
check('Corrupted preferences recover safely',()=>assert.equal(start({stored:'{broken'}).root.theme,'light'));
check('Blocked storage still permits settings',()=>{const c=start({blocked:true});c.api.set({theme:'dark'});assert.equal(c.root.theme,'dark')});
check('Other tabs receive updated settings',()=>{const c=start();c.replace('{"theme":"dark","motion":false}');c.event();assert.equal(c.root.theme,'dark');assert.equal(c.root.motion,'off')});
check('Invalid values fall back to supported options',()=>{const c=start();c.api.set({theme:'purple',motion:'yes'});assert.equal(c.api.get().theme,'system');assert.equal(c.api.get().motion,true)});
check('Getting preferences cannot mutate saved state',()=>{const c=start();const snapshot=c.api.get();snapshot.theme='dark';assert.equal(c.api.get().theme,'system')});
check('Payment defaults to cash',()=>assert.equal(start().api.get().payment,'cash'));
check('Preferred online payment persists',()=>{const c=start();c.api.set({payment:'bank'});assert.equal(start({stored:c.storage()}).api.get().payment,'bank')});
check('Invalid payment never reaches checkout',()=>{const c=start();c.api.set({payment:'invalid'});assert.equal(c.api.get().payment,'cash')});
console.log(passed+' preference checks passed');
