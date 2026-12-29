// Offline tests of the actual embedded app's data sync code. Synthetic data never enters lotto-data.json.
const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
const source=fs.readFileSync(require('node:path').join(__dirname,'../index.html'),'utf8').match(/<script>([\s\S]+)<\/script>/)[1];
new vm.Script(source); // syntax check for complete app
const seed=JSON.parse(source.match(/const EMBEDDED=(\[.*?\]);/)[1]);
const elements=new Map();
const $=id=>{if(!elements.has(id)) elements.set(id,{});return elements.get(id)};
const context=vm.createContext({console,$,Date,JSON,Math,Number,Array,Set,EMBEDDED:seed, data:seed, verified:seed.length,results:[],resultRound:0,
  header(){},renderStats(){},renderHistory(){},renderSaved(){},persistData(){return true},storageNotice(){},get(k,f){return f},put(){return true},
  window:{addEventListener(){}},document:{addEventListener(){}},navigator:{onLine:true}});
const snippets=[
 source.match(/const validNums=.*\nconst sorted=.*\nfunction validate.*\nfunction extendsData.*/)[0],
 source.match(/function dayAfter.*\nfunction todayKorea.*/)[0],
 source.slice(source.indexOf('const repoKey='),source.indexOf("document.querySelectorAll('.nav button')"))
];
vm.runInContext(snippets.join('\n'),context);
const run=code=>vm.runInContext(code,context);
assert.equal(run('validate(EMBEDDED)'),true);
assert.equal(run('validRepo("username/lotto645-lab")'),true);
assert.equal(run('validRepo("https://github.com/a/b")'),false);
assert.equal(run('validRepo("a/..")'),false);
const fake=[1256,'2026-12-26',1,2,3,4,5,6,7];
context.fake=fake;
assert.equal(run('validate([...EMBEDDED,fake])'),true);
assert.equal(run('validate([...EMBEDDED,[1256,"2026-12-26",1,2,3,4,5,6,6]])'),false);
assert.match(run('reconcileServer({rows:[...EMBEDDED,fake],checkedAt:"2026-12-27T09:00:00+09:00"})'),/신규 1회/);
assert.equal(run('verified'),1256);
assert.throws(()=>run('reconcileServer({rows:EMBEDDED})'),/더 오래/);
assert.equal(run('data.length'),1256);
assert.throws(()=>run('reconcileServer({rows:[...EMBEDDED,[1256,"2026-12-26",1,2,3,4,5,9,7]]})'),/불일치/);
assert.equal(run('data[1255][7]'),6);
console.log('Client: syntax, repo configuration, validation, append, stale and conflict retention passed.');
