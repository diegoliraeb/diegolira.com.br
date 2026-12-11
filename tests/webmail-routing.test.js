import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,existsSync} from 'node:fs';
const {routes}=JSON.parse(readFileSync(new URL('../vercel.json',import.meta.url)));
// Model the filesystem phase too: / already resolves to the portfolio index.
function destination(host,path){
  for(const rule of routes){
    if(rule.handle==='filesystem'){
      if(path==='/')return '/index.html';
      if(path.startsWith('/api/')||path.startsWith('/webmail/')||path.startsWith('/assets/'))return undefined;
    }else if(rule.dest&&new RegExp(`^${rule.src}$`).test(path)&&(!rule.has||rule.has.every(condition=>condition.type==='host'&&condition.value===host)))return rule.dest;
  }
}
test('webmail hostname serves Lira Mail while main domain serves portfolio',()=>{
  assert.equal(destination('webmail.diegolira.com.br','/'),'/webmail/index.html');
  assert.equal(destination('webmail.diegolira.com.br','/index.html'),'/webmail/index.html');
  assert.equal(destination('webmail.diegolira.com.br','/inbox'),'/webmail/index.html');
  assert.equal(destination('diegolira.com.br','/'),'/index.html');
  assert.equal(destination('diegolira.com.br','/en'),'/index.html');
});
test('authentication endpoints and application assets bypass SPA rewrites',()=>{
  for(const host of ['webmail.diegolira.com.br','diegolira.com.br']){
    assert.equal(destination(host,'/api/webmail-auth'),undefined);
    assert.equal(destination(host,'/api/webmail-ai'),undefined);
    assert.equal(destination(host,'/webmail/assets/app.js'),undefined);
    assert.equal(destination(host,'/webmail/favicon.svg'),undefined);
  }
});
test('exported application has subpath-safe assets and a login backend',()=>{
  const html=readFileSync(new URL('../public/webmail/index.html',import.meta.url),'utf8');
  const assets=[...html.matchAll(/(?:src|href)="(\/webmail\/[^" ]+)"/g)].map(match=>match[1]);
  assert.ok(assets.length>=3);
  assets.forEach(path=>assert.ok(existsSync(new URL(`../public${path}`,import.meta.url))));
  assert.ok(existsSync(new URL('../api/webmail-auth.js',import.meta.url)));
  assert.ok(existsSync(new URL('../api/webmail-ai.js',import.meta.url)));
});

test('real estate domains serve the Buriti page without replacing the portfolio',()=>{
  for(const host of ['diegoliraimoveis.com.br','www.diegoliraimoveis.com.br']) {
    for(const path of ['/','/buriti','/buriti/','/buriti-garden-prime/']) assert.equal(destination(host,path),'/imoveis/index.html');
    assert.equal(destination(host,'/api/webmail-auth'),undefined);
  }
  for(const host of ['diegolira.com.br','www.diegolira.com.br']) assert.equal(destination(host,'/'),'/index.html');
  const page=readFileSync(new URL('../public/imoveis/index.html',import.meta.url),'utf8');
  assert.ok(page.includes('5582982223895'));
  assert.ok(page.includes('Centro Gastronômico da Massagueira'));
  assert.ok(!page.includes('Super Massagueira'));
  const main=readFileSync(new URL('../src/App.jsx',import.meta.url),'utf8');
  assert.ok(main.includes('href="https://diegoliraimoveis.com.br"'));
});
