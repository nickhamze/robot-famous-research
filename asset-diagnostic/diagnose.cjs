#!/usr/bin/env node
'use strict';
const http = require('node:http');
const fs = require('node:fs');
const { chromium } = require('playwright-core');
const cases = [
  ['relative-subfolder','strict','assets/style.css','assets/logo.svg',true],
  ['root-under-subfolder','strict','/assets/style.css','/assets/logo.svg',false],
  ['case-insensitive-emulation','insensitive','assets/Style.css','assets/Logo.svg',true],
  ['case-sensitive-server','strict','assets/Style.css','assets/Logo.svg',false],
  ['missing-html-fallback','fallback','assets/missing.css','assets/missing.svg',false]
];
const css = 'body{background:rgb(17,34,51)}';
const svg = '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32"><rect width="32" height="32" fill="orange"/></svg>';
function html(c) { return `<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="${c[2]}"></head><body><h1>Local asset fixture</h1><img src="${c[3]}" alt="Fixture square"></body></html>`; }
async function inspect(browser, target) {
  const origin = new URL(target).origin;
  const context = await browser.newContext({serviceWorkers:'block'});
  const page = await context.newPage();
  const responses = []; const failures = []; let blocked = 0;
  await context.route('**/*', route => {
    const u = new URL(route.request().url());
    if (u.origin !== origin) { blocked++; return route.abort('blockedbyclient'); }
    return route.continue();
  });
  page.on('response', r => {
    if (['stylesheet','image'].includes(r.request().resourceType())) responses.push({path:new URL(r.url()).pathname,status:r.status(),contentType:(r.headers()['content-type']||'').split(';')[0]});
  });
  page.on('requestfailed',r => { if (['stylesheet','image'].includes(r.resourceType())) failures.push({path:new URL(r.url()).pathname,error:r.failure()?.errorText}); });
  await page.goto(target,{waitUntil:'networkidle',timeout:20000});
  const rendered = await page.evaluate(() => ({
    background:getComputedStyle(document.body).backgroundColor,
    images:Array.from(document.images).map(i => ({path:new URL(i.currentSrc||i.src).pathname,loaded:i.complete&&i.naturalWidth>0})),
    stylesheets:Array.from(document.querySelectorAll('link[rel="stylesheet"]')).map(l => {let readable=false;try{readable=!!l.sheet&&l.sheet.cssRules.length>0;}catch{}return {path:new URL(l.href).pathname,rulesReadable:readable};})
  }));
  const result = {asset_requests:responses,failed_requests:failures,visible:{background:rendered.background,imageLoaded:rendered.images.length>0&&rendered.images.every(i=>i.loaded)},images:rendered.images,stylesheets:rendered.stylesheets,blocked_cross_origin_requests:blocked};
  await context.close(); return result;
}
async function main() {
  const args = process.argv.slice(2); const own = args[0] === '--url';
  if (!own && args[0] !== '--self-test') throw Error('Usage: node diagnose.cjs --self-test [output.json] | --url http://127.0.0.1:PORT/path [output.json]');
  let target;
  if (own) { target=new URL(args[1]); if(!['http:','https:'].includes(target.protocol)||!['localhost','127.0.0.1','[::1]'].includes(target.hostname)||target.username||target.password) throw Error('Use a localhost URL without credentials.'); }
  const browser=await chromium.launch({channel:'chrome',headless:true});
  let server;
  try {
    let output;
    if (own) output={schema_version:1,scope:'Local single page; cross-origin requests blocked; no hosted/provider inference.',...await inspect(browser,target.href)};
    else {
      let active;
      server=http.createServer((req,res)=>{
        const p=new URL(req.url,'http://localhost').pathname;
        const match=active[1]==='insensitive'?p.toLowerCase():p;
        if(p==='/preview/') {res.setHeader('Content-Type','text/html');res.end(html(active));}
        else if(match==='/preview/assets/style.css') {res.setHeader('Content-Type','text/css');res.end(css);}
        else if(match==='/preview/assets/logo.svg') {res.setHeader('Content-Type','image/svg+xml');res.end(svg);}
        else if(active[1]==='fallback') {res.setHeader('Content-Type','text/html');res.end(html(active));}
        else {res.statusCode=404;res.setHeader('Content-Type','text/plain');res.end('Not found');}
      });
      await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
      const observations=[];
      for(const c of cases) {
        active=c; const r=await inspect(browser,`http://127.0.0.1:${server.address().port}/preview/`);
        const status=c[4]?200:c[1]==='fallback'?200:404;
        const mime=c[4]?['text/css','image/svg+xml']:c[1]==='fallback'?['text/html','text/html']:['text/plain','text/plain'];
        const expectedPaths=[new URL(c[2],'http://localhost/preview/').pathname,new URL(c[3],'http://localhost/preview/').pathname];
        const passed=r.visible.background===(c[4]?'rgb(17, 34, 51)':'rgba(0, 0, 0, 0)')&&r.visible.imageLoaded===c[4]&&expectedPaths.every((p,i)=>r.asset_requests.some(a=>a.path===p&&a.status===status&&a.contentType===mime[i]))&&r.asset_requests.length===2&&r.blocked_cross_origin_requests===0;
        observations.push({id:c[0],mode:c[1],works:c[4],...r,passed});
      }
      output={schema_version:1,scope:'Five controlled local fixtures; no provider behavior inferred.',passed:observations.every(o=>o.passed),observations};
      if(!output.passed) process.exitCode=1;
    }
    const serialized=JSON.stringify(output,null,2)+'\n';
    const destination=own?args[2]:args[1];
    if(destination) fs.writeFileSync(destination,serialized);
    process.stdout.write(serialized);
  } finally { await browser.close(); if(server) await new Promise(resolve=>server.close(resolve)); }
}
main().catch(e=>{console.error(e.message);process.exitCode=1;});
